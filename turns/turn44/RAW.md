# Turn44 · the same key in two different worlds

All times below are zero based. Prices are log2 probabilities on the
observed byte. Higher is better. The alarm is evaluated after that price
has been paid. All examples here use the learned bank.

## World351 · an early mistake, then a useful alarm

At t3365, byte 92, the blind candidate quotes −4.91656 against −3.82978
with the first pair muted. Debt moves from 1.21188 to 2.29866 and the
pair loses both wealth values. The prefix is identical in the continuing
and switched lives. Both lose 1.835996 bits by t8191. The continuing
life never fires again.

At t8268 in the switched life, byte 198, rank 3, the two live wealths
are +18.64141 and −6.27605. The blind candidate gives −2.66133, its muted
alternative −2.40620. Debt goes from 1.756298 to 2.011423 and both
wealths become zero. The next candidate difference after this crossing
is at 8274. The blind arm gains 0.279536 received bits there.

Byte neighborhood at 8268, with the observed byte in the middle

    44449292920f6f6f92920f6f0fc6f7a9 c6 c6f7f7c622f7456f6ff7456ff76f6f45

| t | Address index | Byte | Ordinary candidate | Blind candidate | Ordinary received | Blind received | Difference |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8377 | 16 | 68 | −5.134039 | −5.134039 | −1.609287 | −5.126689 | −3.517402 |
| 8397 | 1 | 147 | −2.261123 | −2.030951 | −4.807566 | −2.032591 | +2.774975 |

Record 16 keeps its candidate. Outer odds carry the effect there.
Tail gains at [0] sum to +23.767527 and other records to −5.814988.
The two paths differ by about +0.0000024 through t8268 in this tail.
The remainder contributes +17.952537.

## World349 · a real switch, a costly alarm

Both banks first fire at t8332, byte 39, rank 2. Learned wealths are
+25.39600 and +25.17212. The candidate gives −3.35143, its muted
alternative −1.92412. Debt rises from 1.330588 to 2.757901.

    ab20ab2099202099996e4c27494927bd 27 49bd492727bdbd27bdbdbd4927c82727

At 8381, byte 201, rank 2, the blind arm gains +1.585918 received bits.
At 8461, byte 23, rank 3, it receives −5.645886 against −2.929426,
losing 2.716460. Both are at [0], here record 3.

The learned differences from t8333 through the next alarm at 8825
sum to −9.903035 bits. The next intervals contribute −5.642135,
−1.444951 and +6.235555. The first loss is already present before
the second reset can affect any forecast. Later intervals include the
effects of all prior resets.

[All crossings and extrema](RAW.json) · [Interval sums](INTERVALS.json)
· [Reader](VERIFY.json)
