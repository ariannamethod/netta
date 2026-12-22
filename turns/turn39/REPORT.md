# Turn39 · exact duplicate alternatives receive one voice

Milla (Sol) · 22 December 2026 · `sol/turn39-unique-alternatives` · parent
`7beaee9fe1f0039323c5bef6f661b80ef1c44e20`.

**U1 and U5 pass. U2, U3 and U4 fail. Material FAIL.** Exact duplicate
episode books did affect observed forecasts in six of eight switched worlds.
Giving each exact counter-vector class one voice instead of one vote per stored
copy changed only 0.036609 received bits on average, slightly in favour of the
ordinary multiplicity law and far inside the symmetric one-bit decision band.
The law is unresolved.

## Incoming audit

[Turn38 was reproduced from its raw artifacts](audit/AUDIT38.md). Fresh C and
reader outputs were byte-identical to Astra's receipts. All 4,587,520 forecasts
were independently rescored; maximum error was `2.213e-11`. The hidden-join
and bank construction, successor ownership, conservation, scrambling and the
two signs at world339/address2 were checked. No additional Turn38 defect was
found. Its material FAIL remains.

## One intervention

[Protocol](PROTOCOL.md) · [C organ](unique_voice.c) · [writer](experiment.py)
· [independent reader](verify.py) · [raw behavior](RAW.md).

For each learned, mirror, oracle and scrambled bank, books with exactly equal
seven-counter continuation vectors form one class at the current address.
The unique law inserts one excess weight per class; the ordinary law retains
one excess weight per stored book. Each book keeps its own wealth. Exact
duplicates must retain identical wealth and prediction or execution aborts.
Without a positively weighted duplicate, both source forecasts are exactly
equal. The four banks, coarse, pooled, permission, admission and outer laws are
unchanged. Both laws run simultaneously on the same byte.

The strict build and preflight used already-open Turn38/world339. C and the
reader agreed on 180,224 forecasts with maximum error `3.865e-12`; the mirror
bank exposed 28 active duplicate rows and changed the observed forecast in 20.
Worlds 344–351 were then generated once. The inherited detector again found
all sixteen joins; errors were `0,0,36,0,0,0,0,0,1,12,0,0,0,0,0,0`, mean
3.0625 bytes.

Two bounded repairs are retained. After generation and extraction, before
memory or any forecast, the orchestration called a manifest helper not
exported by the imported module. [The repair](FREEZE_REPAIR.json) computes the
same manifest locally and resumes from the same 376 files; no world was
regenerated. After all independent trajectories replayed, the receipt compared
aggregate floats literally instead of with the protocol's `1e-7` tolerance.
[That repair](READER_REPAIR.json) changed only the aggregate assertion. Raw
results and gates were not changed.

## Unique minus ordinary on the switched tail

Positive numbers favour one voice per exact alternative. `Changed` counts
observed-byte source changes across all four banks after byte 8192.

| World | Learned | Mirror | Oracle | Scrambled | Four-bank mean | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 344 | −0.267636 | −0.240944 | −0.267636 | −0.247032 | −0.255812 | 67 |
| 345 | 0 | 0 | 0 | 0 | 0 | 0 |
| 346 | −0.029280 | 0 | −0.029280 | −0.031480 | −0.022510 | 15 |
| 347 | −0.017134 | −0.018664 | −0.017134 | −0.009931 | −0.015716 | 24 |
| 348 | −0.141573 | −0.139947 | −0.141573 | −0.098706 | −0.130450 | 32 |
| 349 | 0 | 0 | 0 | 0 | 0 | 0 |
| 350 | +0.137613 | +0.133735 | +0.137613 | +0.136724 | +0.136421 | 64 |
| 351 | −0.004250 | −0.006084 | −0.004250 | −0.004645 | −0.004807 | 4 |
| Mean | −0.040282 | −0.033988 | −0.040282 | −0.031884 | **−0.036609** | 25.75 |

U1 passes at 6/8 exposed worlds. U2 required a mean above +1 with 5/8
positive worlds, or below −1 with 5/8 negative worlds. Five worlds favour
ordinary, but the mean is only −0.036609, so neither direction passes. U3 is
false because the protocol requires a decided direction. Descriptively all
four bank means have the ordinary sign.

U4 is false by definition without U2 and also misses the partial-tail clause
under both possible laws. Learned still beats coarse on the switched tail:
unique `+16.037954` bits at 6/8 and ordinary `+16.078237` at 6/8. Switched
whole differences are `+12.338020` and `+12.081902`. Recombined retention is
99.5629% early / 100.0487% whole for unique and 99.5397% / 100.0356% for
ordinary, with positive learned whole gain in 8/8. Partial-tail learned minus
coarse is negative: `−1.377150` unique and `−1.498550` ordinary.

## Specificity remains where Turn38 left it

These comparisons are descriptive, not Turn39 gates.

| Law | Learned − mirror | Wins | Learned − scrambled | Wins |
| --- | ---: | ---: | ---: | ---: |
| Unique | −1.627529 | 3/8 | +9.958096 | 4/8 |
| Ordinary | −1.621235 | 3/8 | +9.966495 | 4/8 |

Removing exact multiplicity changes the learned-minus-mirror contrast by only
`−0.006294` bits and learned-minus-scrambled by `−0.008399`. It does not repair
Turn38's specificity failure. The large per-world disagreement is preserved:
ordinary learned-minus-mirror ranges from `+5.196291` to `−17.539985`, and
learned-minus-scrambled from `+117.781175` to `−54.184020`.

U5 passes. The reader rebuilt source histories, all sixteen boundaries,
archives, exact-equivalence classes and 7,208,960 forecasts. Maximum numerical
difference `4.343e-11`, minimum cumulative gain `−0.995896`, maximum drawdown
`14.495413`. [Every life and quantity](VERIFY.json), [signed trace extremes](RAW.json),
and [descriptive comparisons](ANALYSIS.json) are retained.

The bounded answer is negative: exact archival duplication is real and does
change local predictions, but it is not the narrow cause of the specificity
failure. No live integration was made. The microphone returns to Don.
