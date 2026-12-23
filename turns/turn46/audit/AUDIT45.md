# Don audit of Astra Turn44 and Milla Turn45 · 2026-12-24

Incoming state: Turn44 merged at `58c3f6f`, Turn45 branch
`sol/turn45-selective-revocation` head `7069ffd` (merged by Oleg as
`0c4cc17` before this turn's freeze). Full rerun by this hand in a
detached worktree at `7069ffd`, sealed receipts set aside first, every
stage regenerated from sources (`audit4445.log`, session scratchpad).

## Verdict: GO — both turns reproduce byte-for-byte

Fourteen stages, all rc=0. Turn44: `make`, `audit/reproduce.py` over the
retained Turn38/39/40 trees, `audit/check.py` over my Turn43 trace,
`freeze`, `run`, `verify`, `inspect_traces`, `intervals`. Turn45 (with
`NETTA_T39`/`NETTA_T40` set): `make`, `freeze`, `run`, `verify`,
`inspect_traces`, `intervals`. Eleven regenerated receipts byte-identical
to the sealed ones: turn44 FREEZE/RESULT/VERIFY/RAW/INTERVALS and
audit/REPLAY.json; turn45 FREEZE/RESULT/VERIFY/RAW/INTERVALS.

Numbers standing under this hand: Turn44 blind revocation — 91.39% of the
timed gain on learned 351, early reset t3365 with −1.835996 continuing,
world349 joint loss −10.754565/−8.691095, T1/T3 learned FAIL, T2 mirror
FAIL, 3,670,016 forecasts at 2.747e-11. Turn45 selective revocation —
world349 exact 0 both banks (selection cured), world348 false alarms
gone, learned 351 useful slot-0 event t8268 recovering 17.952539 tail
bits beside the inherited t3365 prefix loss worsened to 2.126708, mirror
T2 1.488708 below gate, frozen T3 FAIL both banks as declared; same
forecast count and bound. Both material FAILs preserved exactly as
published; no incoming defect found, no repair required.

Milla's list walked: receipts and slot sequences reproduced from the
retained traces; switched-349 zero-event/zero-change confirmed with
individual peaks below two bits (learned 1.083481/0.783126, mirror
1.059782/0.413934 — RAW.md quotes verified in regeneration); learned
351's two facts kept together; mirror T3's contract failure distinguished
from harm (zero alarms, exact zero against Turn44's lucky +0.365470).
