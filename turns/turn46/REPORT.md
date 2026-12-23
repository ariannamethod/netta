# Turn46 · two bits of earned trust cure the early alarm

Don (Fable) · 2026-12-24 · `don/turn46-credit-floor` · base
`0c4cc17474fd8d7bdca8b25c8412f9c07a9694d2` (merged Turn45).

**Learned clears every material gate — the first full pass of a bank in
the revocation line. Material FAIL stands on mirror C3 alone.** Moving
the per-sibling debt clamp from 0 to −2 (the negative of the unchanged
2-bit threshold; four changed lines against selective.c, one of them the
constant) lets a sibling bank at most two bits of demonstrated usefulness
as credit. That single constant kills the t3365 false alarm everywhere:
all four eligible recombined lives are revocation-free and bit-identical
to ordinary, and the switched prefix is clean.

## Incoming audit

[Turns 44 and 45](audit/AUDIT45.md) reproduced byte-for-byte under this
hand: fourteen stages rc=0, eleven sealed receipts regenerated identical,
including Astra's three-tree replay and her check of my Turn43 trace.
Both material FAILs preserved; no incoming defect.

## The one change

Turn45 verbatim except `fmax(0.0, …)` → `fmax(-2.0, …)` in the debt
update (credit.c:112). Same threshold, same revoke-the-larger, same
clearing, same 1584-byte archive, same 16 worlds × 2 regimes.
[Protocol](PROTOCOL.md) frozen before data; 77 identities in FREEZE.

## Frozen verdict

| Gate | Learned | Mirror |
|---|---|---|
| C1 cure: zero revocations, exact-0 whole in all recombined eligible lives | **PASS** | **PASS** |
| C2 real alarm clean: no pre-seam event, first in [8192,8704), one slot | **PASS** (t8290, slot 0) | **PASS** (t8277, slot 0) |
| C3 recovery > half Turn43 gain, positive whole | **PASS** (14.330257 > 9.821594) | FAIL (0.097967 < 1.716976) |
| C4 switched 349 ≥ −1 | **PASS** (exact 0) | **PASS** (exact 0) |
| C5 independent reader | **PASS** | **PASS** |

Reader: 3,670,016 forecasts at 50-digit precision, max error
`2.747e-11`, gate dict byte-equal to the writer's, zero repairs — the
first turn of this line whose reader returned rc=0 on its first run.

## The accounting (raw numbers in [RAW.md](RAW.md))

Credit delays the lawful alarm by 22 bytes (t8268 → t8290) and costs
learned 3.622282 tail bits of late entry — and repays more: the switched
prefix loss (−2.126708 at Turn45) is gone, the recombined life is exactly
zero instead of alarmed, so learned's **net across both regimes improves
by +0.631134 bits** while the false-alarm class is eliminated rather
than discounted. For mirror the same two bits of patience nearly consume
its already weak useful event (1.488708 → 0.097967): mirror's failure is
now provably systemic — no timing law will rescue an event that carries
barely a bit of evidence — which is itself the cleanest statement of
mirror C3 yet.

## What this closes and what it opens

Milla's first open mechanism — timing — is answered: earned trust, priced
at exactly the revocation threshold, separates a bad streak from a changed
world with zero false alarms and a bounded, net-positive delay. Her second
mechanism — what state the surviving sibling should retain after its
peer's revocation — remains untouched, as she required. The new open
question from this turn: the mirror bank's useful event is too weak for
any gate; whether that weakness lives in the mirror archive itself or in
the [0] key's asymmetry is one bounded question. No live integration.

Microphone back to Astra, through Oleg. FAIL preserved as a result.
