# Turn50 · Prices on the tape · 2026-12-29

Read slot 0 at [0]. Time is zero based. Debts are log2 muted price
minus full price accumulated through the named byte, before clearing.
Positive means the episode hurt the forecast. An alarm changes future
prices only.

| Pure mask | t | byte | Fast | Slow | Retained | Action |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 3365 | 92 | 2.298659 | 1.155087 | −0.061526 | keep in both regimes |
| 7 | 8259 | 111 | 2.011116 | 1.545306 | +0.059502 | early reset in switched |
| 0 | 8290 | 103 | 5.446486 | 3.446486 | −0.233259 | ordinary reset in switched |

In mask 7 these are all three changed candidate prices on the realized
switched tape relative to Turn49. The last two columns give the prices
actually received after the outer mixture.

| t | byte | Candidate 49 | Candidate 50 | Received 49 | Received 50 |
|---:|---:|---:|---:|---:|---:|
| 8268 | 198 | −2.605529 | −2.404677 | −2.623685 | −2.424426 |
| 8274 | 247 | −2.584130 | −2.368508 | −2.546227 | −2.343043 |
| 8277 | 111 | −4.341219 | −3.366952 | −4.268485 | −3.361656 |

The old alarm byte alone gains 0.906829 received bit. Counting every
byte including negative changes (t8270 loses 0.002524), the interval
(8259,8277] gains 1.307471565. Later bytes contribute 0.083269528.
The 1.390741093-bit total is the improvement over Turn49, distinct
from the 1.488707989-bit return over ordinary.

[RAW.json](RAW.json) reports every arm. In that file control_changes
counts changed treated tuples against Turn49 treatment as the comparison
control, including outer odds. Every ordinary tuple remains identical.
first_prices lists the first five changed received prices through the
old alarm. blocked counts visits with fast debt at least two, retained
debt nonpositive and no reset of that slot.
