# -*- coding: utf-8 -*-
"""OSD control panel: start/stop the 24/7 engine, set daily budgets, watch it
work live.

Tkinter, stdlib only. The engine is a separate process (python engine/osd_loop.py);
the panel talks to it through the filesystem (engine.lock + STOP file + state.json).
Opening the panel AUTO-STARTS the engine if it is not running. Closing the panel
does NOT kill the engine; press Parar (writes STOP) to end it.

Live view: the engine streams each worker's stdout to
runtime_state/logs/<day>/<tag>-<time>.log; the panel tails the newest one every
4 seconds. Budgets (workers/day, GitHub calls/day) are editable in the panel and
survive engine cycles (panel-owned fields in state.json).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from tkinter import Tk, Button, END, Entry, Label, Text, messagebox

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine" / "osd_loop.py"
STATE = ROOT / "runtime_state" / "state.json"
EVENTS = ROOT / "runtime_state" / "events.jsonl"
STOP = ROOT / "runtime_state" / "STOP"
LOCK = ROOT / "runtime_state" / "engine.lock"
LOGS = ROOT / "runtime_state" / "logs"
PACKETS = ROOT / "packets"

ENGINE_PROC: subprocess.Popen | None = None


def read_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def engine_running() -> bool:
    try:
        pid = int(LOCK.read_text(encoding="utf-8").strip())
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True,
                           text=True, timeout=20)
        return str(pid) in (r.stdout or "")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return False


def packet_title(packet_id: str) -> str:
    for p in PACKETS.glob(f"{packet_id}-*.md"):
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        m = re.search(r"(?m)^title:\s*(.+)$", text)
        lane = re.search(r"(?m)^lane:\s*(\S+)", text)
        return f"{m.group(1).strip() if m else '?'} [{lane.group(1) if lane else '?'}]"
    return "?"


def _tail(path: Path, max_bytes: int = 4000, max_lines: int = 14) -> str:
    try:
        with path.open("rb") as f:
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - max_bytes))
            data = f.read().decode("utf-8", errors="replace")
        lines = data.splitlines()
        return "\n".join(lines[-max_lines:])
    except OSError:
        return "(sin datos)"


class Panel:
    def __init__(self):
        self.root = Tk()
        self.root.title("Open Source Department")
        self.root.geometry("820x640")

        self.status = Label(self.root, text="", anchor="w", justify="left",
                            font=("Consolas", 9))
        self.status.pack(fill="x", padx=8, pady=(6, 2))

        budget_bar = Label(self.root)
        budget_bar.pack(fill="x", padx=8)
        Label(budget_bar, text="Workers/día:").pack(side="left")
        self.budget_var = Entry(budget_bar, width=5)
        self.budget_var.pack(side="left", padx=(2, 10))
        Label(budget_bar, text="GitHub API/día:").pack(side="left")
        self.github_var = Entry(budget_bar, width=5)
        self.github_var.pack(side="left", padx=(2, 10))
        Button(budget_bar, text="Aplicar", command=self.apply_budget).pack(side="left", padx=4)
        self._load_budgets()

        Label(self.root, text="EN VIVO (worker actual o último):").pack(anchor="w", padx=8, pady=(4, 0))
        self.live = Text(self.root, height=16, font=("Consolas", 8), bg="#111", fg="#ddd")
        self.live.pack(fill="both", expand=True, padx=8, pady=2)

        Label(self.root, text="EVENTOS DEL ENGINE:").pack(anchor="w", padx=8, pady=(4, 0))
        self.log = Text(self.root, height=8, font=("Consolas", 8))
        self.log.pack(fill="both", padx=8, pady=2)

        bar = Label(self.root)
        bar.pack(fill="x")
        Button(bar, text="Arrancar 24/7", command=self.start).pack(side="left", padx=4, pady=4)
        Button(bar, text="Parar", command=self.stop).pack(side="left", padx=4)
        Button(bar, text="Ciclo ahora", command=self.once).pack(side="left", padx=4)
        Button(bar, text="Plan", command=self.plan).pack(side="left", padx=4)
        Button(bar, text="Abrir logs", command=self.open_logs).pack(side="left", padx=4)
        Button(bar, text="Push clean-room", command=self.push).pack(side="left", padx=4)

        self.filelog("panel abierto")
        if not engine_running():
            self.filelog("engine no estaba corriendo: auto-arranque")
            self.start()
        else:
            self.filelog("engine ya corriendo (lock vivo): no se relanza")
        self.refresh()

    # -- budgets ------------------------------------------------------------

    def _load_budgets(self):
        s = read_state()
        self.budget_var.delete(0, END)
        self.github_var.delete(0, END)
        self.budget_var.insert(0, str(s.get("budget", 8)))
        self.github_var.insert(0, str(s.get("github_budget", 25)))

    def apply_budget(self):
        try:
            w = max(0, int(self.budget_var.get()))
            g = max(0, int(self.github_var.get()))
        except ValueError:
            messagebox.showerror("OSD", "Los límites deben ser números enteros.")
            return
        self.write_budget(w, g)
        messagebox.showinfo("OSD", f"Límites aplicados:\nWorkers/día = {w}\nGitHub API/día = {g}\n\n"
                                   "El engine los usa desde el próximo ciclo.")
        self.refresh()

    @staticmethod
    def write_budget(w: int, g: int):
        """Panel-owned fields in state.json; the engine picks them up next cycle."""
        s = read_state()
        s["budget"] = max(0, w)
        s["github_budget"] = max(0, g)
        STATE.parent.mkdir(exist_ok=True)
        STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")

    # -- live view ------------------------------------------------------------

    def _live_log(self) -> Path | None:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        d = LOGS / today
        if not d.is_dir():
            return None
        now = time.time()
        cands = []
        for p in d.glob("*.log"):
            if p.name == "panel.log":
                continue
            try:
                age = now - p.stat().st_mtime
            except OSError:
                continue
            cands.append((age, p))
        if not cands:
            return None
        cands.sort()
        return cands[0][1]  # el más recientemente modificado (vivo si <15 min)

    def refresh(self):
        s = read_state()
        cur = s.get("current") or "-"
        cur_txt = ""
        if cur not in ("", "-", None):
            cur_txt = f" | EN CURSO: {cur} — {packet_title(cur)}"
        self.status.config(
            text=f"ENGINE {'ARRANCADO' if engine_running() else 'PARADO'} | "
                 f"workers {s.get('workers_today', 0)}/{s.get('budget', 8)} | "
                 f"api {s.get('api_today', 0)}/{s.get('github_budget', 25)} | "
                 f"comunidad {s.get('community_today', 0)}/2{cur_txt}")
        lp = self._live_log()
        self.live.delete("1.0", END)
        if lp is not None:
            age = int(time.time() - lp.stat().st_mtime)
            head = f"[{lp.name} | hace {age}s]"
            self.live.insert(END, head + "\n" + _tail(lp))
        else:
            self.live.insert(END, "(sin actividad de workers reciente)")
        self.log.delete("1.0", END)
        if EVENTS.is_file():
            self.log.insert(END, _tail(EVENTS, max_bytes=2500, max_lines=8))
        self.root.after(4000, self.refresh)

    # -- plumbing -------------------------------------------------------------

    def filelog(self, text: str):
        try:
            LOGS.mkdir(parents=True, exist_ok=True)
            with (LOGS / "panel.log").open("a", encoding="utf-8") as f:
                f.write(f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {text}\n")
        except OSError:
            pass

    def logline(self, text: str):
        self.filelog(text)

    def _run(self, args, wait: bool):
        def job():
            try:
                r = subprocess.run([sys.executable, str(ENGINE), *args], cwd=str(ROOT),
                                   capture_output=True, text=True, timeout=300,
                                   encoding="utf-8", errors="replace")
                self.filelog(f"cmd {' '.join(args)}: {(r.stdout or r.stderr or '').strip()[-300:]}")
            except subprocess.TimeoutExpired:
                self.filelog("timeout del comando (el engine sigue su curso en runtime_state/)")
        if wait:
            job()
        else:
            threading.Thread(target=job, daemon=True).start()

    def start(self):
        global ENGINE_PROC
        if engine_running():
            self.filelog("start ignorado: engine ya corriendo (lock vivo)")
            return
        ENGINE_PROC = subprocess.Popen([sys.executable, str(ENGINE)], cwd=str(ROOT))
        self.filelog(f"engine 24/7 arrancado (pid {ENGINE_PROC.pid}); STOP file para parar")

    def stop(self):
        STOP.parent.mkdir(exist_ok=True)
        STOP.write_text("stop requested from panel", encoding="utf-8")
        self.filelog("STOP escrito: el engine termina al acabar el ciclo en curso")

    def once(self):
        self._run(["--once", "--max-workers", "1"], wait=False)

    def plan(self):
        self._run(["--plan"], wait=True)

    def open_logs(self):
        try:
            LOGS.mkdir(parents=True, exist_ok=True)
            os.startfile(str(LOGS))  # noqa: S606 - Windows explorer on the logs dir
        except (OSError, AttributeError):
            messagebox.showinfo("OSD", f"Logs en:\n{LOGS}")

    def push(self):
        def job():
            cr = subprocess.run([sys.executable,
                                 str(ROOT.parent.parent / ".agents" / "skills" / "platform-github"
                                     / "scripts" / "gh.py"),
                                 "clean-room", "."], cwd=str(ROOT),
                                capture_output=True, text=True, timeout=120,
                                encoding="utf-8", errors="replace")
            self.filelog("clean-room: " + (cr.stdout or cr.stderr).strip()[-200:])
            p = subprocess.Popen(["git", "push", "origin", "main"], cwd=str(ROOT),
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                p.wait(timeout=100)
                self.filelog("push hecho (verificar remote con verify-remote si hace falta)")
            except subprocess.TimeoutExpired:
                p.kill()
                self.filelog("push timeout")
        threading.Thread(target=job, daemon=True).start()


def main():
    app = Panel()
    app.root.mainloop()


if __name__ == "__main__":
    main()
