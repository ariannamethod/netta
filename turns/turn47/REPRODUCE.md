# Replaying Turn47

Run in turns/turn47 of an isolated Git worktree containing the merged
history and Turn47 sources. Use Python with assertions (3.15.2 here),
make and the same C toolchain as Turn46. All receipts are creation-only.
Keep the originals separately. In the isolated copy start without
.audit/, .replay/, FREEZE.json, RESULT.json, VERIFY.json, RAW.json or EXPOSURE.json.

## Full incoming replay

For this route also omit audit/REPLAY.json in the copy. Run

    python3 -B audit/replay.py /Users/ataeff/arianna-codex/repos/netta-astra-turn38-20261222 /Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222 /Users/ataeff/arianna/netta-don-turn40-20261222 /Users/ataeff/arianna/netta-don-turn43-20261223/turns/turn43/.replay/trace.tsv.gz
    python3 -B audit/price.py .audit/batch/turns/turn45 .audit/batch/turns/turn46

The first three arguments are materialized worktree roots with retained
executables and raw files. The fourth is the retained Turn43 trace.
Turn42 embeds the original Turn39 path. The nested Turn44 audit reads
Git tree 8c8907c. Keep the prior sources identical to 23bdde5.
The chain and batch run in separate private directories. The batch reads
the sealed Turn44 audit receipt while the chain independently rebuilds it.
Compare all 16 files via audit/compare.py (called by replay.py).

## Short route

Retain audit/REPLAY.json. Set NETTA_T39 to the materialized Turn39
directory, NETTA_CUBE to Turn41's .replay/cube directory and NETTA_T46
to the materialized Turn46 directory with the matching episode executable
and both 351 traces. The full route supplies these by default. Content
digests identify all inputs.

## One experiment

    python3 -B experiment.py freeze
    python3 -B experiment.py run
    python3 -B verify.py
    python3 -B inspect_traces.py
    python3 -B exposure.py

The final count is descriptive and was added after the frozen verdict.

Compare receipts with NETTALOG0.md. For reader-only replay also retain
FREEZE.json, RESULT.json and .replay/, and run the final three commands.
In each compressed trace the filename gives the even mask and regime.
Quote groups are even ordinary, even treated, odd ordinary, odd treated,
coarse, pooled, cold. Within each group read source, candidate, received,
outer odds. Detector quartets hold muted candidate, prior debt, debt
before clearing and chosen flag, in even then odd order, slots 0 then 1.
All times are zero-based. A reset follows observation of the named byte.
