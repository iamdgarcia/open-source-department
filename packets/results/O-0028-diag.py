# O-0028: diagnostico del run 49996713521 (devto-publish, factory-memory).
# Llamada 1: GET jobs del run. Llamada 2: GET log del job fallido.
# Budget packet: 6.
import json, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

REPO = "iamdgarcia/factory-memory"
RUN = 49996713521

def token():
    out = subprocess.check_output(["git", "credential", "fill"],
                                  input=b"protocol=https\nhost=github.com\n\n", timeout=30).decode()
    return [l.split("=", 1)[1] for l in out.splitlines() if l.startswith("password=")][0]

PROXY = urllib.request.ProxyHandler({"https": "http://127.0.0.1:8899", "http": "http://127.0.0.1:8899"})
opener = urllib.request.build_opener(PROXY)
T = token()
n = [0]

def req(url):
    n[0] += 1
    r = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {T}", "User-Agent": "hf-factory",
        "Accept": "application/vnd.github+json"})
    try:
        with opener.open(r, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:4000]

out = {"api_calls": 0}

# Llamada 1: jobs del run
st, tx = req(f"https://api.github.com/repos/{REPO}/actions/runs/{RUN}/jobs")
print(f"jobs status={st}")
if st != 200:
    print("JOBS FAIL:", tx[:800]); out["jobs_status"] = st; out["error"] = tx[:1000]
    out["api_calls"] = n[0]
    Path(__file__).with_name("O-0028-diag-out.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    sys.exit(2)
jobs = json.loads(tx).get("jobs", [])
out["jobs"] = [{"id": j["id"], "name": j["name"], "status": j["status"],
                "conclusion": j["conclusion"],
                "steps": [{"name": s["name"], "conclusion": s["conclusion"]} for s in j.get("steps", [])]}
               for j in jobs]
print(json.dumps(out["jobs"], indent=1))

# Llamada 2: log del job fallido (texto plano via redirect)
bad = [j for j in jobs if j["conclusion"] == "failure"] or jobs[:1]
if bad:
    jid = bad[0]["id"]
    st2, log = req(f"https://api.github.com/repos/{REPO}/actions/jobs/{jid}/logs")
    print(f"log status={st2} len={len(log)}")
    out["log_status"] = st2
    if st2 == 200:
        lines = log.splitlines()
        # líneas del step fallido y alrededores: busca errores
        idxs = [i for i, l in enumerate(lines) if "Publish to dev.to" in l]
        keep = set()
        for i in idxs:
            for k in range(max(0, i - 1), min(len(lines), i + 40)):
                keep.add(k)
        sel = [lines[i] for i in sorted(keep)] if keep else lines[-80:]
        out["log_excerpt"] = sel
        print("---- log excerpt ----")
        for l in sel:
            print(l)
    else:
        out["log_error"] = log[:1500]
        print("LOG FAIL:", log[:800])

out["api_calls"] = n[0]
Path(__file__).with_name("O-0028-diag-out.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(f"api_calls={n[0]}")
