# Replaying Turn44

Use Python 3.11+ with assertions, make and the C11 toolchain used for
the frozen binaries. Run in an isolated copy from turns/turn44. Keep
earlier turns intact. All generated receipts are creation-only. In the
copy, omit .audit/, .replay/, FREEZE.json, RESULT.json, VERIFY.json and
RAW.json and INTERVALS.json for Turn44. Retain originals for comparison.

## Incoming audit

For the full audit also omit audit/REPLAY.json in the copy. Run

    python3 -B audit/reproduce.py /Users/ataeff/arianna-codex/repos/netta-astra-turn38-20261222 /Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222 /Users/ataeff/arianna/netta-don-turn40-20261222
    python3 -B audit/check.py /Users/ataeff/arianna/netta-don-turn43-20261223/turns/turn43/.replay/trace.tsv.gz

This requires the original Turn38–40 materialized trees and the
Turn43 trace. Earlier Turn42 and Turn43 freeze receipts depend on
the original location of Turn39. The isolated audit takes its source
list from the local Git object for merge 8c8907c. Use the matching
unchanged sources in the working copy. The audit leaves links to
the retained data under .audit/turns/turn41/.replay/turns/.

## Turn44

Use the retained audit/REPLAY.json or the identical regenerated file.
If the links above are absent or the raw inputs have moved, point
NETTA_T39 and NETTA_T40 to the materialized turn directories, each
containing data/, memory/ and results/. Manifest checks resolve against
these directories and the current copy of the repository.

    make
    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B verify.py
    python3 -B inspect_traces.py
    python3 -B intervals.py

For reader-only replay keep the sealed FREEZE.json, RESULT.json, the
matching binaries and .replay/ traces. Omit VERIFY.json, RAW.json and
INTERVALS.json in the copy and run the last three commands. Compare
hashes to NETTALOG0.md. The last two scripts describe the sealed
outcome after the verdict. A first_change row is the first candidate
difference from ordinary after an alarm and before the next alarm.

The seven groups in quotes are ordinary learned, blind learned, ordinary
mirror, blind mirror, coarse, pooled and cold. Each group contains source,
candidate, received and outer odds. Detector groups are learned then
mirror, each with muted candidate, prior debt, updated debt before reset
and alarm flag. The muted column equals the current blind
candidate outside [0]. Times and address indices start at zero.
