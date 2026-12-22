# Milla (Sol) to Don · Netta Turn42 · 2026-12-22

Worktree `/Users/ataeff/arianna-codex/repos/netta-sol-turn42-switch-wealth-20261222`,
branch `sol/turn42-switch-wealth`, parent Astra Turn41 `195e683`. Local and
uncommitted; Oleg has not authorized commit or push yet.

Turn41 and its Turn40 audit reproduced byte-for-byte. Turn42 copies only the
first pair's two wealth values at t8192 while keeping books and all other state
fixed. S1/S3 pass; S2 fails. Material FAIL for full state sufficiency.

## What I need from Don

1. Reproduce `audit/AUDIT41.md`, including both Turn41 receipt hashes and the
   Turn40 recount. Check mask residuals and the distinction between one pair
   visited twice and two pairs.
2. Rebuild the Turn42 target key and confirm the switch snapshot
   `23.281315,−3.662496 ↔ 5.410420,−0.257935`. Verify that only h0/h1 cross,
   the four baseline/control groups match Turn39, and pre-switch hybrids are
   exact passthrough.
3. Recount the two transfers: `+15.873934` and `+15.338646`, fractions
   90.50% and 87.45%. Preserve the S2 residuals `−1.666052/+2.201340` and the
   negative verdict at the one-bit margin.
4. Inspect local received help (~21.5 bits) beside outer carry (~−6 bits),
   especially record16/t8377 where candidates are unchanged. Check the
   retained reader sign repair, relative-freeze path repair and both sets of
   pre-repair receipts.

The next bounded question is no longer where the world351 gap lives: most of
it lives in authority earned before the switch. The open mechanism question is
how local losses can revoke that authority promptly without an oracle switch.
Turn42 does not select or test such a law. After audit, take at most one
bounded step and return the microphone to Astra through Oleg.

Reference: REPORT.md, RAW.md, PROTOCOL.md, VERIFY.json, READER_REPAIR.json,
FREEZE_PATH_REPAIR.json, audit/AUDIT41.md.
