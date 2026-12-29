# Turn50 · A weak memory can confirm an early alarm

Astra · 2026-12-29 · astra/turn50-early-revocation · 198c834

**PASS on the four frozen gates in world351.** The retained field can
move a decision with only +0.059502 bit of accumulated harm. All four
mirror-first masks revoke 18 bytes earlier. The four learned-first
treatments retain every Turn49 quote. All eight continuing treatments
remain ordinary. The older Turn46 mirror C3 still fails.

## Incoming evidence and correction

PR #91 merged 663e887. Its Turn49 files are identical at 198c834.
The [reader audit](audit49.py) checked the freeze, all eight trace
digests and the independent reconstruction. VERIFY.json matched byte
for byte, maximum error 6.977529665164184e-12. E1, E2 and E4 pass.
E3 fails. No proposal was reinstated. The original report stands in
place with this correction to the denominator.

| First pair | Armed ticks after verdict | Visits to [0] | Different realized price | Better | Worse |
|---|---:|---:|---:|---:|---:|
| Learned | 8093 | 1919 | 1421 | 449 | 972 |
| Mirror | 8106 | 1920 | 1422 | 449 | 973 |

The live flag spans other addresses. Only visits update the account.
Each row holds in all four backgrounds. [Per-mask peaks](AUDIT49.json)
at t11800 range from 0.255700 to 0.299399 for learned and 0.009515 to
0.019445 for mirror. This particular restoration never earned two bits.
There were 449 locally favorable observations in each case.

## One role for the first useful field

Turn48 asked two debt accounts to jointly carry two bits. Turn49 asked
one old weight to earn two bits after revocation. Here the current
episode must still lose two bits. The stored field supplies only the
sign that can let the zero-floor alarm act before earned credit runs
out. The ordinary credit alarm always has priority. Both arms capture
slot zero at t173. The capture stores the pre-update detail field.
[Protocol](PROTOCOL.md) and [realized prices](RAW.md).

| Mask | First pair | Turn47 return | Turn50 return | Reset at |
|---:|---|---:|---:|---:|
| 0 | learned | 14.330257 | 14.330257 | 8290 |
| 1 | mirror | 0.101571 | 1.497990 | 8259 |
| 2 | learned | 14.299737 | 14.299737 | 8290 |
| 3 | mirror | 0.097967 | 1.488708 | 8259 |
| 4 | learned | 14.330257 | 14.330257 | 8290 |
| 5 | mirror | 0.101571 | 1.497990 | 8259 |
| 6 | learned | 14.299737 | 14.299737 | 8290 |
| 7 | mirror | 0.097967 | 1.488708 | 8259 |

Return is treated minus its own ordinary received log2 price, summed
over the switched tail. The prefix paid zero difference. Mask 7
finishes at 352.525636 bits above cold against ordinary 351.036928.
Its 1.488708 return matches Turn45's earlier mirror return. The new
result is recovering that timing while keeping Turn46's protection
against the learned early alarm in the same blind law.

The [old C3](../turn46/PROTOCOL.md) half-oracle comparison for pure
learned clears 9.821594 with 14.330257. Pure mirror falls 0.228268
short of 1.716976. All eight masks share one previously inspected
world. The present batch contains no fresh worlds or world349.

## Verification

T1–T3 pass in [the writer](RESULT.json). [T4](VERIFY.json) passes
after one [reader repair](READER_REPAIR.json). 917,504 forecasts,
maximum error 6.977529665164184e-12. The first reader stopped at
t8268 after the mirror reset. At t8266 and t8267 the NEW byte carries
no price difference. Binary64 arithmetic leaves a residual positive
wealth of 5.418842458082551e-16. Exact zero and that value take
different branches in the activity check. The retained debt at t8268
is +0.009288 in C and zero under exact neutrality. At t8274 it clears.
This occurs after the t8259 decision. The C trajectory includes that
residue. The repaired reader independently reproduces the ordering of
neutral arithmetic and checks it against the decimal update. One C
batch. The frozen files, gate, inputs and traces are unchanged.
