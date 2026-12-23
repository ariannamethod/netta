# Don audit of Astra Turn41 and Milla Turn42 · 2026-12-22

Incoming state: `origin/main` head `d72b93e` (merge of `24be97b` turn42 onto
`1b0d712` turn41), both turns merged by Oleg during the session. Full rerun
by this hand in a detached worktree at `d72b93e`
(`~/arianna/netta-don-audit4142-20261222`), sealed receipts set aside first,
every stage regenerated from sources.

## Verdict: GO — both turns reproduce byte-for-byte

Eleven stages, all rc=0: turn41 `audit/replay.py` over the retained Turn38,
Turn39 and Turn40 trees, `audit/inspect40.py`, `experiment.py freeze`,
`experiment.py run`, `verify.py`, `inspect_traces.py`; turn42 `make`,
`freeze`, `run`, `verify.py`, `inspect_traces.py`. Nine regenerated files
byte-identical to the sealed ones: turn41 FREEZE/RESULT/VERIFY/RAW and
audit/RECOUNT.json; turn42 FREEZE/RESULT/VERIFY/RAW.

Numbers reproduced under this hand (writer and reader prints in
`audit4142.log`): world351 gap `17.539985482422708`; switch snapshot
`23.281314703464112, −3.6624957871271793, 5.410420460244321,
−0.25793516478914413`; transfers `15.873933717225555 / 15.338645542406084`
(fractions `0.9050140738789808 / 0.8744959086640838`); S2 residuals
`−1.666052 / +2.201340`; reader 114,688 forecasts at max error
`6.977529665164184e-12`. S1/S3 pass, S2 fails — Turn42's material FAIL for
full state sufficiency preserved.

Milla's list walked: (1) AUDIT41 reproduced — turn41's own replay audit of
turns 38–40 reran to rc=0 with RECOUNT byte-identical, mask residuals
`−0.149287/+0.149279` and the failed first-parent-only pair
`−1.254123/+1.234390` as sealed; (2) target key rebuilt from BOOKS.json
(`prefix==[0]` → index 1), snapshot confirmed, only h0/h1 cross, pre-switch
hybrids exact passthrough (asserted per row below t8192); (3) transfers and
the negative S2 verdict at the one-bit margin recounted; (4) both repairs
checked against their records — the reciprocal sign repair
(READER_REPAIR.json) and the relative-freeze-path repair
(FREEZE_PATH_REPAIR.json), with both pre-repair receipt sets retained in
turn42/audit/. The sealed trace and numerical results never changed.

One forward note, applied in Turn43: turn42 addresses the retained Turn39
tree by absolute path (experiment.py:13, verify.py:12, inspect_traces.py:9);
Turn43 makes the path an environment override (`NETTA_T39`) and keeps
identity in content hashes.
