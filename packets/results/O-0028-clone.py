# O-0028: clon scratch de factory-memory (fuera de api.github.com) e inspeccion
# del arbol 4c721c5 vs main actual. Scratch bajo hf/runtime (convencion O-0004).
import subprocess, sys, os, shutil
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HF = Path(r"C:/Users/<local-user>/Desktop/proyectos/hf")
WORK = HF / "runtime" / "_memory_publish_o0028"
PEM = HF / "cacert_1.clean.pem"
env = {**os.environ,
       "SSL_CERT_FILE": str(PEM), "REQUESTS_CA_BUNDLE": str(PEM),
       "GIT_TERMINAL_PROMPT": "0", "HTTPS_PROXY": "http://127.0.0.1:8899",
       "HTTP_PROXY": "http://127.0.0.1:8899"}

if WORK.exists():
    subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", str(WORK)], check=False, timeout=120)
WORK.parent.mkdir(parents=True, exist_ok=True)

r = subprocess.run(["git", "clone", "--no-single-branch",
                    "https://github.com/iamdgarcia/factory-memory.git", str(WORK)],
                   capture_output=True, text=True, timeout=100, env=env)
print("clone rc=", r.returncode, (r.stderr or "").strip()[-300:])
if r.returncode != 0:
    sys.exit(1)

def g(*args, timeout=60):
    return subprocess.run(["git", "-C", str(WORK), *args],
                          capture_output=True, text=True, timeout=timeout, env=env)

print("main HEAD:", g("log", "-1", "--format=%h %ci %s").stdout.strip())
print("branch main existe:", bool(g("rev-parse", "--verify", "main").stdout.strip()))
# la pieza en el arbol de 4c721c5?
t1 = g("ls-tree", "-r", "--name-only", "4c721c5", "writing/devto/").stdout
print("writing/devto en 4c721c5:", repr(t1))
t2 = g("ls-tree", "-r", "--name-only", "main", "writing/devto/").stdout
print("writing/devto en main:", repr(t2))
# gitignore del espejo
gi = g("show", "main:.gitignore").stdout
print("mirror .gitignore:", repr(gi))
# ultimo commit que toco writing/devto
lg = g("log", "--oneline", "-5", "--", "writing/devto/").stdout
print("log writing/devto:", lg.strip() or "(ningun commit la toca)")
