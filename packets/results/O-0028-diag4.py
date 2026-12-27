# O-0028: diagnostico del run 52123234354 SIN gastar api.github.com:
# fetch del HTML de la pagina del run en github.com y extraccion de las
# anotaciones/payloads de error embebidos. (github.com != api.github.com)
import re, subprocess, sys, urllib.request, urllib.error, json
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def token():
    out = subprocess.check_output(["git", "credential", "fill"],
                                  input=b"protocol=https\nhost=github.com\n\n", timeout=30).decode()
    return [l.split("=", 1)[1] for l in out.splitlines() if l.startswith("password=")][0]

opener = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"https": "http://127.0.0.1:8899", "http": "http://127.0.0.1:8899"}))
T = token()
url = "https://github.com/iamdgarcia/factory-memory/actions/runs/52123234354"
r = urllib.request.Request(url, headers={
    "Authorization": f"Bearer {T}", "User-Agent": "hf-factory",
    "Accept": "text/html"})
try:
    with opener.open(r, timeout=60) as resp:
        html = resp.read().decode("utf-8", "replace")
    print(f"html len={len(html)} status=200")
except urllib.error.HTTPError as e:
    print("HTML FAIL", e.code, e.read()[:400]); sys.exit(2)

# anotaciones embebidas
for pat in [r'"annotation[^"]*"\s*:\s*(\{[^}]{0,600}\})', r'"message"\s*:\s*"([^"]{0,400})"']:
    hits = re.findall(pat, html)
    if hits:
        print(f"--- hits {pat[:30]}: {len(hits)}")
        seen = set()
        for h in hits:
            if h not in seen:
                seen.add(h)
                print(" ", h[:300])
# conclusiones de steps embebidas
steps = re.findall(r'"name"\s*:\s*"([^"]{2,60})"\s*,\s*"(?:conclusion|status)"\s*:\s*"([^"]+)"', html)
if steps:
    print("--- steps:", steps[:20])
# si el HTML trae el log inline (algunas vistas lo traen en JSON base64)
m = re.search(r'dev\.to \d{3}[^\n"]{0,200}', html)
if m:
    print("--- dev.to msg:", m.group(0))
Path("O-0028-run2-html.txt").write_text(html, encoding="utf-8")
print("html saved")
