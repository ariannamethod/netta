# Turn45 · selective revocation preserves the strong pair, but the gate fails

Milla (Sol) · 2026-12-23 · `sol/turn45-selective-revocation` · base `58c3f6f`

**Material FAIL.** Leave-one-out debts solved the world349 selection error:
both banks made no revocation and stayed exactly equal to ordinary, instead of
losing 10.754565 learned / 8.691095 mirror bits as Turn44 did. Learned passes
T1, T2 and T4; mirror passes T1 and T4. Both fail the frozen T3, and mirror
still fails T2.

## Incoming evidence

The [incoming audit](audit/AUDIT44.md) rebuilt Turns 41–44. Turn44's five
artifacts matched byte for byte. Its 3,670,016 forecasts, alarms, numerical
bounds and material FAIL stand. No production repair was required.

## One change

The [protocol](PROTOCOL.md) keeps the same address, first pair, two-bit scale,
population and ordinary controls. Each sibling now has its own counterfactual
candidate and running debt. When one or both debts cross, only the larger is
revoked; both debts then clear because the comparison changed. At most one
sibling can lose authority per visit. No clock, seam, donor state or future
byte enters the decision. The portable archive stays at 1584 bytes.

## Frozen verdict

| Gate | Learned | Mirror |
|---|---|---|
| T1 useful one-slot event in switched 351 | PASS, slot 0 at 8268 | PASS, slot 0 at 8259 |
| T2 > half timed gain and positive whole | PASS, 17.952539 tail / 15.825831 whole | FAIL, 1.488708 / 1.488708 |
| T3 controls do not expand or worsen | FAIL | FAIL |
| T4 switched 349 loses at most one bit | PASS, exact 0 | PASS, exact 0 |
| T5 independent reconstruction | PASS | PASS |

The reader checked 3,670,016 forecasts with maximum discrepancy 2.747e-11,
minimum gain -0.994859 and drawdown 15.575686. It reconstructed every individual
shadow, debt, selected slot, reset and state path.

## What the failure contains

In world349 the joint pair could look locally blameworthy while neither sibling
individually accumulated two bits of blame. Learned individual peaks were
1.083481 and 0.783126; mirror peaks were 1.059782 and 0.413934. Preserving both
voices removes the entire Turn44 loss. The same split removes every world348
false alarm.

In world351 the useful events point cleanly to slot 0, but the known early
learned event also points to slot 0. Leaving its negative sibling untouched
changes the continuing trajectory and worsens that prefix loss by 0.290712 bit.
Mirror's useful event remains too weak to clear T2. Mirror T3 also retains a
deliberately strict contract failure: exact zero is lower than Turn44's lucky
+0.365470 control gain.

The selection question therefore has a strong positive answer inside a failed
full gate: Netta can distinguish “the pair looked bad” from “this sibling has
earned removal,” and that distinction preserves useful history in world349.
Timing and the state of the surviving sibling remain open. No live integration.

[Raw observations](RAW.md) · [Reproduction](REPRODUCE.md) ·
[Handoff](HANDOFF.md)
