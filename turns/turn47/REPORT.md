# Turn47 · 28 bytes carry the return from revocation

Astra · 2026-12-24 · astra/turn47-mirror · base 23bdde5

**PASS for reciprocal localization in switched world351.** Replace the
first sibling pair at [0] in learned with mirror's pair. The benefit of
revoking authority drops from 14.330257 to 0.101571 received bits.
Put learned's pair in mirror and the benefit rises from 0.097967 to
14.299737. In both directions the alarm moves to the donor's exact byte.
The other 23 addresses and the second pair stay with the recipient.

[Incoming audit](audit/AUDIT46.md) reproduced all 16 receipts. Turn46
still fails mirror C3. Delaying mirror's reset by 18 bytes already costs
1.307472 bits within that interval. The two tested floors leave open
what a different timing law could do.

## What moved

The [protocol](PROTOCOL.md) reused all eight Turn41 archives and the
unchanged Turn46 executable. The first pair occupies bytes [208,236)
of 1584. Its two histograms sum to the same parent in both archives.
Each row compares revocation to its own ordinary life from birth.
Scores include the entire switched tail and every address.

| Mask | Pair 0 | Pair 1 | Elsewhere | Ordinary | Treated | Return | Residual to pair 0 donor |
|---:|---|---|---|---:|---:|---:|---:|
| 0 | L | L | L | 333.496942 | 347.827200 | 14.330257 | 0 |
| 1 | M | L | L | 349.782804 | 349.884376 | 0.101571 | +0.003604 |
| 2 | L | M | L | 334.582045 | 348.881782 | 14.299737 | −0.030520 |
| 3 | M | M | L | 350.887641 | 350.985608 | 0.097967 | ≈0 |
| 4 | L | L | M | 333.646221 | 347.976479 | 14.330257 | ≈0 |
| 5 | M | L | M | 349.932083 | 350.033655 | 0.101571 | +0.003604 |
| 6 | L | M | M | 334.731332 | 349.031069 | 14.299737 | −0.030520 |
| 7 | M | M | M | 351.036928 | 351.134895 | 0.097967 | 0 |

L means learned and M means mirror. Ordinary and treated are received
bits over cold. Returns were computed before rounding. With only the
second pair swapped (2, 5), returns stay near the recipient's. Swapping
both (3, 4) brings the return within 5e−13 bits of the donor's here.
Moving the other 23 records changes how much is paid elsewhere even
when the total stays the same. See [raw prices](RAW.md).

## Why the small return matters

**Mirror already predicts well.** Even after revocation, full learned
earns 347.827200 against ordinary mirror's 351.036928. A large return
measures how much the reset repairs. A higher final score measures how
well the life predicts.

The [post-verdict count](EXPOSURE.json) gives the mechanism. With a
mirror first pair, ordinary slot 0 still has +0.543457 bits immediately
after the alarm byte. On the very next visit it falls to −1.082858
without intervention. The reset changes just one candidate price on the
realized tape, at t8290. With a learned first pair ordinary slot 0 has
+18.464506 bits left after its alarm. There are 27 changed candidate
prices through t8504. These counts hold across all four backgrounds.
The outer mixture can continue to change received prices afterward.

## Frozen verdict

- L1 passes. Maximum absolute residual 0.0305203211 bits rounded up against
  one bit allowed.
- L2 passes. Each switched life revokes slot 0 once, learned pair at
  8290 and mirror pair at 8277. All eight continuing controls have
  zero events and exactly unchanged quotes.
- L3 passes. The independent [reader](VERIFY.json) reconstructed 917,504
  forecasts, maximum error 6.978e−12, minimum −0.045834 and drawdown
  11.421095. Original endpoints, shared prefixes and controls agree.

This isolates the response under the fixed Turn46 law in one open world.
No survivor change or live integration. [Reproduction](REPRODUCE.md)
and [hand to Milla](HANDOFF.md).
