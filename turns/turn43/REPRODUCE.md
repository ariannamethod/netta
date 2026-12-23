# Replaying Turn43

Use a C11 compiler, make and Python 3.11+ with assertions enabled. The
retained Turn39 worktree is addressed through the `NETTA_T39` environment
variable (default
`/Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222/turns/turn39`);
every input file's identity is enforced by content hash in FREEZE.json, so
a relocated tree works unchanged. Turn42's sealed receipts travel in this
repository under `turns/turn42/` and are frozen as siblings by relative key.

From `turns/turn43` in a clean copy:

    make
    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B verify.py

The freeze re-verifies Turn39's whole FREEZE chain and Turn42's own file
identities before sealing 31 hashes. The run produces `.replay/trace.tsv.gz`
and RESULT.json; the reader replays all seven arms from source histories at
50-digit precision and writes VERIFY.json (creation-only — it refuses to
run if one exists).

For reader-only replay, copy the retained `.replay/trace.tsv.gz`,
FREEZE.json and RESULT.json into an isolated tree with the same relative
layout, omit VERIFY.json and RAW.md, and run the last command.

The retained run contains one reader repair, made before any receipt
existed: READER_REPAIR.json pins the old and new verify.py and FREEZE.json
identities; the sealed trace and the numerical result never changed.
