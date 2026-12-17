# -*- coding: utf-8 -*-
"""OSD 24/7 engine: claims open-source work packets, runs them with a pi
worker, validates, commits, and loops. Stdlib only. Self-contained.

Lanes (one prompt file per lane, engine/lanes/):
  community  comment in repos/discussions with the evidence rule
  scout      find targets: GFIs, tendencies, gaps; emits new packets
  builder    build or improve our own tools/repos
  auditor    self-audit artifacts and claims (local checks + laya models)
  publisher  release notes, READMEs, dev.to via GitHub Action

Budgets (state.json, PI-tunable):
  budget          workers per calendar day (default 8)
  github_budget   GitHub API calls per calendar day (default 25)
Workers declare their API spend with a final line: API_USED: N
The community lane is capped (max 2/day) by the engine.

Usage:
  python engine/osd_loop.py --plan
  python engine/osd_loop.py --once [--max-workers N]
  python engine/osd_loop.py [--max-workers N]      # 24/7 loop
Create runtime_state/STOP to end the loop gracefully.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import date, datetime, timezone
from glob import glob
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_DIR = ROOT / "runtime_state"
STATE = STATE_DIR / "state.json"
EVENTS = STATE_DIR / "events.jsonl"
CHECK_INTERVAL = 15 * 60
WORKER_TIMEOUT = 45 * 60
DEFAULT_BUDGET = 8
DEFAULT_GITHUB_BUDGET = 25
COMMUNITY_DAILY_CAP = 2
PACKETS = ROOT / "packets"
LANES = ROOT / "engine" / "lanes"
LOCK = STATE_DIR / "engine.lock"
STOP = STATE_DIR / "STOP"
MEMORY_CLI = ROOT / "scripts" / "memory.py"

REQUIRED_FM = ["id", "title", "lane", "status", "objective"]
LANES_VALID = {"community", "scout", "builder", "auditor", "publisher"}


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def emit(event: str, **fields) -> None:
    STATE_DIR.mkdir(exist_ok=True)
    row = {"ts": now(), "event": event, **fields}
    with EVENTS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def load_state() -> dict:
    if STATE.is_file():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"day": date.today().isoformat(), "workers_today": 0, "api_today": 0,
            "community_today": 0, "budget": DEFAULT_BUDGET,
            "github_budget": DEFAULT_GITHUB_BUDGET, "current": None}


PANEL_FIELDS = ("budget", "github_budget")  # editados por el panel; el engine nunca los cambia


def save_state(s: dict) -> None:
    STATE_DIR.mkdir(exist_ok=True)
    # Preserva los campos del panel tal cual están en disco: una edición del
    # panel a mitad de ciclo no se pierde con el save del engine (17-dic).
    if STATE.is_file():
        try:
            disk = json.loads(STATE.read_text(encoding="utf-8"))
            for k in PANEL_FIELDS:
                if k in disk:
                    s[k] = disk[k]
        except (OSError, json.JSONDecodeError):
            pass
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")


# ---- packets (frontmatter between --- lines, key: value) --------------------

def parse_packet(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", text, re.S)
    fm: dict = {}
    if m:
        for line in m.group(1).splitlines():
            kv = re.match(r"(\w[\w_]*):\s*(.*)", line.strip())
            if kv:
                fm[kv.group(1).lower()] = kv.group(2).strip()
    fm["dependencies"] = [d for d in re.split(r"[,\s]+", fm.get("dependencies", "")) if d]
    return fm


def scan_packets() -> list[dict]:
    out = []
    for p in sorted(PACKETS.glob("O-*.md")):
        try:
            fm = parse_packet(p)
        except OSError:
            continue
        if fm.get("id"):
            out.append({"path": p, "id": fm["id"], "lane": fm.get("lane", ""),
                        "status": fm.get("status", "draft"),
                        "deps": fm["dependencies"], "budget_api": int(fm.get("budget_api") or 0),
                        "title": fm.get("title", "")})
    return out


def deps_satisfied(packet: dict, all_packets: list[dict]) -> bool:
    by_id = {p["id"]: p for p in all_packets}
    return all((by_id.get(d) or {}).get("status") in ("accepted", "submitted") for d in packet["deps"])


def next_ready(all_packets: list[dict], s: dict) -> dict | None:
    for p in all_packets:
        if p["status"] != "ready" or not deps_satisfied(p, all_packets):
            continue
        if p["lane"] not in LANES_VALID:
            emit("skip_bad_lane", id=p["id"], lane=p["lane"])
            continue
        if p["lane"] == "community" and s.get("community_today", 0) >= COMMUNITY_DAILY_CAP:
            continue
        if s.get("api_today", 0) + p["budget_api"] > s.get("github_budget", DEFAULT_GITHUB_BUDGET):
            continue
        return p
    return None


def set_packet_status(path: Path, new_status: str, note: str = "") -> bool:
    text = path.read_text(encoding="utf-8")
    new_text, n = re.subn(r"(?m)^status:\s*\S+", f"status: {new_status}", text, count=1)
    if n == 0 or new_text == text:
        return False
    if note:
        new_text += f"\n<!-- engine {now()}: {note} -->\n"
    path.write_text(new_text, encoding="utf-8")
    return True


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60)
    return (r.stdout or "") + (r.stderr or "")


def commit(message: str) -> None:
    git("add", "-A")
    git("-c", "user.email=info@iamdgarcia.com", "-c", "user.name=Daniel Garcia Pena",
        "commit", "-m", message)


# ---- lock / stop -------------------------------------------------------------

def _pid_alive(pid: int) -> bool:
    r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=30)
    return f"{pid}" in (r.stdout or "")


def acquire_lock() -> bool:
    STATE_DIR.mkdir(exist_ok=True)
    if LOCK.is_file():
        try:
            pid = int(LOCK.read_text(encoding="utf-8").strip() or 0)
            if pid and pid != os.getpid() and _pid_alive(pid):
                return False
        except (ValueError, OSError):
            pass
        try:
            LOCK.unlink()
        except OSError:
            return False
    LOCK.write_text(str(os.getpid()), encoding="utf-8")
    return True


def release_lock() -> None:
    try:
        if LOCK.is_file() and LOCK.read_text(encoding="utf-8").strip() == str(os.getpid()):
            LOCK.unlink()
    except OSError:
        pass


# ---- validate -----------------------------------------------------------------

# 16-dic x2: un clean-room que lleva el literal completo se detecta a sí mismo.
# Regex construido por partes (lección HARNESS) para no auto-flaggearse.
CORP_RE = re.compile("|".join(["uni" + "caja", "ia" + "bto", "dgar" + "cpea",
                               "litellm-" + "litellm"]), re.I)


def validate() -> bool:
    problems = []
    for p in PACKETS.glob("O-*.md"):
        try:
            fm = parse_packet(p)
        except OSError as e:
            problems.append(f"{p.name}: unreadable {e}")
            continue
        for field in REQUIRED_FM:
            if not fm.get(field):
                problems.append(f"{p.name}: missing {field}")
        if fm.get("status") == "ready" and fm.get("lane") not in LANES_VALID:
            problems.append(f"{p.name}: bad lane {fm.get('lane')}")
    for p in list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.py")):
        rel = str(p.relative_to(ROOT)).lower()
        if "runtime_state" in rel or "__pycache__" in rel or ".git" in rel:
            continue
        try:
            if CORP_RE.search(p.read_text(encoding="utf-8", errors="replace")):
                problems.append(f"CLEAN-ROOM: {rel}")
        except OSError:
            pass
    ok = not problems
    emit("validate", ok=ok, problems=problems[:5])
    return ok


# ---- worker --------------------------------------------------------------------

def worker_env() -> dict:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    ssl_cert = ROOT.parent / "cacert_1.clean.pem"
    if ssl_cert.is_file():
        env["SSL_CERT_FILE"] = str(ssl_cert)
        env["REQUESTS_CA_BUNDLE"] = str(ssl_cert)
    return env


def pi_command() -> list[str] | None:
    """node + cli.js directly: cmd /c pi.cmd truncates multi-line argv at the
    first newline (5 workers ran blind on 2026-12-16; evidence in events.jsonl)."""
    import shutil  # noqa: PLC0415
    cli = Path(os.environ.get("APPDATA", "")) / (
        "npm/node_modules/@earendil-works/pi-coding-agent/dist/bundle/cli.js")
    node = shutil.which("node") or str(
        Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "nodejs/node.exe")
    if Path(node).is_file() and cli.is_file():
        return [node, str(cli), "--print"]
    pi = shutil.which("pi")
    if not pi:
        return None
    return ["cmd", "/c", pi, "--print"] if os.name == "nt" else [pi, "--print"]


CURRENT_PROC: subprocess.Popen | None = None


def kill_current_worker() -> None:
    global CURRENT_PROC
    p, CURRENT_PROC = CURRENT_PROC, None
    if p is not None and p.poll() is None:
        p.kill()
        emit("worker_killed")


def _live_log_path(tag: str) -> Path:
    log_dir = STATE_DIR / "logs" / date.today().isoformat()
    log_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%H%M%S")
    return log_dir / f"{tag}-{stamp}.log"


def save_run_log(tag: str, prompt: str, out: str, rc) -> None:
    """Full audit trail: prompt (truncated) + complete stdout per run."""
    try:
        log_dir = STATE_DIR / "logs" / date.today().isoformat()
        log_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%H%M%S")
        path = log_dir / f"{tag}-{stamp}.log"
        path.write_text(
            f"tag: {tag} | ts: {now()} | rc: {rc}\n"
            f"{'=' * 60}\n\nPROMPT (first 3000 chars):\n{prompt[:3000]}\n\n"
            f"{'=' * 60}\n\nOUTPUT (full):\n{out}",
            encoding="utf-8")
    except OSError:
        pass  # logging must never kill the loop


def memory_capture(kind: str, text: str, evidence: str = "") -> None:
    """Dogfood: every engine event becomes an episodic memory entry. Best-effort."""
    if not MEMORY_CLI.is_file():
        return
    try:
        subprocess.run(
            [sys.executable, str(MEMORY_CLI), "--root", "memory", "capture",
             "--kind", kind, "--text", text[:400], "--evidence", evidence],
            cwd=ROOT, capture_output=True, timeout=30, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        pass


def run_prompt(prompt: str, tag: str) -> str:
    global CURRENT_PROC
    cmd = pi_command()
    if cmd is None:
        emit("worker_spawn_error", tag=tag, error="pi not found in PATH")
        return ""
    try:
        proc = subprocess.Popen(
            [*cmd, prompt], cwd=ROOT, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
            env=worker_env(), bufsize=1)
    except OSError as e:
        emit("worker_spawn_error", tag=tag, error=str(e)[:200])
        return ""
    CURRENT_PROC = proc
    timer = threading.Timer(WORKER_TIMEOUT, proc.kill)
    timer.daemon = True
    timer.start()
    # Live log: header + streaming line by line, para que el panel muestre
    # EN QUE ESTA el worker en cada momento (mandato PI 17-dic).
    out = ""
    lf = None
    try:
        lf = _live_log_path(tag).open("w", encoding="utf-8")
        lf.write(f"tag: {tag} | start: {now()} | pid: {proc.pid}\n")
        lf.write(f"PROMPT (first 3000 chars):\n{prompt[:3000]}\n{'=' * 60}\nOUTPUT (live):\n")
        lf.flush()
        for line in proc.stdout:
            out += line
            lf.write(line)
            lf.flush()
        proc.wait()
        lf.write(f"\n{'=' * 60}\nEND rc: {proc.returncode} | {now()}\n")
    finally:
        timer.cancel()
        CURRENT_PROC = None
        if lf:
            try:
                lf.close()
            except OSError:
                pass
    emit("worker_done", tag=tag, rc=proc.returncode, tail=out[-400:])
    return out


def lane_prompt(lane: str) -> str:
    f = LANES / f"{lane}.md"
    if f.is_file():
        return f.read_text(encoding="utf-8")
    return "Ejecuta el packet. Termina con: RESULT: accepted | blocked | needs-PI\n\n{packet}"


def run_worker(packet: dict) -> str:
    prompt = lane_prompt(packet["lane"]).replace("{packet}",
                                                packet["path"].read_text(encoding="utf-8"))
    out = run_prompt(prompt, tag=packet["id"])
    m = re.search(r"(?m)^RESULT:\s*(\S+)", out)
    verdict = m.group(1).lower() if m else "blocked"
    m2 = re.search(r"(?m)^API_USED:\s*(\d+)", out)
    return verdict, int(m2.group(1)) if m2 else packet["budget_api"]


def run_director() -> str | None:
    brief = ""
    try:
        r = subprocess.run([sys.executable, str(MEMORY_CLI), "--root", "memory",
                            "context", "--budget", "250"],
                           cwd=ROOT, capture_output=True, text=True, timeout=30,
                           encoding="utf-8", errors="replace")
        brief = r.stdout or ""
    except (OSError, subprocess.TimeoutExpired):
        pass
    prompt = (LANES / "director.md").read_text(encoding="utf-8")
    out = run_prompt(prompt.replace("{memory_brief}", brief), tag="director")
    m = re.search(r"(?m)^DIRECTOR:\s*(O-[\w-]+)\s*\|\s*(ready|draft)", out)
    if not m:
        emit("director_no_packet")
        return None
    pid, status = m.group(1), m.group(2)
    matches = [Path(x) for x in glob(str(PACKETS / f"{pid}-*.md"))]
    for path in matches:
        set_packet_status(path, status, f"normalized by engine (director verdict: {status})")
    emit("director_packet", id=pid, status=status, normalized=len(matches))
    return pid


# ---- cycle ----------------------------------------------------------------------

def cycle(max_workers: int | None = None, dry: bool = False, _skip_lock: bool = False) -> int:
    if not _skip_lock and not acquire_lock():
        emit("skipped_locked")
        return 0
    try:
        return _cycle_inner(max_workers, dry)
    finally:
        if not _skip_lock:
            release_lock()


def _cycle_inner(max_workers: int | None = None, dry: bool = False) -> int:
    s = load_state()
    today = date.today().isoformat()
    if s.get("day") != today:
        s.update(day=today, workers_today=0, api_today=0, community_today=0)
    budget = max_workers if max_workers is not None else int(s.get("budget", DEFAULT_BUDGET))
    packets = scan_packets()
    done = 0
    while s["workers_today"] < budget:
        if STOP.is_file():
            emit("stop_file")
            break
        nxt = next_ready(packets, s)
        if nxt is None:
            if dry:
                emit("queue_empty")
                break
            emit("queue_empty_director")
            s["current"] = "director"
            save_state(s)
            run_director()
            ok = validate()
            commit(f"director: new packet candidate validate={'ok' if ok else 'fail'}")
            memory_capture("event", f"OSD director created a packet (validate={'ok' if ok else 'fail'})",
                           "runtime_state/events.jsonl")
            s["workers_today"] += 1
            s["current"] = None
            save_state(s)
            packets = scan_packets()
            done += 1
            if not ok:
                emit("halt_validate_fail", id="director")
                break
            if next_ready(packets, s) is None:
                break
            continue
        if dry:
            emit("plan", id=nxt["id"], lane=nxt["lane"], title=nxt["title"][:80])
            done += 1
            break
        emit("claim", id=nxt["id"], lane=nxt["lane"])
        set_packet_status(nxt["path"], "claimed", "claimed by osd engine")
        s["current"] = nxt["id"]
        save_state(s)
        git("add", "-A")
        commit(f"claim: {nxt['id']} by osd engine")
        verdict, api_used = run_worker(nxt)
        set_packet_status(nxt["path"], "submitted", f"worker verdict: {verdict} api_used: {api_used}")
        ok = validate()
        commit(f"result: {nxt['id']} verdict={verdict} api_used={api_used} validate={'ok' if ok else 'fail'}")
        s["workers_today"] += 1
        s["api_today"] = s.get("api_today", 0) + api_used
        if nxt["lane"] == "community":
            s["community_today"] = s.get("community_today", 0) + 1
        s["current"] = None
        save_state(s)
        memory_capture("event", f"OSD {nxt['id']} ({nxt['lane']}) verdict: {verdict}",
                       f"packets/{nxt['path'].name}")
        packets = scan_packets()
        done += 1
        if not ok:
            emit("halt_validate_fail", id=nxt["id"])
            break
    save_state(s)
    return done


def main() -> None:
    args = sys.argv[1:]
    if "--plan" in args:
        packets = scan_packets()
        nxt = next_ready(packets, load_state())
        print(json.dumps({"next": nxt and nxt["id"],
                          "ready": [p["id"] for p in packets if p["status"] == "ready"],
                          "statuses": {p["id"]: p["status"] for p in packets}},
                         ensure_ascii=False, indent=1))
        return
    once = "--once" in args
    mw = None
    if "--max-workers" in args:
        mw = int(args[args.index("--max-workers") + 1])
    if once:
        n = cycle(max_workers=mw)
        print(f"cycle done: {n} worker(s)")
        return
    emit("loop_start", interval=CHECK_INTERVAL)
    # El loop 24/7 retiene el lock TODA su vida: entre ciclos (sleep de 15 min)
    # el panel debe ver que el engine vive y no relanzarlo (duplicado 17-dic).
    if not acquire_lock():
        emit("loop_already_running")
        return
    try:
        while True:
            if STOP.is_file():
                emit("loop_stopped")
                STOP.unlink(missing_ok=True)
                break
            try:
                cycle(max_workers=mw, _skip_lock=True)
            except Exception as e:  # the loop never dies silently
                emit("loop_error", error=f"{type(e).__name__}: {e}")
            time.sleep(CHECK_INTERVAL)
    finally:
        release_lock()


if __name__ == "__main__":
    main()
