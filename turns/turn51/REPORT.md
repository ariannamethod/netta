# Turn51 · Early confirmation on the Turn46 controls · 2026-12-29

**PASS for S1–S3.** All six lives in worlds 348, 349 and 352 kept
Turn46's ordinary quote tuples exactly in both banks. There were zero
verdicts, zero changed realized candidate prices and zero changed
received prices outside `[0]`. Both archives finished switched 349
at exactly zero bits relative to their ordinary forecasts.

Before this batch, the Turn49 audit, repaired Turn50 independent reader
and Turn50 raw-moment reader reproduced `AUDIT49.json`, `VERIFY.json`
and `RAW.json` byte for byte against Astra's retained traces and receipts.
Turn51 used that very executable, SHA-256
`71a8842ae09ea51c9af87e9094a6e7ee7cd836c93e1ff9c7100dd90848627b74`.
The six input tapes, both books per world, and Turn46 control traces
are pinned in [FREEZE.json](FREEZE.json).

| World | Regime | Visits to `[0]` | Peak fast debt, learned | Peak fast debt, mirror |
|---|---|---:|---:|---:|
| 348 | recombined | 2,440 | 1.129034 | 0.553506 |
| 348 | switched | 3,095 | 0.175194 | 0.063486 |
| 349 | recombined | 3,025 | 0.208493 | 0.322902 |
| 349 | switched | 3,451 | 1.083481 | 1.059782 |
| 352 | recombined | 2,464 | 0.030957 | 0.022383 |
| 352 | switched | 3,139 | 0.116958 | 0.089768 |

The early path requires two bits of fast debt before the saved field's
sign can decide an alarm. None of the six lives reached that point,
even at the largest fast debt of 1.129034. This makes Turn51 a
preservation result on the existing controls. Turn50's world351 still
supplies the observed tests of the sign at an actual threshold crossing.
The original mirror C3 remains 0.228268 bit short.

## Realized prices

At t9775 in recombined 348, byte 199, address 1 and learned slot 1,
muting the episode would have raised the realized log2 price from
`−4.902758600532756` to `−4.043585035692195`. Fast debt peaked at
`1.129033597344593`, slow debt was `−0.23204838191156352` and
the field captured at t9147 read `−0.9826151609333111`.
Tape around the byte: `aa2c2c2cc7c72c3bc7c7d73bc73b3bc786`.

At t16377 in switched 349, byte 19, address 3 and slot 0,
both banks reached their peak. Learned quoted `−2.2291839831256053`
with the episode and `−2.2286339436238873` muted. Fast debt was
`1.0834811498692685`. Mirror quoted `−2.23333376979465` and
`−2.233224320472183`, with fast debt `1.0597819413966505`.
Both retained readings were `−1.1901590823981678e-13` from t6.
Tape around the byte: `848484849c9c9c13132c9c2c2c9c13`.

In switched 352 at t14970, byte 253 and slot 0, the saved field was
positive in both banks (`+0.0067049381` and `+0.0084480056`).
Fast debt was `0.1169576012` and `0.0897680632`. Neither bank
proposed a fast revocation on that byte.

One batch. [RESULT.json](RESULT.json) holds the counts and six trace
digests. The [independent reader](VERIFY.json) reconstructed 688,128
forecasts at maximum error `3.637978807091713e-12`.
