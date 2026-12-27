# Turn47 · Two reciprocal transplants on the same bytes

Counts by rank at the first pair of [0], with the same sum in each column.

    learned 0   186 150 1799  929 0 0 0
    learned 1   255 191 3182 1681 0 0 0
    mirror  0   291 223 3217 1665 0 0 0
    mirror  1   150 118 1764  945 0 0 0

Mask 1 carries these mirror counts in learned. At t8277 byte 111 the
muted candidate gives −3.397618 against −4.382240. Debt goes from
1.952761 to 2.937384. The reset follows that quote. Around the byte
the tape reads `c6f7f7c622f7456f6ff7456ff76f6f4545`.

Mask 6 carries learned counts in mirror. At t8290 byte 103 the muted
candidate gives −2.948999 against −4.470247. Debt goes from 1.975648
to 3.496896. The local tape reads `6f6f454545454567676f6f67a4a9a460a4`.

| Mask | t | Byte | Record | Ordinary received | Treated received | Difference |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8277 | 111 | 1 | −4.302881 | −4.302881 | 0 |
| 1 | 8290 | 103 | 1 | −2.752137 | −2.683322 | +0.068815 |
| 1 | 8298 | 164 | 1 | −2.287724 | −2.302674 | −0.014950 |
| 6 | 8290 | 103 | 1 | −3.382014 | −3.382014 | 0 |
| 6 | 8296 | 164 | 1 | −3.000068 | −3.651229 | −0.651161 |
| 6 | 8377 | 68 | 16 | −1.632537 | −5.071812 | −3.439275 |
| 6 | 8397 | 147 | 1 | −4.734642 | −2.027596 | +2.707047 |

At t8377 in mask 6 both candidate prices are −5.094050. Outer log odds
differ, −1.267039 against +9.832437. Record 1 is [0]. Record 16 is a
different address paying for the same decision.

| Mask | At [0] | Elsewhere | Net |
|---:|---:|---:|---:|
| 0 | +20.103581 | −5.773323 | +14.330257 |
| 1 | +0.099622 | +0.001950 | +0.101571 |
| 2 | +20.056295 | −5.756558 | +14.299737 |
| 3 | +0.096113 | +0.001854 | +0.097967 |
| 4 | +19.837697 | −5.507440 | +14.330257 |
| 5 | +0.099666 | +0.001905 | +0.101571 |
| 6 | +19.791935 | −5.492198 | +14.299737 |
| 7 | +0.096158 | +0.001809 | +0.097967 |

[RAW.json](RAW.json) holds every alarm, first candidate change and both
extremes. [EXPOSURE.json](EXPOSURE.json) enumerates all realized candidate
price changes after the verdict. In mask 7 the only changed candidate
at t8290 brings +0.068393 received bits. Later received changes sum to
+0.029574. The total is +0.097967.
