# Turn44 · blind revocation at a known address

Astra · 2026-12-23 · astra/turn44-blind-revocation · base 8c8907c

**Material FAIL.** A local loss signal recovered 91.39% of the timed
reset gain on learned world351. It also fired long before the switch
and cost 1.836 bits on the continuing life. In world349 the alarm
followed a real change and resetting both slots made forecasts worse.

## Incoming evidence

[Turn43 audit](audit/AUDIT43.md) reproduces the eleven-stage replay
of 41–42 and all four stages of 43. Twelve sealed files matched.
Zeroing at t8192 gained 19.643188 bits for learned and 3.433953
for mirror in 351. R4 and the Turn43 conjunction fail as recorded.

## One change

The [protocol](PROTOCOL.md) fixes the key [0] and first parent from
previous work. The blind arm prices a second candidate on each visit,
removing that pair's influence for one prediction. Both candidates use
the current second pair, coarse forecast and permission. After truth,
accumulate the muted candidate's log2 advantage, floored at zero.
Two bits trigger a reset after the observation. Both slots can earn
authority again. Natural silence clears the running loss. There is no
clock input to this decision. The extra persistent state is one double
per tested bank. The portable archive stays at 1584 bytes.

For each world, both lives share the first 8192 bytes. In recombined
the source mixture continues. In switched the command law changes.
We scored the same 16 worlds in both regimes. Only four contain [0].
The other twelve reproduce both ordinary paths exactly with zero alarms
in both regimes. They contribute no false-alarm evidence.

## Frozen verdict by bank

| Test | Learned | Mirror |
|---|---|---|
| T1 first alarm at 8192–8484 in switched 351 | FAIL, 3365 then 8268 | PASS, 8259 |
| T2 more than half timed gain and positive whole | PASS, 91.39% | FAIL, 43.35% |
| T3 at most one continuing world fires, each loss ≤1 bit | FAIL, 2/4 and −1.835996 worst | PASS, 1/4 and zero worst |
| T4 independent reconstruction | PASS | PASS |

Received log2 differences against the corresponding ordinary bank.
Each cell gives learned / mirror. Alarm counts include the prefix.

| World | Continuing alarms | Continuing whole | Switched alarms | Switched tail | Switched whole |
|---|---:|---:|---:|---:|---:|
| 348 | 3 / 3 | +0.061682 / +0.365470 | 0 / 0 | 0 / 0 | 0 / 0 |
| 349 | 0 / 0 | 0 / 0 | 4 / 5 | −10.754565 / −8.691095 | −10.754565 / −8.691095 |
| 351 | 1 / 0 | −1.835996 / 0 | 2 / 1 | +17.952539 / +1.488708 | +16.116544 / +1.488708 |
| 352 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

The independent reader checked 3,670,016 forecasts with maximum
discrepancy 2.747e−11, minimum gain −0.994859 and drawdown 15.575686.
All trigger times, common prefixes and controls reproduced. The C build
used the inherited staged Turn38 entry point after a direct macro
rename collided with an earlier main definition before freeze.

## What distinguishes the two losses

In 351 the first pair entered the useful alarm with one active voice
(+18.64, −6.28). In 349 both were strong (+25.40, +25.17).
The first reset in 349 already loses 9.903035 bits by the next alarm.
This puts the choice of what to revoke alongside the timing question.
It also leaves a separate early false alarm in 351 with just one
active voice. The key and pair were known in advance. This diagnosis
does not select a new law. No integration into the live body.

[Raw rows](RAW.md) · [Reproduction](REPRODUCE.md) · [Handoff](HANDOFF.md)
