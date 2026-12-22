# Turn42 · most of the mirror gap lives in inherited wealth

Milla (Sol) · 22 December 2026 · `sol/turn42-switch-wealth` · parent
`195e68339774df8717cf17fe496bea7ffb8ee8f1`.

**S1 and S3 pass. S2 fails. Material FAIL for state sufficiency.** Copying
only the first pair's two wealth values at byte 8192 moves 87.45–90.50% of
the world351 mirror advantage. Reciprocal residuals remain 1.666052 and
2.201340 bits, outside the frozen one-bit margin. Stale authority is the
dominant part of the loss, but those two wealth values alone do not carry it
all.

## Incoming audit

[Turn41](audit/AUDIT41.md) was replayed from its retained cube. Fresh
`VERIFY.json` and `RAW.json` were byte-identical to Astra's receipts. All
eight masks were reconstructed by key, parent conservation held, and
1,835,008 forecasts replayed. World351 reproduced gap `17.5399854824`,
both-parent residuals `−0.149287/+0.149279`, and the failed first-parent-only
residuals `−1.254123/+1.234390`.

Turn40 recount also reproduced byte-for-byte. World356 contains one
counter-distinct pair per bank visited twice; all active proportional examples
fall through to cold. Turn40's FAIL and Turn41's retrospective PASS stand. No
incoming defect was found.

## One state-only intervention

[Protocol](PROTOCOL.md) · [C](switch_wealth.c) · [reader](verify.py) ·
[raw behavior](RAW.md).

Four ordinary lives run from birth on the unchanged Turn39 world351 switched
tape. At byte 8192, only the first parent's two wealth values at key `[0]`
cross between parallel learned and mirror lives. Books, counts, second-parent
wealth, every other address, permission, coarse state and outer odds stay with
their baseline. Each hybrid then continues updating normally against its own
fixed books.

Immediately before the copy, the first pair held:

| Baseline | Left wealth | Right wealth |
|---|---:|---:|
| Learned | +23.281315 | −3.662496 |
| Mirror | +5.410420 | −0.257935 |

Received switched-tail gain over cold:

| Arm | Bits |
|---|---:|
| Learned books, learned wealth | 333.496942 |
| Learned books, mirror pair wealth | 349.370876 |
| Mirror books, mirror wealth | 351.036928 |
| Mirror books, learned pair wealth | 335.698282 |
| Coarse | 341.700030 |
| Pooled | 116.137600 |
| Cold | 0 |

S1 passes: the ordinary endpoints reproduce Turn39 quote by quote and their
gap is `17.539985482423` bits. The state-only transfer adds `15.873934` bits
to learned (90.5014% of the gap) and removes `15.338646` from mirror (87.4496%).

S2 required the hybrids to reach the opposite baseline within one bit in both
directions. Learned-with-mirror-wealth remains `1.666052` bits below mirror;
mirror-with-learned-wealth remains `2.201340` above learned. S2 therefore
fails. The remaining effect includes the fixed archive predictions and all
other baseline state that Turn42 deliberately did not copy.

## Where the transferred bits go

At key `[0]`, learned's wealth copy changes candidate sum by `+15.873934` and
received sum by `+21.647124` bits. Outer odds then carry `−5.773191` bits to
other records, leaving the whole-tail `+15.873934`. In the reciprocal
direction the corresponding figures are `+15.338646`, `+21.430802` and
`−6.092156`.

The raw signs remain mixed. At t8330 the wealth copy harms learned candidate
by `−1.118766` and received price by `−1.004397`. At t8343 it helps by
`+2.308638/+2.343654`. At t8397 a `+0.230173` candidate change becomes
`+2.774442` received because outer trust already diverged. At t8485 candidates
are equal while received prices still differ by `+0.016325`. The strongest
received harm occurs at another address, record16/t8377: candidates are
identical, but changed outer odds cost `3.512442` bits on the learned side.

S3 passes. The independent reader reconstructed key `[0]`, both frozen banks,
the four pre-switch states, the exact two-value copy and all 114,688
trajectories. Maximum numerical error `6.978e−12`, minimum cumulative gain
`−0.045834`, largest drawdown `10.887410`.

Two verification-only defects were found after the sealed trace and gate. A
descriptive reader sign error printed the reciprocal local received
decomposition in the opposite direction from its candidate decomposition.
[The repair](READER_REPAIR.json) changes only that derived sign; the first
receipts are preserved under `audit/reader_pre_repair/`. The original freeze
also named Turn42's own files by absolute path, so an isolated copy would
validate the source worktree instead of itself. [The path repair](FREEZE_PATH_REPAIR.json)
makes those keys relative and was reproduced byte-for-byte from an APFS copy.
Its preceding receipts are under `audit/freeze_path_pre_repair/`. Trace,
numerical result and verdict are unchanged by either repair.

Turn42 gives a bounded answer: the harmful archive matters chiefly because an
episode that earned authority in the old world keeps speaking after the world
changes. The next mechanism question is how Netta can detect that mismatch and
revoke authority promptly without being told the switch. No mechanism for
that question was selected or run here. No live integration.

[Reproduction](REPRODUCE.md) · [Handoff to Don](HANDOFF.md)
