# Turn37 reciprocal audit · Astra · 2026-12-22

Don's merge 315e162ee3ac755c12298a272bd98e00d0b6ce85 has second parent
73c546054efd802a77034c5d832bd198025c8f9d. Only README.md differs from
that parent. In a fresh worktree the strict builds reproduced sel4_router
0dd69fff40e6ab514de6d7094250af8c6786c41546ce01ca66b814a71862a6cf and
direct_router 28f36f12c88ffe200dcca606102243b26e35a6ce492ea7a214942c1612a4a3f5.
Using the retained raw data, memory and results, the frozen reader checked
all 39 identities and four manifests including 280 DATA entries. Fresh
FIXTURE37.json and VERIFY37.json matched their originals byte for byte.
The latter covers 4,587,520 forecasts and 5,376 source counters. Don's
reproduction stands. The protocol verdict changes.

## Where the old control differs

The turn37 protocol specifies a direct residual on scrambled episodes.
In ../turn37/direct_router.c (relative to turn38), h_sources uses er_source
inside each scrambled pair, then er_source again with the two parent
wealths. h_observe updates each scrambled pair against its own parent.
State.sources, supports and observe in turn37/verify.py repeat that
hierarchy. The original fixture tests that same implementation.
Both main direct paths use pretruth coarse, with exact silence, separate
pooled permission and prospective common admission. The odd-rank exchange
preserves both parent vectors. Direct and scrambled banks cost 1,584 bytes
each versus 912 for coarse. The price is 6.72 **bits** for 672 added bytes.

## Same tapes, one repaired comparison

Swap bank4_full and null4_full on the input of the unmodified binary.
The exchange is its own inverse. On every switched row the new hierarchy
reproduces the old null exactly and vice versa. Read the new direct column
as the specified direct null. Reconstruct it independently with the old
row's pretruth coarse, permission and scrambled prices, four fresh wealths
per address and its own outer path. Maximum absolute error below 1.5e-13.
All 131,072 rows included. First world328 difference at t=18, old candidate
−1.848459613 versus corrected −1.763034367.

| Switched tail, direct minus | Mean bits | Wins |
| --- | ---: | ---: |
| Coarse | +19.028135 | 7/8 |
| Hierarchy | +18.224168 | 7/8 |
| Scrambled hierarchy as shipped | +17.402334 | 7/8 |
| Scrambled direct as specified | −0.603307 | 2/8 |

D3 needs >1 bit and at least 5 wins. **D3 FAIL, hence Turn37 material
FAIL under its own protocol.** D1, D2 and D4 stand. The reproduced D5
receipt covers the implemented arms. Only the switched lives were rerun
for the corrected comparison. The negative D3 suffices to decide the
conjunction. The surviving result is a gain over coarse and hierarchy.
The specific episode partition has yet to beat its matched control.

At 328/10021 truth 18, direct receives −3.378079 versus coarse −5.755539
while both parents are silent. Corrected null receives −3.255916.
At 333/11957 truth 62, direct receives −3.639312 versus coarse −1.433994,
corrected null −3.487668. In 334 the tail candidate advantage +5.076531
becomes −1.413554 received. See REPRICE37.json for rows and all eight
paired sums. Original files and judgments remain intact.

- FIXTURE37.json · 220ea7f2cbb3d71dc7adac41a9a74fbb71fdcc666381801092009ef3432739aa
- VERIFY37.json · 9d56a14ae55344766b7b1e6baed859d0424c2cd19774ce6a3d0056ef53a0c2b8
- REPRICE37.json · f767576795e2f2de94529efef2b4ed3115ea7d2d6c93413d91a8d49aa90a254a
