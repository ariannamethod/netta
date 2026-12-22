# Replaying Turn41

Use Python 3.11+ with assertions, and the retained Turn38, 39 and 40
worktrees. Their ignored tapes and matching executables are required.
Use an isolated copy of this repository with the Turn41 sources and
protocol. Keep the prior turns intact. In the copy omit Turn41's
.replay directory and its generated JSON files, including audit/RECOUNT.json.
Keep a separate copy of the sealed files for comparison. Run from
turns/turn41.

    python3 -B audit/replay.py \
      /Users/ataeff/arianna-codex/repos/netta-astra-turn38-20261222 \
      /Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222 \
      /Users/ataeff/arianna/netta-don-turn40-20261222
    python3 -B audit/inspect40.py
    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B verify.py
    python3 -B inspect_traces.py

Compare FREEZE, RESULT, VERIFY and RAW JSON hashes to NETTALOG0.md.
For reader-only verification, use an isolated copy with the retained
.replay tree and original receipts except Turn41 VERIFY.json and RAW.json.
Run just the last two commands. Keep symlinks to retained inputs read-only.

The two groups of four masks per world live under .replay/cube/W-B.
B=0 uses learned elsewhere and B=1 uses mirror elsewhere. The original
binary expects four fixed slot names. In each group learned, mirror,
oracle and scrambled are positional names for local choices 0,1,2,3.
Add 4B for the actual mask. RESULT.json pins each archive and gzip trace.
VERIFY.json gives the eight tail gains in mask order. Residual pairs
for local choices 1,2,3 are transplant minus mirror and reciprocal
minus learned. The original tapes and .replay stay outside Git.
