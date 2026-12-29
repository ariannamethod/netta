# Replaying Turn50 · 2026-12-29

Run from turns/turn50 in an isolated worktree containing these sources
on 198c834. Keep original receipts separately. Output files are
creation-only. Use the matching C toolchain, Python 3.15.2 with
assertions enabled, and make. The freeze checks the executable itself.

Set NETTA_T49 to the retained turns/turn49 directory with episode and
.replay. Set NETTA_T39 to the materialized turns/turn39 directory and
NETTA_CUBE to Turn41's .replay/cube. The latter two default to the
Turn47 audit chain selected by NETTA_T47_MATERIAL. The frozen manifest
binds inputs by content. Keep prior committed turns intact.

## Reader only

Keep the Turn50 executable (or rebuild with make), .replay, AUDIT49.json,
FREEZE.json, RESULT.json and READER_REPAIR.json. Start the copy without
VERIFY.json and RAW.json. Run the last two commands below. Compare
to the committed receipts byte for byte.

## Full replay

Start the copy without AUDIT49.json, FREEZE.json, .replay, RESULT.json,
VERIFY.json or RAW.json. Retain READER_REPAIR.json for the known correction.
The audit replays the unmodified Turn49 reader in a temporary directory
and then recounts its retained traces.

    python3 -B audit49.py "$NETTA_T49"
    make
    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B reader_repair.py
    python3 -B moments.py

Compare all six generated JSON files with the sealed copies. To see the
original reader failure separately, run python3 -B verify.py on the
completed batch. No second writer run is needed. The first scratch audit
launcher omitted memory_proposal.c and stopped at the hash check. The
included audit copies it. Before freezing, Turn47 keys such as
audit/compare.py were resolved relative to turns/turn47.

## Columns

Trace filenames give even mask and regime. In quotes read seven groups
of four (source, candidate, received, outer odds). Order is even ordinary,
even treated, odd ordinary, odd treated, coarse, pooled, cold. In detector
read ten columns per episode, even slots 0 and 1 then odd slots 0 and 1.
They are muted price, prior slow, slow, retained muted, retained full,
prior retained debt, retained debt, fast, chosen and capture time.
