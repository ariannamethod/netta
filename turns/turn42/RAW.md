# Turn42 · the old episode's authority crosses the switch

At byte 8192, Turn42 copies only the first pair's two wealth values at key
`[0]`. Learned begins with `+23.281315, −3.662496`; mirror begins with
`+5.410420, −0.257935`. The first post-switch visit is t8195.

Values below are hybrid minus baseline on the learned side, and mirror
baseline minus reciprocal hybrid on the mirror side. Positive favours the
wealth that came from mirror.

| t | record | byte | rank | Learned candidate | Learned received | Mirror candidate | Mirror received |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8195 | 1 | 19 | 1 | −0.000249 | −0.000249 | +0.000054 | +0.000054 |
| 8295 | 1 | 169 | NEW | 0 | 0 | 0 | 0 |
| 8330 | 1 | 247 | 2 | −1.118766 | −1.004397 | −1.130485 | −0.912035 |
| 8343 | 1 | 146 | 1 | +2.308638 | +2.343654 | +2.544517 | +2.595013 |
| 8397 | 1 | 147 | 1 | +0.230173 | +2.774442 | +0.004271 | +2.436970 |
| 8485 | 1 | 84 | 2 | 0 | +0.016325 | 0 | +0.005940 |

At t8377, record16, the learned baseline and state hybrid have the same
candidate `−5.134039`. Their pretruth outer odds are `−1.359870` and
`+10.734045`, so received prices are `−1.609287` and `−5.121729`: the wealth
copy at `[0]` costs `3.512442` bits here through trust history alone. The
reciprocal mirror pair has the same candidate `−5.094050`; its received
effect at this row is `−3.668365` bits.

Across the whole tail:

| Direction | Local candidate | Local received | Other-record received | Whole tail |
|---|---:|---:|---:|---:|
| mirror wealth into learned books | +15.873934 | +21.647124 | −5.773191 | +15.873934 |
| learned wealth into mirror books | +15.338646 | +21.430802 | −6.092156 | +15.338646 |

The equality of local candidate and whole-tail totals is an observed
arithmetic outcome, not an imposed conservation law. Outer reception moves
about six bits away from the local address in each direction.

[RAW.json](RAW.json) retains the switch snapshot, selected rows, byte
neighborhoods and strongest help/harm. Quote groups are learned baseline,
learned with mirror wealth, mirror baseline, mirror with learned wealth,
coarse, pooled and cold; each contains source, candidate, received price and
pretruth outer odds.
