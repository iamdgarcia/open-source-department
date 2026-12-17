"""Engine unit tests: packet parsing, lane selection, budgets, memory CLI."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("osd_loop", ROOT / "engine" / "osd_loop.py")
osd = importlib.util.module_from_spec(spec)
sys.modules["osd_loop"] = osd
spec.loader.exec_module(osd)


def test_parse_packet_frontmatter():
    fm = osd.parse_packet(ROOT / "packets" / "O-0001-scout-watchlist.md")
    assert fm["id"] == "O-0001"
    # the engine mutates status live; the packet format is what we pin
    assert fm["lane"] == "scout" and fm["status"] in ("ready", "claimed", "submitted")
    assert int(fm["budget_api"]) == 8
    assert fm["dependencies"] == []


def test_scan_packets_finds_initial_board():
    packets = osd.scan_packets()
    ids = {p["id"] for p in packets}
    assert {"O-0001", "O-0002", "O-0003", "O-0004", "O-0005"} <= ids
    for p in packets:
        assert p["lane"] in (osd.LANES_VALID | {""}), f"bad lane in {p['id']}"
        assert p["status"] in ("draft", "ready", "claimed", "submitted", "blocked", "accepted")


def test_next_ready_respects_api_budget():
    s = {"api_today": 24, "github_budget": 25, "community_today": 0}
    packets = osd.scan_packets()
    nxt = osd.next_ready(packets, s)
    # the only packet that fits in 25-24=1 is a zero-budget one
    assert nxt is None or nxt["budget_api"] <= 1


def test_next_ready_community_cap():
    s = {"api_today": 0, "github_budget": 25, "community_today": 2}
    packets = [{"id": "O-0099", "lane": "community", "status": "ready", "deps": [],
                "budget_api": 3, "title": "x", "path": Path("x")}]
    assert osd.next_ready(packets, s) is None


def test_next_ready_dep_blocked():
    s = {"api_today": 0, "github_budget": 25, "community_today": 0}
    mk = lambda i, deps: {"id": i, "lane": "builder", "status": "ready",
                          "deps": deps, "budget_api": 0, "title": i, "path": Path(i)}
    packets = [mk("O-0100", ["O-9999"]), mk("O-0101", [])]
    nxt = osd.next_ready(packets, s)
    assert nxt is not None and nxt["id"] == "O-0101"  # the blocked one is skipped


def test_memory_cli_dogfood(tmp_path):
    import subprocess
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "memory.py"),
                        "--root", str(tmp_path / "mem"), "capture",
                        "--kind", "event", "--text", "engine test", "--evidence", "t.md"],
                       capture_output=True, text=True, timeout=30, encoding="utf-8")
    assert "id" in r.stdout


def test_lane_prompt_files_exist_with_result_line():
    for lane in ("community", "scout", "builder", "auditor", "publisher", "director"):
        text = (ROOT / "engine" / "lanes" / f"{lane}.md").read_text(encoding="utf-8")
        assert "{packet}" in text or lane == "director", f"{lane} missing packet placeholder"
        assert "PROHIBIDO editar" in text or "DIRECTOR" in text


def test_save_state_preserves_panel_budgets(tmp_path, monkeypatch):
    # el panel edita budget/github_budget en vivo; el engine nunca los pisa.
    # NUNCA sobre runtime_state real: STATE_DIR apuntado a tmp (el unlink de la
    # 1a version borro el state.json del engine vivo, 17-dic).
    tmp = tmp_path / "rs"
    tmp.mkdir()
    monkeypatch.setattr(osd, "STATE_DIR", tmp)
    monkeypatch.setattr(osd, "STATE", tmp / "state.json")
    osd.STATE.write_text(json.dumps({"day": "2026-12-17", "budget": 99, "github_budget": 42}), encoding="utf-8")
    osd.save_state({"day": "2026-12-17", "workers_today": 1, "api_today": 3})
    s = json.loads(osd.STATE.read_text(encoding="utf-8"))
    assert s["budget"] == 99 and s["github_budget"] == 42
    assert s["workers_today"] == 1
