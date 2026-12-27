# O-0028: log ZIP del run 52123234354 (1 llamada api.github.com, la 6a y ultima
# del presupuesto) + fetch firmado no facturable + unzip en memoria.
import json, subprocess, sys, urllib.request, urllib.error, zipfile, io
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

REPO = "iamdgarcia/factory-memory"
RUN = 52123234354

def token():
    out = subprocess.check_output(["git", "credential", "fill"],
                                  input=b"protocol=https\nhost=github.com\n\n", timeout=30).decode()
    return [l.split("=", 1)[1] for l in out.splitlines() if l.startswith("password=")][0]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None
opener = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"https": "http://127.0.0.1:8899", "http": "http://127.0.0.1:8899"}), NoRedirect)
T = token()

n = 1  # esta llamada cuenta
r = urllib.request.Request(f"https://api.github.com/repos/{REPO}/actions/runs/{RUN}/logs", headers={
    "Authorization": f"Bearer {T}", "User-Agent": "hf-factory"})
try:
    resp = opener.open(r, timeout=60)
    loc = resp.headers.get("Location"); resp.read()
    print(f"status={resp.status}")
except urllib.error.HTTPError as e:
    loc = e.headers.get("Location")
    print(f"status={e.code} Location={'si' if loc else 'NO'}")
if not loc:
    print("SIN Location: abort"); sys.exit(2)

r2 = urllib.request.Request(loc, headers={"User-Agent": "hf-factory"})
try:
    with opener.open(r2, timeout=120) as resp2:
        blob = resp2.read()
except urllib.error.HTTPError as e:
    print("SIGNED FETCH FAIL", e.code, e.read()[:600]); sys.exit(3)
print(f"zip len={len(blob)}")

z = zipfile.ZipFile(io.BytesIO(blob))
for name in z.namelist():
    if not name.endswith(".txt"):
        continue
    log = z.read(name).decode("utf-8", "replace")
    if "Publish to dev.to" not in log:
        continue
    lines = log.splitlines()
    idxs = [i for i, l in enumerate(lines) if "Publish to dev.to" in l]
    keep = set()
    for i in idxs:
        for k in range(max(0, i), min(len(lines), i + 80)):
            keep.add(k)
    print(f"==== {name} ====")
    for i in sorted(keep):
        print(lines[i])
Path("O-0028-log-run2.json").write_text(json.dumps(
    {"run": RUN, "api_calls": n, "jobs_in_zip": z.namelist()}, indent=1), encoding="utf-8")
print(f"api_calls={n}")
