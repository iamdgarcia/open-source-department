# O-0028: re-dispatch de devto-publish (workflow 412086722) tras el push del
# snapshot 795aed95 y poll del run nuevo. Presupuesto restante: 3 (usadas 3).
import json, os, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

REPO = "iamdgarcia/factory-memory"
WF_ID = 412086722
PIECE = "writing/devto/2026-12-17-devto-pipecat-turn-ledger-v010.md"
WORK = str(Path(__file__).resolve().parents[4] / "runtime" / "_memory_publish")
OLD_RUN = 49996713521

# --- pre-checks sin API sobre el arbol recien pusheado ---
head = subprocess.run(["git", "-C", WORK, "rev-parse", "HEAD"],
                      capture_output=True, text=True, timeout=60).stdout.strip()
if not head.startswith("795aed95"):
    print(f"ABORT: WORK HEAD {head[:7]} != snapshot 795aed95"); sys.exit(3)
tracked = subprocess.run(["git", "-C", WORK, "ls-files", PIECE],
                         capture_output=True, text=True, timeout=60).stdout.strip()
if tracked != PIECE or not os.path.exists(os.path.join(WORK, PIECE)):
    print(f"ABORT: pieza no trackeada/presente en snapshot (ls-files={tracked!r})"); sys.exit(3)
print(f"pre-check OK: pieza trackeada y presente en snapshot {head[:7]}")

def token():
    out = subprocess.check_output(["git", "credential", "fill"],
                                  input=b"protocol=https\nhost=github.com\n\n", timeout=30).decode()
    return [l.split("=", 1)[1] for l in out.splitlines() if l.startswith("password=")][0]

PROXY = urllib.request.ProxyHandler({"https": "http://127.0.0.1:8899", "http": "http://127.0.0.1:8899"})
opener = urllib.request.build_opener(PROXY)
T = token()
n = [0]

def req(url, data=None, method="GET"):
    n[0] += 1
    r = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {T}", "User-Agent": "hf-factory",
        "Accept": "application/vnd.github+json",
        **({"Content-Type": "application/json"} if data else {})})
    try:
        with opener.open(r, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:2000]

# --- dispatch (llamada 4) ---
body = json.dumps({"ref": "main",
                   "inputs": {"piece": PIECE, "draft": "false"}}).encode()
st, tx = req(f"https://api.github.com/repos/{REPO}/actions/workflows/{WF_ID}/dispatches",
             data=body, method="POST")
print(f"dispatch status={st} (llamadas API: {n[0]})")
if st not in (204, 200):
    print("DISPATCH FAIL:", tx[:600]); sys.exit(4)

# --- poll (llamadas 5-6) ---
run = None
for i in range(2):
    time.sleep(45 if i == 0 else 50)
    st2, tx2 = req(f"https://api.github.com/repos/{REPO}/actions/runs?event=workflow_dispatch&per_page=10")
    if st2 != 200:
        print("poll error", st2, tx2[:300]); continue
    for r in json.loads(tx2).get("workflow_runs", []):
        if r.get("workflow_id") == WF_ID and r["id"] != OLD_RUN:
            run = r
            break
    if run:
        print(f"poll {i+1}: run {run['id']} status={run['status']} conclusion={run['conclusion']}")
        if run["status"] == "completed":
            break

out = {
    "dispatch_status": st,
    "api_calls_this_script": n[0],
    "snapshot_pushed": head[:7],
    "run_id": run["id"] if run else None,
    "run_status": run["status"] if run else None,
    "run_conclusion": run["conclusion"] if run else None,
    "run_url": run["html_url"] if run else None,
    "run_created": run["created_at"] if run else None,
}
with open("O-0028-dispatch-out.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("OUT:", json.dumps(out))
