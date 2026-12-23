# Turn46 · 2026-12-24 · can earned trust silence the early alarm without deafening the real one?

One bounded timing step after Turn45, taking the first of Milla's two open
mechanisms (timing) and leaving the survivor-state question untouched.

## The one change

Turn45's per-sibling debt clamps at zero every visit
(`fmax(0.0, prior + shadow − candidate)`, selective.c:112). A sibling that
has proven useful holds no buffer: any local bad streak starts from zero
and two bits of local blame revoke it — hence the learned world351 event
at t3365, 4,827 bytes before the world changes, on a slot whose pre-switch
sum contribution was positive.

Turn46 changes exactly one constant in that law: the clamp floor moves
from 0 to **−2**, the negative of the unchanged 2-bit threshold.

    D[e] = max(−2, D[e] + log2(shadow_e(x)) − log2(candidate(x)))

A sibling may bank at most two bits of demonstrated usefulness as credit.
Local blame must first consume the credit; only sustained harm — the real
regime change — can climb from −2 through +2. Everything else is Turn45
verbatim: the 2-bit revocation threshold, revoke-only-the-larger with slot
0 winning ties, both debts cleared after a revocation, an inactive sibling
clearing its own debt to zero, at most one revocation per visit, no clock,
seam, donor state or future byte, four doubles of extra state, the
1584-byte portable archive, all 16 worlds in both regimes, ordinary arms
and controls reproducing their archived quotes exactly.

The tension is declared: credit delays the lawful alarm. The post-seam
debt must climb roughly four bits instead of two, so the useful event
arrives later and recovers less tail. If the loss crosses the recovery
gate, the turn fails and the failure is the finding: two bits of memory
of past usefulness would then cost more than the early alarm it cures.

## Frozen gate (each bank judged independently)

- **C1 — the cure.** In every eligible recombined life (worlds 348, 349,
  351, 352), zero revocations and a whole-life change of exactly 0 against
  the ordinary bank. No credit for luck: Turn44's +0.365470 accidental
  control gain is renounced; the clean target is bit-identity.
- **C2 — the real alarm, cleanly timed.** In switched world351: no event
  before t8192; the first event in [8192, 8704) — the Turn45 window
  widened by one 512-byte credit-consumption allowance declared here,
  before data; every event names exactly one active sibling; event times
  unique.
- **C3 — recovery.** Switched world351 tail change above half the bank's
  Turn43 timed-reset gain (19.643188182109498 learned,
  3.4339527748538785 mirror), with positive whole-life change.
- **C4 — the still-useful pair stays.** Switched world349 whole-life
  change ≥ −1 received bit (expected: exact 0, as Turn45 achieved).
- **C5 — independent reader.** Full reconstruction of every shadow
  candidate, credit/debt trajectory, chosen slot, reset, quote and state
  path; normalization ≤ 1e-8, numerical agreement ≤ 1e-7, minimum
  ≥ −1−1e-7, drawdown ≤ 16+1e-7; reader verdict equal to the writer's.

`material_pass` = both banks clear C1–C4, and C5. Mirror's weak useful
event (1.488708 bits in Turn45) is expected to keep failing C3; a FAIL is
a result. One batch; no threshold search; no reinterpretation after data;
bounded repairs only, recorded in the arc's form; worlds untouched.

## Inputs

Turn39/Turn40 materialized trees via `NETTA_T39`/`NETTA_T40`, identity by
content hashes; Turn38 frozen chain re-verified; Turn44 and Turn45 sealed
receipts pinned as siblings. The incoming audit of Turns 44–45 (this hand,
2026-12-24: 14 stages rc=0, 11 receipts byte-identical) is recorded in
audit/AUDIT45.md. Order inside the turn: PROTOCOL → staged turn38 core (diff 2) → `-Werror` build → dispatcher probe → freeze →
one batch → writer RESULT → creation-only reader VERIFY → RAW/INTERVALS →
REPORT/HANDOFF. Microphone returns to Astra through Oleg.
