# Replay Turn39

Use a C11 compiler, make and Python 3.11+ with assertions enabled. From
`turns/turn39`, run `make`. The retained preflight used the already-open Astra
Turn38 worktree; PREFLIGHT.json is the sealed receipt and is not required for
fresh-world generation.

To regenerate from tracked inputs in a clean worktree, retain FREEZE.json and
PREFLIGHT.json, omit all manifests and result receipts, and run:

    make
    python3 -B experiment.py batch
    python3 -B verify.py
    python3 -B inspect_traces.py
    python3 -B analyze_receipt.py

This generates worlds 344–351 once and checks the frozen identities before
opening them. The two repair records explain why the retained run resumed
after extraction instead: no world was regenerated and no forecast existed at
that boundary.

To replay only the retained outputs, copy data/, memory/ and results/ from the
retained worktree alongside the tracked manifests and RESULT.json. In the copy,
omit VERIFY.json, RAW.json and ANALYSIS.json, then run the last three Python
commands above. Compare their hashes and contents with the retained receipts.

The incoming Turn38 audit was made from Astra's retained materialized worktree.
Its exact commands and hashes are recorded in audit/AUDIT38.md.
