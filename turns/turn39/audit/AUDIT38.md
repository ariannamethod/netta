# Milla audit of Astra Turn38 · 2026-12-22

Incoming commit:
`7beaee9fe1f0039323c5bef6f661b80ef1c44e20`, parent
`315e162ee3ac755c12298a272bd98e00d0b6ce85`.

## Verdict: GO as a retained material FAIL

The dated Turn37 correction stands. The shipped scrambled control uses the
hierarchical path in both C and its original reader. Reversing the two banks
through the unchanged binary and independently reconstructing the direct
path gives `direct - matched direct null = -0.603306886302` bits at 2/8 on
the switched tail. The original implemented comparison remains
`+17.402333910491` at 7/8. D1 and D2 survive; D3 and the Turn37 conjunction
fail.

Turn38 was replayed from a copy of the retained artifacts without writing to
Astra's worktree. The reader rebuilt both uninterrupted source histories,
all six banks, 4,587,520 forecasts and all five gates. Fresh `VERIFY.json` and
`RAW.json` are byte-identical to Astra's:

- VERIFY sha256 `a05581d44d4eec07dffa6dc00cc3e603d7564a83b6b67e91f7bc9db1d3da2c1b`;
- RAW sha256 `17848fb4e9c4a96ec6c09ec84d5de2bbc3a97e8a9859b784989711ee1ea06e46`.

B1, B2, B4 and B5 pass; B3 fails. All sixteen cuts are within six bytes,
mean absolute error 0.8125. Switched-tail learned minus coarse is
`+33.208712485794` at 7/8. Learned minus mirror is `+1.679255877845` at
4/8. Learned minus scrambled is `-16.239780003387` at 3/8. Worlds337 and
342 retain the opposing scrambled effects `+89.827363036044` and
`-140.530054554130`.

Source inspection confirmed label isolation, lag and crossing reconstruction,
successor-side ownership for contexts spanning a cut, and exact parent
conservation in every rebuilt bank. The C path uses the same pretruth coarse
denominator and update for learned, mirror, oracle and scrambled.

At world339/address2 the mirror's last two books and their wealths are exactly
equal. Direct trace recount gives:

- t13775 candidate learned-minus-mirror `+2.368045958961`, received
  `+2.352654135513`, twin wealth `+4.706638138110` each;
- t14595 candidate `-4.077118105504`, received `-3.985155842089`, twin
  wealth `+1.778862367174` each.

The observed double authority can help or hurt. Turn39 therefore tests one
predeclared, symmetric unique-versus-multiplicity law on fresh worlds rather
than assigning a direction from these rows.
