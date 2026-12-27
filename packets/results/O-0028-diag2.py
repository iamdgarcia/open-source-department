# O-0028 log fetch retry: el redirect de /jobs/{id}/logs lleva a un URL firmado de
# Azure; urllib reenvia el Bearer de GitHub y Azure lo rechaza. Se captura el 302
# sin seguirlo y se baja el Location SIN header de auth (fetch no-api.github.com).
import json, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

REPO = "iamdgarcia/factory-memory"
JID = 154113059574

def token():
    out = subprocess.check_output(["git", "credential", "fill"],
                                  input=b"protocol=https\nhost=github.com\n\n", timeout=30).decode()
    return [l.split("=", 1)[1] for l in out.splitlines() if l.startswith("password=")][0]

PROXY = urllib.request.ProxyHandler({"https": "http://127.0.0.1:8899", "http": "http://127.0.0.1:8899"})
# handler que NO sigue redirects
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None
opener = urllib.request.build_opener(PROXY, NoRedirect)
T = token()
n = [0]

# Llamada 3 (api.github.com): el 302
n[0] += 1
r = urllib.request.Request(f"https://api.github.com/repos/{REPO}/actions/jobs/{JID}/logs", headers={
    "Authorization": f"Bearer {T}", "User-Agent": "hf-factory"})
try:
    resp = opener.open(r, timeout=60)
    loc = resp.headers.get("Location"); resp.read()
    print(f"status={resp.status} (esperaba 302)")
except urllib.error.HTTPError as e:
    loc = e.headers.get("Location")
    print(f"status={e.code} Location={'si' if loc else 'NO'}")

if not loc:
    print("SIN Location: abort"); sys.exit(2)

# fetch firmado SIN auth (no es api.github.com, no cuenta)
r2 = urllib.request.Request(loc, headers={"User-Agent": "hf-factory"})
try:
    with opener.open(r2, timeout=90) as resp2:
        log = resp2.read().decode("utf-8", "replace")
    print(f"log len={len(log)}")
except urllib.error.HTTPError as e:
    print("SIGNED FETCH FAIL", e.code, e.read()[:600]); sys.exit(3)

lines = log.splitlines()
idxs = [i for i, l in enumerate(lines) if "Publish to dev.to" in l]
keep = set()
for i in idxs:
    for k in range(max(0, i), min(len(lines), i + 60)):
        keep.add(k)
sel = [lines[i] for i in sorted(keep)] if keep else lines
print("---- log excerpt ----")
for l in sel:
    print(l)
out = {"api_calls": n[0], "log_len": len(log), "log_excerpt": sel}
Path(__file__).with_name("O-0028-log.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(f"api_calls={n[0]}")
