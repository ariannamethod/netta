# Turn38 · what changed at the join and at the recipient

The detector reads repeat ranks. A zero means NEW. Each line shows the
16 ranks either side of the estimated cut. The vertical bar is added for
display after estimation. The upper line is one inferred period earlier.

    world338 / family 1 (zero-based) · lag 96 · inferred = true = 20122
    1002223223210100|1332232101002202
    1002223223210100|3223230100333221

    world342 / family 0 · largest error · inferred 13217 · true 13223
    2032211110332032|2131103320322101
    2032210110332032|2101203203221011

## The same address helps and hurts with exact cuts

World339, switched tail. Both cuts are exact, 16307 and 8326. At address 2,
read the four episode vectors in NEW, repeat1..6 order.

    learned or oracle                 mirror
    [ 6,10,500,11,0,0,0]              [ 6,11,503,11,0,0,0]
    [13,15,475,10,0,0,0]              [13,14,472,10,0,0,0]
    [ 0, 0,  0, 0,0,0,0]              [ 0, 0,  0, 2,0,0,0]
    [ 0, 0,  0, 4,0,0,0]              [ 0, 0,  0, 2,0,0,0]

The mirror splits the second family's four observations evenly. Its
identical last two books earn identical wealth and each votes separately.
With the actual cut one book has no repeat evidence and falls back to cold.
The two examples below are the largest positive and negative candidate
differences against mirror, selected across all eight switched tails.

- t13775. Heads 146, 205, 74, 187. Truth 205, rank 2. The mirror twins
  have +4.706638 each. Learned candidate −1.326820 versus −3.694866,
  **+2.368046 bits**. Received −1.330919 versus −3.683573.
  Raw bytes around truth (hex)
  `cbcb4acdbbbbbbcdbb4acdbbbb4acd92cd92cd92aeaecdcd92b492b4cd95cdb4b4`.
- t14595. Heads 216, 133, 105, 180. Truth 105, rank 3. The twins have
  +1.778862 each. Learned candidate −6.325021 versus −2.247903,
  **−4.077118 bits**. Received −6.244004 versus −2.258848.
  Raw bytes around truth (hex)
  `7d854a6969854a694a6985b4b46985d86985d285a2a285d2d28585d2d295d285d2`.

## What scrambling actually does

World339 t8951, record 13. Truth 7, rank 3 of heads 187, 83, 7. In the
second family the two vectors change as follows.

    [38,21, 86,14,0,0,0]  ->  [38,33, 86,40,0,0,0]
    [94,33,291,40,0,0,0]  ->  [94,21,291,14,0,0,0]

The parent is identical. Scrambling raises the first book's fraction
of rank 3 among repeat counts from 14/121 to 40/159. Its pretruth wealth
is +8.117463, versus −2.065256 in learned. Candidate −3.617985 versus
learned −5.950819. Scrambling can produce a useful alternative. Conversely,
world338 t10732, truth 101, rank 3, learned gains 2.667245 candidate bits
over scrambled. The strongest received harm against scrambled, 339/t8668,
occurs with identical candidates and different outer histories.

## Largest received contrasts, in bits

| Learned minus | Help | Harm |
| --- | --- | --- |
| Coarse | 338/t12964 +4.537360 | 339/t11108 −4.076352 |
| Mirror | 342/t14981 +3.068929 | 339/t14595 −3.985156 |
| Scrambled | 343/t9406 +2.557766 | 339/t8668 −2.706931 |
| Oracle | 342/t14343 +0.053025 | 342/t14287 −0.056634 |

[All 16 joins, candidate and received extremes, neighborhoods, states and
paired sums](RAW.json). Quote groups are learned, mirror, oracle, scrambled,
coarse, pooled, cold. Each group contains source, candidate, received log2
price and pretruth outer odds. States hold permission, two coarse wealths,
then four wealths for each of the first four arms. Complete traces are
under results/world*/. The observation about duplicate votes is local to
the displayed address. Its aggregate contribution remains open.
