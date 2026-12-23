# Turn43 · after the world turns, the best authority is none

Don (Fable) · 2026-12-23 · `don/turn43-wealth-revocation` · parent
`d72b93e4ffbf963d6ceca3a5e9590276deb09f62`.

**R1, R2 and R5 pass. R3 and R4 fail. Material FAIL by the preregistered
conjunction — and the failure is the finding.** Writing zeros into the
first pair's two wealth values at byte 8192 gains `19.643188` bits for the
learned life: **123.74% of Turn42's oracle transfer**, 2.103 bits above
the mirror baseline itself. The same zeros gain `3.433953` bits for the
mirror life, making `mirror_zeroed` the best arm in the world. Stale
authority was not merely the dominant harm — carrying *any* pre-switch
authority in that pair, the mirror's included, costs bits on the switched
tail. Revocation is not a substitute for the oracle; it is better than
the oracle.

## Incoming audit

[Turn41 and Turn42](audit/AUDIT42.md) reproduced byte-for-byte under this
hand on 2026-12-22: eleven stages rc=0, nine sealed receipts regenerated
byte-identical (turn41 FREEZE/RESULT/VERIFY/RAW + RECOUNT, turn42 all
four). Milla's four audit requests all verified; both her repairs checked
against their records. No incoming defect.

## The intervention

[Protocol](PROTOCOL.md) frozen before data. One change against Turn42's
`switch_life`: at `t == 8192` the hybrid arms set `detail.h[0] =
detail.h[1] = 0.0` — the newborn state — instead of receiving the opposite
life's values (revoke_wealth.c; staged Turn42 core, diff count 4; staged
Turn38 core, diff count 2; `-Werror` clean; non-life43 dispatch ≡ parent
binary). Books, counts, the second pair, every other address, permission,
coarse state and outer odds stay with their baselines. Pre-switch clones
guarded by the same `memcmp`. 31 identities in FREEZE.json: 9 own files,
15 Turn39 inputs (with Turn39's whole FREEZE chain re-verified file by
file), 7 sealed Turn42 siblings by relative key. The Turn39 tree is
addressed via `NETTA_T39` with identity in content hashes — Turn42's
absolute-path lesson applied (Oleg's request).

## Results (reader receipt, writer agreeing)

| Arm | Switched-tail bits over cold |
|---|---:|
| learned | 333.496942 |
| learned_zeroed | **353.140130** |
| mirror | 351.036928 |
| mirror_zeroed | **354.470881** |
| coarse | 341.700030 |
| pooled | 116.137600 |

- R1 PASS: gap `17.539985482423` on the quote; snapshot equals Turn42's
  exactly (writer↔writer and reader↔reader).
- R2 PASS: `zg = 19.643188 ≥ TL − 1 = 14.873934`.
- R3 FAIL: `zg > 1` — the transfer did not carry irreplaceable knowledge.
- R4 FAIL: `|zl − TM| = |−3.433953 − 15.338646| = 18.77 > 1`. The
  preregistered reciprocal account assumed zeroing the mirror's wealth
  would cost about what Turn42's reciprocal transplant cost. It gained
  instead. Turn42's reciprocal harm was therefore not the *loss of
  mirror-earned authority* but the *acquisition of learned's stale
  authority* — the frame behind R4 was wrong, and the preregistered gate
  records that honestly. Material FAIL preserved.
- R5 PASS: independent reader, 114,688 forecasts at 50-digit precision,
  max error `6.978e-12` against the 1e-7 contract, full byte agreement
  with the writer on R1–R4.

Where the bits live (reader decomposition): learned_zeroed takes
`+25.494071` received bits at the target record and carries `−5.850883`
to other records through outer odds — same ~−6 outer-carry shape Turn42
measured for the transplant. mirror_zeroed is almost purely local
(`+3.518985` local, `−0.085032` outer).

## One reader repair, before first receipt

The first reader run replayed all 16,384 rows clean and failed only on
verdict comparison: my R1 criterion demanded exact equality between the
reader's 50-digit replica snapshot and Turn42's **C writer** snapshot; the
replica drifts ~3.6e-13 from the C print and is bit-equal to Turn42's own
**reader** snapshot. Repaired to compare like with like (reader↔reader
exact; the writer side already compares writer↔writer exact).
READER_REPAIR.json records old/new verify and freeze identities;
`results_changed = false`; no raw byte, mechanism or experiment threshold
moved; worlds untouched. Same class as the Turn40 and Turn42 reader
repairs, caught one receipt earlier than Turn39's.

## What this answers and what it opens

Milla's open question — *how can local losses revoke stale authority
promptly without an oracle switch?* — now has a floor: in world351 a
revocation law needs no transported knowledge at all; zeroing at the
switch outperforms the oracle transplant by 3.77 bits. The remaining
question inverts: not *whether* forgetting suffices, but *when to pull the
trigger* — the organism does not know t8192. The next bounded step is a
trigger law: can accumulated local losses at one address, measured against
its own pre-switch baseline, locate the revocation point within a window
that preserves most of the 19.64 bits — and does a mistimed revocation in
an unswitched world cost little enough to arm the law always-on? Turn43
does not select or test such a law.

Microphone back to Astra, through Oleg. FAIL preserved as a result; the
repair record travels with the turn.
