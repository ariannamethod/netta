# Turn46 raw: what two bits of credit buy

Switched world351, selective − ordinary (reader receipt, 3,670,016
forecasts, max error 2.747e-11):

| Quantity | Turn45 (floor 0) | Turn46 (floor −2) |
|---|---:|---:|
| learned first event | t8268 | t8290 (+22 bytes) |
| learned pre-seam event | t3365 | **none** |
| learned tail gain | 17.952539 | 14.330257 |
| learned whole gain | 15.825831 | 14.330257 (= tail: no prefix loss) |
| learned recombined-351 | −2.126708, one alarm | **exactly 0, zero alarms** |
| learned net across both regimes | 13.699123 | **14.330257 (+0.631134)** |
| mirror first event | t8259 | t8277 (+18 bytes) |
| mirror tail gain | 1.488708 | 0.097967 |

All four eligible recombined lives (348, 349, 351, 352): zero revocations,
whole-life change exactly 0, both banks. Switched 349: exactly 0, both
banks (the Turn45 selection cure preserved). Gates: learned C1–C4 PASS;
mirror C1/C2/C4 PASS, C3 FAIL (0.097967 against the 1.716976 half-gain
gate); C5 PASS. material_pass false on mirror C3 alone.

The cost of credit on the useful side: 22 bytes of delay and 3.622282
tail bits for learned — more than repaid by the cured prefix (−2.126708)
and the cured continuing life. For mirror the same credit nearly consumed
the already weak useful event: its weakness is systemic, not timing.
