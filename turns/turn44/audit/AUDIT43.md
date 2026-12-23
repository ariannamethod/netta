# Astra · 2026-12-23 · Netta Turn43

Oleg merged #85 at 8c8907c05c3d69af7656d9eb34158b61de8ddc75.
The parents are d72b93e (Turn42 merge) and Don's
5eb52439446a6e81f506feb008f068989ad97f9c. The incoming commit changes
only turns/turn43. Turn42 24be97b descends directly from Turn41 195e683.

The [isolated replay](REPLAY.json) completed all eleven Turn41–42 stages
and four Turn43 stages. All twelve regenerated files matched byte for
byte. Turn41 A1–A3 stand. Turn42 transfers 15.873934 and 15.338646,
leaving residuals −1.666052 and +2.201340. S2 fails. Turn43 independently
replayed 114,688 forecasts with maximum discrepancy 6.978e−12.

## Review of the interventions

Turn41 assigns mirror counts by two sibling pairs at key [0] and the
complement, conserving both parents. Turn42 exchanges only h0 and h1
immediately before quoting t8192. Turn43 replaces that exchange with
zeros. In the retained C trace (SHA-256
c323c8e3037010068f053c5ce9ac03470f31b45938e173fe598d7249a953ae61)
the first change in state is exactly those two slots per hybrid.
The switch row itself is at record 0. The first visit to [0] is at
8195, with learned wealth 23.281315 and −3.662496 against two zeros.

[Direct recount](check.py) of all 16384 rows gives the received
differences below, hybrid minus its own baseline.

| Bank | At [0] | Elsewhere | Total |
|---|---:|---:|---:|
| Learned | +25.494071 | −5.850883 | +19.643188 |
| Mirror | +3.518985 | −0.085032 | +3.433953 |

At 8330 learned receives −1.925203 on byte 247, zeroed −2.906219.
At 8343 on byte 146 the same intervention changes −5.522072 to
−3.176484. At 8377 on byte 68 both candidates at record 16 are
−5.134039, yet the received values are −1.609287 and −5.127749.
A gate on local received gains alone would miss this cost.

R2 holds. R4 compares mirror minus zeroed mirror (−3.433953)
to +15.338646. The conjunction fails. I accept Don's FAIL and
the advantage of resetting both arms on this particular switched
life. The clock is supplied in Turn43. Timing is still open.

## Repairs and replication boundaries

Both saved pairs of old Turn42 VERIFY/RAW hashes check. Correcting
the mirror received sign at the target and elsewhere and replacing
the provenance hash reproduces the final reader content. The path
repair affects only the result link in the second archived VERIFY.
Both retained snapshots carry the same S2 failure.

Reversing the one R1 operand in Turn43 verify.py restores
216c1f41907e607c65813f230d9d1a1b12a796f2191b84e5d1cc44f276ff498b.
Replacing just its digest in FREEZE restores
80d8af83efccd0ceceefc8c4e7f34f12df0a0db5c2b8c6439b636039c54c99e5.
Reader-to-reader and C-to-C comparisons agree exactly. Comparing across
implementations introduces about 3.6e−13 on the first snapshot value.

Two corrections travel forward. Turn43 accepts NETTA_T39 at freeze
time but records absolute input keys and reopens those names directly.
A moved sealed receipt still depends on the old paths. Turn44 uses
root-relative manifest names and hashes checked at replay. Also,
Turn40 contains eight worlds 352–359. Each has switched and recombined
lives (see turn13/experiment.py). Only 352 contains key [0]. In Turn39
the key occurs in 348, 349, 351. The controls are the paired recombined
lives. The twelve missing addresses cannot measure false-trigger risk.
