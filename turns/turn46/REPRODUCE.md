# Replaying Turn46

Python 3.11+, make, C11. Isolated copy of the merged repository, earlier
turns intact. Materialized Turn39/Turn40 trees via environment:

    export NETTA_T39=/path/to/turn39
    export NETTA_T40=/path/to/turn40
    make
    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B verify.py
    python3 -B inspect_traces.py
    python3 -B intervals.py

Before replay omit `.replay/`, `FREEZE.json`, `RESULT.json`,
`VERIFY.json`, `RAW.json` and `INTERVALS.json`. Receipts are
creation-only. Identity is held by FREEZE content hashes, never paths.
credit.c is turns/turn45/selective.c with four changed lines; the
Makefile stages only the turn38 core (diff count 2). The retained run
contains no repairs.
