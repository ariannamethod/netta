# Replaying Turn45

Use Python 3.11+, make and the C11 toolchain. Run in an isolated copy of the
merged repository. Keep earlier turns intact. Provide materialized Turn39 and
Turn40 directories containing `data/`, `memory/` and `results/`:

    export NETTA_T39=/path/to/turn39
    export NETTA_T40=/path/to/turn40
    make
    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B verify.py
    python3 -B inspect_traces.py
    python3 -B intervals.py

Before replay omit `.replay/`, `FREEZE.json`, `RESULT.json`, `VERIFY.json`,
`RAW.json` and `INTERVALS.json`. Generated receipts are creation-only. Compare
their hashes with NETTALOG0.md.

The seven quote groups are ordinary learned, selective learned, ordinary
mirror, selective mirror, coarse, pooled and cold. Detector values are grouped
by bank then sibling; each group contains the leave-one-out candidate, prior
debt, updated debt and chosen flag. Alarm entries are `[time, sibling]`.
