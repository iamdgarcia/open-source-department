# -*- coding: utf-8 -*-
"""OSD control panel: start/stop the 24/7 engine, run one cycle, watch events.

Tkinter, stdlib only. The engine is a separate process (python engine/osd_loop.py);
the panel talks to it through the filesystem (engine.lock + STOP file + events.jsonl).
Closing the panel does NOT kill the engine; press Parar (writes STOP) to end it.
Opening the panel AUTO-STARTS the engine if it is not running.
Full per-run logs land in runtime_state/logs/<day>/<tag>-<time>.log.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from tkinter import Tk, Button, END, Label, Text, messagebox

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine" / "osd_loop.py"
STATE = ROOT / "runtime_state" / "state.json"
EVENTS = ROOT / "runtime_state" / "events.jsonl"
STOP = ROOT / "runtime_state" / "STOP"
LOCK = ROOT / "runtime_state" / "engine.lock"
LOGS = ROOT / "runtime_state" / "logs"

ENGINE_PROC: subprocess.Popen | None = None


def read_state() -> str:
    try:
        s = json.loads(STATE.read_text(encoding="utf-8"))
        return (f"day {s.get('day')} | workers {s.get('workers_today')}/{s.get('budget')} | "
                f"api {s.get('api_today')}/{s.get('github_budget')} | community "
                f"{s.get('community_today')}/2 | current: {s.get('current') or '-'}")
    except (OSError, json.JSONDecodeError):
        return "state: sin datos (el engine no ha corrido hoy)"


def engine_running() -> bool:
    try:
        pid = int(LOCK.read_text(encoding="utf-8").strip())
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True,
                           text=True, timeout=20)
        return str(pid) in (r.stdout or "")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return False


class Panel:
    def __init__(self):
        self.root = Tk()
        self.root.title("Open Source Department")
        self.root.geometry("760x500")
        self.status = Label(self.root, text="", anchor="w", justify="left")
        self.status.pack(fill="x", padx=8, pady=4)
        self.log = Text(self.root, height=24)
        self.log.pack(fill="both", expand=True, padx=8, pady=4)
        bar = Label(self.root)  # button bar
        bar.pack(fill="x")
        Button(bar, text="Arrancar 24/7", command=self.start).pack(side="left", padx=4, pady=4)
        Button(bar, text="Parar", command=self.stop).pack(side="left", padx=4)
        Button(bar, text="Ciclo ahora", command=self.once).pack(side="left", padx=4)
        Button(bar, text="Plan", command=self.plan).pack(side="left", padx=4)
        Button(bar, text="Abrir logs", command=self.open_logs).pack(side="left", padx=4)
        Button(bar, text="Push clean-room", command=self.push).pack(side="left", padx=4)
        self.filelog("panel abierto")
        # auto-start: abrir el panel ES arrancar (el lock evita dobles engines)
        if not engine_running():
            self.logline("engine no estaba corriendo: auto-arranque")
            self.start()
        else:
            self.logline("engine ya corriendo (lock vivo): no se relanza")
        self.refresh()

    def filelog(self, text: str):
        try:
            LOGS.mkdir(parents=True, exist_ok=True)
            with (LOGS / "panel.log").open("a", encoding="utf-8") as f:
                f.write(f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {text}\n")
        except OSError:
            pass

    def logline(self, text: str):
        self.log.insert(END, text + "\n")
        self.log.see(END)
        self.filelog(text)

    def refresh(self):
        running = engine_running()
        self.status.config(text=("ENGINE ARRANCADO | " if running else "engine parado | ")
                           + read_state())
        self.root.after(5000, self.refresh)

    def open_logs(self):
        try:
            LOGS.mkdir(parents=True, exist_ok=True)
            os.startfile(str(LOGS))  # noqa: S606 - Windows explorer on the logs dir
        except (OSError, AttributeError):
            messagebox.showinfo("OSD", f"Logs en:\n{LOGS}")

    def _run(self, args, wait: bool):
        def job():
            try:
                r = subprocess.run([sys.executable, str(ENGINE), *args], cwd=str(ROOT),
                                   capture_output=True, text=True, timeout=300,
                                   encoding="utf-8", errors="replace")
                self.logline((r.stdout or r.stderr or "").strip()[-400:])
            except subprocess.TimeoutExpired:
                self.logline("timeout del comando (el engine sigue su curso en runtime_state/)")
        if wait:
            job()
        else:
            threading.Thread(target=job, daemon=True).start()

    def start(self):
        global ENGINE_PROC
        if engine_running():
            messagebox.showinfo("OSD", "El engine ya esta arrancado (lock vivo).")
            return
        ENGINE_PROC = subprocess.Popen([sys.executable, str(ENGINE)], cwd=str(ROOT))
        self.logline(f"engine 24/7 arrancado (pid {ENGINE_PROC.pid}); STOP file para parar")

    def stop(self):
        STOP.parent.mkdir(exist_ok=True)
        STOP.write_text("stop requested from panel", encoding="utf-8")
        self.logline("STOP escrito: el engine termina al acabar el ciclo en curso")

    def once(self):
        self._run(["--once", "--max-workers", "1"], wait=False)

    def plan(self):
        self._run(["--plan"], wait=True)

    def push(self):
        def job():
            cr = subprocess.run([sys.executable,
                                 str(ROOT.parent / ".agents" / "skills" / "platform-github"
                                     / "scripts" / "gh.py"),
                                 "clean-room", "."], cwd=str(ROOT),
                                capture_output=True, text=True, timeout=120,
                                encoding="utf-8", errors="replace")
            self.logline("clean-room: " + (cr.stdout or cr.stderr).strip()[-200:])
            p = subprocess.Popen(["git", "push", "origin", "main"], cwd=str(ROOT),
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                p.wait(timeout=100)
                self.logline("push hecho (verificar remote con verify-remote si hace falta)")
            except subprocess.TimeoutExpired:
                p.kill()
                self.logline("push timeout")
        threading.Thread(target=job, daemon=True).start()


def main():
    app = Panel()
    app.root.mainloop()


if __name__ == "__main__":
    main()
