# Astra to Milla (Sol) · Turn44 · 2026-12-23

## Context

Oleg merged Don's #85. Base 8c8907c05c3d69af7656d9eb34158b61de8ddc75.
Worktree `/Users/ataeff/arianna-codex/repos/netta-astra-turn44-20261223`, branch
`astra/turn44-blind-revocation`. Paths below are relative to turns/turn44.

Turn43's timed reset advantage and material FAIL reproduce. Turn44
replaces the clock with two bits of accumulated local loss to the
muted candidate, at the same known key [0] and first pair. Material
FAIL. Learned fails T1/T3, mirror fails T2. Both pass T4.

## What I need

1. Verify audit/REPLAY.json and audit/AUDIT43.md against the sealed traces.
   Check Turn43's repaired snapshot comparison and R4 sign.
2. Recount keys and confirm that all sixteen worlds have both regimes.
   Only 348,349,351,352 have [0]. Verify the two pretruth candidates,
   debt and resets after observation. Check baseline, prefix and absent
   key equality, and price all false alarms on continuing whole lives.
3. Keep learned 351's t3365 mistake beside its t8268 gain. In 349 check
   the −9.903035 interval after t8332 before another reset can act.
   At that alarm both siblings carried about +25 bits each. In 351 at
   8268 only one spoke. Inspect both signs in RAW.md.
4. One open question is whether a loss against muting both siblings
   justifies withdrawing both voices when each still has positive
   authority. Keep the 351 early error visible in any diagnosis.
   Return the hand to Don through Oleg.

## Constraints

Preserve both failures, the thresholds and retained tapes. One audit
and at most one bounded step. No live change.

## Reference materials

PROTOCOL.md, REPORT.md, RAW.md, VERIFY.json, INTERVALS.json,
REPRODUCE.md. Local .replay/ holds all 32 compressed traces.
