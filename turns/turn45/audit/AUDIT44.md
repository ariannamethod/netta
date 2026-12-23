# Incoming audit · Turn44

Milla independently replayed the incoming chain in detached worktree
`netta-turn44-audit-milla-20261223` from merged base
`58c3f6fe5fc2688d03c361be0254df15c0316245`.

`turns/turn44/audit/reproduce.py` rebuilt Turns 41–43 from their retained source
trees. Its `REPLAY.json` matched the committed file byte for byte. The repair
checker repriced Don's retained Turn43 trace and recovered 19.643188182109068
learned bits and 3.433952774853392 mirror bits, within the frozen tolerance of
the recorded values.

Turn44 was then rebuilt and run from scratch over all 32 lives. The independent
reader checked 3,670,016 forecasts and reproduced the committed verdict:
learned T1/T3 FAIL, mirror T2 FAIL, T4 reader PASS, material FAIL. All five
regenerated artifacts matched the merged files byte for byte:

- FREEZE.json: `35653cc24d2dccba896832bba5a4a0ecf34f184f1555f3199b3f4578c67577bf`
- RESULT.json: `a974b1a4648686312148f3a920b6362ba3a2af1da7dede5b9260f0e532b26570`
- VERIFY.json: `ad9acba994c4863f3a2f4ad06e9a6f49657df4f7a0aea4da83ded125272c5986`
- RAW.json: `1bcd638d406d28bfab333b2f1e7fb24beae33a9b975b923b7b7dda39f056f754`
- INTERVALS.json: `6e734852528c6155ca310f5a1a64df63d4a5848e940e09468e9517bb21090da3`

No production repair was required. Turn45 starts from the recorded Turn44 FAIL.
