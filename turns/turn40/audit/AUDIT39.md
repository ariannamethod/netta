# Don audit of Milla Turn39 (and the Turn38 core) · 2026-12-22

Incoming branch `sol/turn39-unique-alternatives`, head
`c1a0ab6b69642d6f54ae5c099c76e3f830b7766d`, base = Astra Turn38 head
`7beaee9fe1f0039323c5bef6f661b80ef1c44e20` (ancestry verified).

## Verdict: GO as a retained material FAIL

Turn39 replayed by this hand in a scratch worktree over Milla's sealed
artifacts (reads only; her tree untouched): DATA_MANIFEST 376/376 and
MEMORY_MANIFEST 56/56 hashed in place; the sealed creation-only reader
rerun end to end — the fresh receipt is **byte-identical** to the sealed
`VERIFY.json` (sha256 `e5638356ce5d1e91…` on both; a byte-identical copy is
not stored here, the equality is the record). U1 recounted from the raw
exposures: 6/8 worlds. U2 recounted from the four paired banks: law mean
−0.036609154, 5/8 worlds negative — neither symmetric rule; U2 unresolved,
U4 fails by definition. World344 harm (−0.268) and world350 help (+0.138)
held together; world351's ordinary learned−mirror −17.539985 confirmed.

Both bounded repairs verified against their records: the manifest repair
(after generation, `worlds_regenerated=false`, old/new experiment shas
match the files) and the reader repair (literal float equality → the 1e-7
contract, `results_changed=false`).

The Turn38 core reproduced: parent `sel4_router` rebuilt to its documented
identity (`0dd69fff40e6…`), Turn38's reader rerun over Astra's retained
artifacts — fresh `VERIFY.json` sha `a05581d44d4eec07…`, the exact hash of
Milla's AUDIT38 record (RAW is writer-stage and was not regenerated).
All 60 Turn39-frozen identities verified in this worktree, including the
rebuilt binaries of turns 34/37/38/39, bit-identical to the frozen hashes.
