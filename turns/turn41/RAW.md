# World351 · what happens when the old episode keeps speaking

The two learned cuts are exactly 11767 and 19747. Mirror uses 21001
and 13021 on the same ordered tapes. Record 1 has key [0]. It wins
1,947 suffix matches in the switched tail. The first parent's books there
hold the following counters, ordered NEW then repeat ranks 1 through 6.

| Bank | Left | Right |
|---|---|---|
| Learned | 186 150 1799 929 0 0 0 | 255 191 3182 1681 0 0 0 |
| Mirror | 291 223 3217 1665 0 0 0 | 150 118 1764 945 0 0 0 |

Each pair sums to the same parent. Compare mask 1 (swap only these
two histograms from birth) with mask 0 (learned throughout). Values
below are log2 prices on the observed byte, higher is better.

At t=8195, the first visit after the switch, the old left episode has
+23.281315 bits of wealth in mask 0 and +5.410420 in mask 1. At t=8295
both first-parent wealths in mask 1 are already negative. In mask 0
the left still has +18.464506. This byte is NEW and both arms give
−9.651117. The first visit with both nonpositive in mask 0 is t=8485.
The second parent can speak throughout either pair's silence.

| t | byte | rank | candidate 0 | candidate 1 | received 0 | received 1 | received change |
|---|---|---|---|---|---|---|---|
| 8330 | 247 | 2 | −1.785382 | −2.904148 | −1.925203 | −2.922289 | −0.997086 |
| 8343 | 146 | 1 | −5.484707 | −3.176070 | −5.522072 | −3.177808 | +2.344264 |
| 8397 | 147 | 1 | −2.261123 | −2.030951 | −4.807566 | −2.032921 | +2.774646 |
| 8485 | 84 | 2 | −3.368536 | −3.368536 | −3.385011 | −3.368686 | +0.016325 |

At 8343 the byte neighborhood is
`59f7aef744676464676430303f90a49292909090a4e27793e277939377930d0d0d`.
The learned left still has +14.701571. Its rank-2 preference paid at 8330
and costs it here. At 8397 the pretruth outer log odds are −4.715914
versus +9.332306. Different trust persists even when the next candidate
prices coincide, as at 8485.

Between the two first silent visits [8295,8485), mask 1 gains 14.498468
candidate bits at [0]. Across all tail visits to [0] it gains 16.285860
candidate bits and 22.044072 received bits. Other addresses carry the
outer history, bringing the whole tail change to +16.285862 received.
The interval is descriptive. Both the histograms and their accumulated
wealth change in this transplant.

[RAW.json](RAW.json) preserves the four local variants' counters and
the selected rows. Quotes are grouped by mask 0–3 then coarse, pooled,
cold. Each group contains source, candidate, received, pretruth odds.
Wealth is grouped by mask with four episode values in source order.
