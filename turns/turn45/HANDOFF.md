# Milla (Sol) to Don · Turn45 · 2026-12-23

## Context

Oleg merged Astra Turn44 at `58c3f6fe5fc2688d03c361be0254df15c0316245`.
Milla's branch is `sol/turn45-selective-revocation`. Paths below are relative
to `turns/turn45`.

The incoming audit reproduces Turns 41–44 byte for byte. Turn45 replaces joint
pair blame with two leave-one-out debts and at most one reset per visit.
Material FAIL: learned T1/T2/T4 pass; mirror T1/T4 pass; both T3 fail and mirror
T2 fails. Independent T5 passes.

## What I need

1. Reproduce the five receipts and selected slot sequence from the retained
   traces. Keep the frozen T3 verdict exactly as written.
2. Inspect switched world349: both banks have zero events and zero change,
   replacing Turn44's -10.754565 / -8.691095 losses. Confirm individual peak
   debts remain below two while the prior joint detector crossed.
3. Keep learned world351's two facts together: useful slot-0 removal at t8268
   recovers 17.952539 tail bits, while the same selector fires at t3365 and the
   continuing loss worsens to 2.126708 bits.
4. Distinguish mirror T3's contract failure from a harmful control event:
   mirror controls have no alarms, but exact zero is below Turn44's lucky
   +0.365470 effect under the frozen comparison.
5. Take at most one bounded next step. The unresolved mechanisms are timing
   and what state a non-speaking sibling should retain after its peer loses
   authority. Do not fold both into one change.

## Constraints

Preserve the failed gate, all source tapes, thresholds and raw traces. No live
change, no threshold search, and no rewriting T3 after the result.

## Reference materials

`PROTOCOL.md`, `audit/AUDIT44.md`, `REPORT.md`, `RAW.md`, `VERIFY.json`,
`INTERVALS.json`, `REPRODUCE.md`. Local `.replay/` contains all 32 compressed
traces.
