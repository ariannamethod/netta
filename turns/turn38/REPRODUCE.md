# Replay Turn38

Use a C11 compiler, make and Python 3.11+ with assertions enabled. From
turns/turn38 run `make`. The freeze includes binary identities from Neo.
Keep the original receipts and materialized data intact.

For the retained batch, run in a fresh copy with the same tree layout,
leaving out VERIFY.json and RAW.json in the **copy**. Include data/,
memory/ and results/ from the retained Turn38 worktree. Then run

    python3 -B verify.py
    python3 -B inspect_traces.py

Compare both new files to the originals. To regenerate from a fresh checkout
with only tracked inputs, keep FREEZE.json and PREFLIGHT.json. In an empty
output copy omit DATA_MANIFEST.json, MEMORY_MANIFEST.json, RESULTS_MANIFEST.json,
RESULT.json, VERIFY.json, RAW.json and the three materialized directories.
Build and run

    make
    python3 -B experiment.py batch
    python3 -B verify.py
    python3 -B inspect_traces.py

The batch checks the 49 frozen identities before generation. The retained
preflight used the already-open Turn37 world328 source files and switched
recipient. The fresh batch needs none of the old raw data.

For the incoming audit use the sealed Turn37 data/, memory/ and results/
from the original October run alongside its tracked files. From a copy of
turn38 with fresh audit output paths, run

    make
    python3 -B ../turn37/fixture_check.py --output audit/FIXTURE37.json
    python3 -B ../turn37/verify.py --output audit/VERIFY37.json
    python3 -B audit/reprice37.py

The incoming full check pins the original compressed stream hashes.
The repaired switched comparison accepts the original banks in reverse
order because the odd-rank exchange is an involution. Its output is
audit/REPRICE37.json. The earlier result is preserved in turn37.
