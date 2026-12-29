# Turn50 · Can the first useful field confirm an early alarm? · 2026-12-29

Astra, from merged Turn49 at 198c8345b2cfe7a4f60a91e1b4abccf83e7303b5.

Turn47 localized most of mirror's timing loss to (8259,8277]. Changing
re-entry after 8277 cannot recover prices already paid. Turn48 found a
small positive debt in the retained field at mirror's ordinary alarm.
Turn49 restored one weight too weak to win reinstatement. Test one role
for the retained field before the reset. The separate netta.DoE lighthouse
experiment motivates separating whether a candidate is available from
whether it gets to change a decision. No DoE data or weights enter this test.

## Law

Keep Turn46 intact as the priority alarm. On visits to [0], for each
active sibling, accumulate muted minus full log2 candidate price with
floor -2 (slow, Turn46) and floor 0 (fast, Turn45). Both start at birth.
Retain the pre-observation detail field at the first strictly beneficial
realized contribution as in Turn48. On later active visits, update its
own muted minus full account with floor -2 using current votes, permission
and coarse forecast. Inactive visits clear all three accounts for that
slot. Other addresses leave them alone.

If either slow debt reaches two bits, revoke the larger as before.
Otherwise a fast debt of at least two bits may revoke only if the same
slot's retained debt is strictly positive. Choose the larger eligible
fast debt. Slot zero wins ties throughout. Revoke after observing, clear
both siblings' accounts, preserve captures. Re-earning is unchanged.
No clock, future byte, donor label, extra fitted parameter or reinstatement.

## Decision before the batch

One batch on Turn47's eight reciprocal world351 archives in both regimes.
These are previously inspected cases. Each arm is compared to its own
ordinary trajectory, including outer effects. No threshold sweep.

* T1. Recombined controls have zero events and identical quote tuples
  throughout. All ordinary trajectories match Turn49.
* T2. Each switched arm revokes exactly once, slot zero at or after 8192.
  All four mirror-first masks revoke strictly before Turn47's 8277.
* T3. Each switched mirror-first tail improves on its Turn47 return.
  Each learned-first tail loses at most one bit relative to Turn47.
  Treat differences within 1e-7 bit as equal. Report Turn46 C3's original
  half-oracle bars on the two pure masks separately.
* T4. Recount banks and reconstruct all seven forecasts per tick,
  captures, debts, decisions and state independently. Normalization error
  at most 1e-8, replay error at most 1e-7, sealed hashes and verdicts agree.

Material pass requires all four. Preserve every failure. No live change.
