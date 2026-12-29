# Replaying Turn51

Use an isolated copy of the Git sources with a retained Turn50 executable
matching its freeze, the Turn46 control traces and the materialized
Turn39 and Turn40 books and tapes. See [Turn50](../turn50/REPRODUCE.md)
for reconstruction of the incoming materials.

`NETTA_T47_MATERIAL` and `NETTA_T50_MATERIAL` point to the retained turn
directories. By default they are resolved from the two adjacent Codex
worktrees. `NETTA_T39`, `NETTA_T40` and `NETTA_T46` may override individual
material locations. Hash keys never depend on these paths.

From `turns/turn51`, start a replay without `FREEZE.json`, `RESULT.json`,
`VERIFY.json` or `.replay/` and keep the originals for comparison.

    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B verify.py

For reader-only replay, retain the freeze, result and all six compressed
traces, and run the last command in a copy without the reader receipt.
Trace order and prices use the [Turn50 column format](../turn50/REPRODUCE.md).
Each filename gives the world and regime. Only the scorer uses byte 8192.
