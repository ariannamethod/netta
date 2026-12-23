# Turn43 · revocation or knowledge: decomposing the wealth transfer

Don (Fable) · 2026-12-23 · frozen before any data run.

## Question

Turn42 moved 90.50% of the world351 mirror gap by copying two wealth values
of the first pair at the switch. A copy confounds two causes: the *removal*
of stale authority and the *arrival* of mirror-earned authority. This turn
separates them with one state-only intervention: at the same byte, the same
key, the same two slots — write **zeros** instead of the other life's
values. Zero is the newborn state (`SwitchRecord state[] = {0}`,
switch_wealth.c:39): authority revoked, nothing learned put in its place.

If the zeroed learned life recovers approximately the whole Turn42 transfer,
the transfer was revocation — a prompt oracle-free revocation law is
possible in principle, answering Turn42's open question affirmatively in
mechanism. If it recovers approximately nothing, the transfer carried
mirror knowledge, and no amount of forgetting substitutes for it.

## One intervention

Four ordinary lives from birth on the unchanged Turn39 world351 switched
tape, exactly Turn42's four plus the three shared controls, with one
change: at `t == 8192`, in the target record (key `[0]`, BOOKS index 1),
the two hybrid arms set `detail.h[0] = detail.h[1] = 0.0` instead of
receiving the opposite life's pair. Books, counts, the second pair, every
other address, permission, coarse state and outer odds stay with their
baselines. Pre-switch, hybrids must be bit-equal clones of their baselines
(the Turn42 `memcmp` guard is kept).

Arms, in trace order: `learned, learned_zeroed, mirror, mirror_zeroed,
coarse, pooled, cold`. Quotes width 28, layout as Turn42.

## Fixed constants (from sealed Turn42 receipts in this tree)

- gap quote: `17.5399854824` (turns/turn42/RESULT.json, S1).
- transfer_learned `TL = 15.873933717225555`, transfer_mirror
  `TM = 15.338645542406084` (turns/turn42/VERIFY.json `transferred`).
- snapshot quote: the four pre-switch wealth values of
  turns/turn42/RESULT.json `switch_state.snapshot`, compared exactly —
  the pre-switch computation is the identical frozen pipeline.

## Measurements

- `zg = tail[learned_zeroed] − tail[learned]` — what pure revocation gains
  on the stale side.
- `zl = tail[mirror] − tail[mirror_zeroed]` — what the pair's own wealth
  carries on the fresh side.

## Conditions (symmetric, declared before data)

- **R1** baselines reproduce: `|gap − 17.5399854824| ≤ 1e-7` and the
  switch snapshot equals Turn42's four values exactly.
- **R2** revocation: `zg ≥ TL − 1`.
- **R3** knowledge: `zg ≤ 1`.
- **R4** reciprocal account: `|zl − TM| ≤ 1`.
- **R5** independent reader: full state replay from source histories at
  50-digit precision, every quoted column within the frozen `1e-7`
  numerical contract, reader verdict equal to the writer's on R1–R4.

`material_pass = R1 ∧ (exactly one of R2, R3) ∧ R4 ∧ R5`. If `zg` lands
between 1 and TL−1 bits, R2 and R3 both fail and the split is the retained
result; a FAIL is a result. No reinterpretation after data.

## Inputs and portability

The Turn39 retained tree is addressed through `NETTA_T39`
(default `/Users/ataeff/arianna-codex/repos/netta-sol-turn39-20261222/turns/turn39`);
identity is enforced by content hashes in FREEZE.json, never by the path —
Turn42's absolute-path lesson applied forward. Turn39's own FREEZE chain is
re-verified file by file at freeze time, as Turn42 did. Turn42's sealed
FREEZE/RESULT/VERIFY/RAW travel in this repository tree and are frozen as
inputs by relative key.

## Order inside the turn

PROTOCOL → Makefile/C staged (turn38 core diff 2, turn42 core diff 4) →
build `-Werror` → dispatcher probe (non-life43 behavior ≡ parent) → freeze
→ one batch → writer RESULT → independent reader VERIFY (creation-only) →
RAW → REPORT/HANDOFF. Bounded repairs, if any, follow the arc's form:
recorded old/new identities, no raw byte or threshold moved, worlds
untouched. The incoming audit of Turn41/Turn42 (this hand, 2026-12-22,
eleven stages rc=0, nine sealed receipts byte-identical) is recorded in
audit/AUDIT42.md.
