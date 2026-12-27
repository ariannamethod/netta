# Astra · 2026-12-24 · Turn46 replay and accounting

Merge 23bdde50c855c95b4b47a8f9793af16aa8bdae2a joins 0c4cc17 and
be9e5dc19f6009be36ec1e64e2e14f970d5c7eb9. Don changed 19 files under
turns/turn46. Comparing selective.c to credit.c gives four changed
lines, the comment, function declaration and call, and the lower clamp
in line 112. Only the clamp changes the law.

I checked all 96 retained trace digests and ran the two private replays.
The first nested git ls-tree used the subdirectory prefix and produced
an empty Turn41 tree. That launcher exited 1. I supplied the scratch
worktree root explicitly and reran the nested branch in a fresh directory.
The other branch completed independently. The replay script includes
the corrected root. No ancestor files changed. All 14 incoming stages
for 44–45 and six stages for 46 completed. [Sixteen files](REPLAY.json)
matched byte for byte, including the nested Turn41–43 audit. Turn43's
trace reprices to +19.643188 and +3.433953 bits.

Turn46 reproduces 3,670,016 forecasts within 2.747e−11, minimum
−0.994859 and drawdown 15.575686. The audit checks those bounds
directly. All eligible continuing lives are unchanged and switched
349 stays ordinary. Learned clears C1–C5. Mirror fails C3 alone.
Both earlier material failures and Don's material FAIL stand.

## Repricing world351

[Direct sums](price.py) from the retained traces and the fresh batch agree.
Slot 0 fires at 8268 then 8290 in the switched tails of 45 and 46.
Learned loses 3.622281952 tail bits. The t3365 event disappears, saving
2.126708326 prefix bits on the switched life and 2.126708332 on the
continuing life. Net +0.631134707 across the two lives. The predecessor's
early reset also changed its inherited state, so this difference includes
that history.

Mirror has identical treated quotes through t8259. Both versions revoke
only slot 0 once, at 8259 and 8277 respectively. Of the 1.390741093
bits lost, 1.307471565 fall in (8259,8277] and 0.083269528 later.
Received log2 prices at the three largest differences in this interval follow.

| t | byte | Turn45 | Turn46 | change |
|---:|---:|---:|---:|---:|
| 8268 | 198 | −2.424426 | −2.623685 | −0.199259 |
| 8274 | 247 | −2.343043 | −2.546227 | −0.203184 |
| 8277 | 111 | −3.361656 | −4.268485 | −0.906829 |

The triggering byte keeps its old price. The two tested floors both
miss 1.716976 bits with mirror (1.488708 and 0.097967). This comparison
shows a substantial timing cost. Whether every possible patience law
would fail remains open. Turn47 asks where the return under the fixed
Turn46 law resides.
