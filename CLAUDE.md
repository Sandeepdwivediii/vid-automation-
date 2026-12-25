# Media Studio OS — agent instructions (thin adapter)
Canonical spec: `MASTER_EXECUTION.md`. Do not duplicate it here.
On every new session:
1. Read `STATE.md` first (sole progress record: active phase, next task, holds, batch log). Then `ARCHITECTURE_MAP.md` and `docs/DECISIONS.md` only as needed.
2. Respect the "ON HOLD" section and owner approvals. Never render a batch before the owner approves its scripts in `SCRIPTS_FOR_APPROVAL.md`.
3. Use the venv: `.venv/Scripts/python.exe` (Windows). Check tools with `.venv/Scripts/python.exe -m studio doctor`.
4. Workflow per batch: write 6 fact-checked scripts (5 shorts 50–70 s + 1 two-minute video) → owner approves → build `prototypes/batchN.py` (copy batch1.py pattern) → `python -m studio produce output/batchN/<id>` → visually check frames from the final MP4 → copy to `DELIVERY/batchN/` with TITLES_AND_DESCRIPTIONS.md → archive approved scripts to `docs/scripts/` and put the next set in `SCRIPTS_FOR_APPROVAL.md`.
5. No paid services, no publishing, no fabricated facts. Update `STATE.md` and commit locally after each milestone (never push).
