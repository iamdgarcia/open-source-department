# open-source-department

**What you get:** a 24/7 work machine for open source contribution. Five
worker lanes (scout, builder, community, auditor, publisher) driven by
task packets, executed by unsupervised pi coding agents, with budgets, a
PI gate for anything reputational, and file-based cognitive memory
(semantic / episodic / procedural) recorded as git history.

**What you do:** fill `board.md` with your roadmap and watchlist, run
`python engine/osd_loop.py`, and the department works: it finds targets,
builds tools, comments in communities under an evidence rule, audits its
own output with a second model, and publishes release notes. You read the
diffs.

## How it works

```
board.md  ──▶  director (pi worker)  ──▶  packets/O-0xxx.md
                 ▲                              │
                 │                        osd_loop.py 24/7 engine
                 │                              │ claim → run → validate → commit
  packets/results/*.md  ◀──────────────  worker (lane prompt + packet)
                 │
  memory/  ◀──────┘  every run captured episodic; distill proposes rules;
                     a PI gate promotes (never the worker itself)
```

- **Packets** are markdown files with flat frontmatter (`lane`, `status`,
  `budget_api`, `dependencies`, `acceptance_criteria`). One packet, one
  worker, one verdict.
- **Lanes** are prompt files in `engine/lanes/`. Each is self-contained:
  human-voice rules, the evidence rule (a number must exist in a file you
  read, or be qualitative), quota accounting (`API_USED: N` at the end of
  every run), and hard limits (no engine edits, no blind claims).
- **Budgets** live in `runtime_state/state.json`: workers/day and GitHub
  API calls/day, plus a daily cap on community comments. The engine refuses
  to claim a packet whose budget doesn't fit.
- **Validation** runs after every worker: packet integrity + clean-room
  scan (corporate strings must be zero). A failed validation halts the loop
  with an event, never a silent skip.
- **Memory** (`scripts/memory.py`, vendored from
  [pi-memory-engine](https://github.com/iamdgarcia/pi-memory-engine)):
  every engine event becomes an episodic entry; the director gets a
  generated working-memory brief; promotion to semantic/procedural stays
  behind a PI gate.

## The lanes

| lane | job | budget guide |
|------|-----|--------------|
| scout | find live, unclaimed targets; seed packets | ~8 calls |
| builder | build/improve own tools; tests + clean-room + push | ~6-10 calls |
| community | one genuine technical comment, evidence rule, claim-check first | ~3 calls, max 2/day |
| auditor | executable checks + second opinion via model gateway | 0 GitHub calls |
| publisher | release notes to dev.to via GitHub Action; nothing else | ~3 calls |

## Run it

```bash
python engine/osd_loop.py --plan            # what would run now
python engine/osd_loop.py --once            # one cycle
python engine/osd_loop.py                   # 24/7 (stop: runtime_state/STOP)
python scripts/panel.py                     # tkinter control panel
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for the honest operational limits and
the kill switch.

## Why files and gates

The design comes from months of running a real agent factory: agents that
rewrite their own rules drift; agents that post without evidence burn
reputation; agents without budgets burn quota. So: everything is a file,
every claim carries evidence, every external action sits behind an
explicit gate, and every worker ends with a machine-parseable verdict. The
memory layer (semantic/episodic/procedural) is the same lesson applied to
state: the git history IS the audit trail.

## License

MIT. See [LICENSE](LICENSE).
