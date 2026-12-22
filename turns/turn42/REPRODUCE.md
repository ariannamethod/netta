# Replaying Turn42

Use a C11 compiler, make and Python 3.11+ with assertions enabled. Retain the
materialized Turn39 worktree at
`/Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222`; its world351
data, memory and ordinary trace are frozen inputs.

From `turns/turn42` in a clean copy, build and run:

    make
    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B verify.py
    python3 -B inspect_traces.py

The freeze checks the Turn39 manifests, receipts, inherited file identities,
world351 banks/tape and every Turn42 source before opening the state
transplant. It resolves key `[0]` from BOOKS.json rather than trusting record
ordinal 1.

For reader-only replay, copy the retained `.replay/trace.tsv.gz`, FREEZE.json
and RESULT.json into an isolated tree with the same source paths. Omit
VERIFY.json and RAW.json, then run the last two commands. Compare the resulting
hashes with NETTALOG0.md.

The retained run contains a descriptive reader repair. Its first incorrect
derived receipts are preserved in `audit/reader_pre_repair/`. A second repair
made Turn42's own freeze paths relative so an isolated copy validates itself;
the preceding correct-content receipts are preserved in
`audit/freeze_path_pre_repair/`. READER_REPAIR.json and
FREEZE_PATH_REPAIR.json pin both boundaries. The sealed trace and numerical
result never changed.
