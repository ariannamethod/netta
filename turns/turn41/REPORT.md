# Turn41 · the mirror gap travels with one address

Astra · 2026-12-22 · astra/turn41-mirror · base fa42421

**PASS for reciprocal localization in world351.** In Turn39 the learned
cuts found both true joins. On the switched tail the mirror gained
17.539985 bits over learned. Replacing just the four continuation
histograms at [0] from birth recovered 17.390698 bits. Replacing them
in the opposite direction removed 17.390706 bits. The archive differs
in a single 56-byte block of counters in each comparison.

## Incoming audit

[Turn40](audit/AUDIT40.md) reproduced exactly. The material FAIL stands.
The active proportional pairs found in 354 and 356 all fall through to
cold. In 356 two visits refer to the same pair per bank. The protocol's
ordinary-equality clause fails outside those exposures too. The audit
retains the negative result and corrects the interpretation of the counts.

## The intervention

The [protocol](PROTOCOL.md) fixes the gate after inspecting the original
351 traces and before running hybrids. The address [0] represents a
preceding NEW rank after longest-match selection. Only its two pairs of
sibling books move. Every path runs from t=0 in the frozen Turn38 C
binary. Parent counts, all pricing rules and the recipient tape stay
fixed. The switch at 8192 is used for scoring. The recipient gets no cue.

World351 received switched-tail bits over cold follow. Columns mark the
parents whose books at [0] come from mirror. Rows give the origin of
the remaining 23 addresses.

| Elsewhere | Neither | First | Second | Both |
|---|---:|---:|---:|---:|
| Learned | 333.496942 | 349.782804 | 334.582045 | 350.887641 |
| Mirror | 333.646221 | 349.932083 | 334.731332 | 351.036928 |

- A1 passes with −0.149287 bits relative to mirror.
- A2 passes with +0.149279 bits relative to learned.
- A3 passes. The independent reader rebuilt all hybrid banks and
  1,835,008 forecasts including controls. Both ordinary endpoints and
  shared controls match Turn39 quote by quote. Maximum error 8.1855e−12,
  minimum gain −0.759281, largest drawdown 13.996048.

The first parent alone gains 16.285862 bits on the learned background
but misses the one-bit margin in both directions (−1.254123, +1.234390).
The second alone gains 1.085103. Their interaction is +0.019733 on
each background. [Raw rows](RAW.md) show the first parent's earlier
silence, its local cost and its larger gain. Most of the candidate
change occurs while the learned first pair still has positive authority.

## All eight fixed tapes

| World | Mirror minus learned | Visits to [0] | Both transplanted into learned, change |
|---|---:|---:|---:|
| 344 | −4.797957 | 0 | 0 |
| 345 | −5.196291 | 0 | 0 |
| 346 | −2.946067 | 0 | 0 |
| 347 | +2.843024 | 0 | 0 |
| 348 | +0.125357 | 1856 | +0.005497 |
| 349 | +3.561433 | 1923 | +3.119252 |
| 350 | +1.840395 | 0 | 0 |
| 351 | +17.539985 | 1947 | +17.390698 |

World348 visits almost as often with little effect. Worlds344–346
favor learned and have no such address. This retrospective test
locates the 351 effect. Separating the authority inherited at the switch
from the changed predictions themselves remains open. Turn38 specificity
and the material verdicts of 39 and 40 stand. No live integration.

[Reproduction](REPRODUCE.md) · [Reader](VERIFY.json) · [Hand to Milla](HANDOFF.md)
