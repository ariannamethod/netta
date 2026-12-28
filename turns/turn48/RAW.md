# Turn48 · raw dual-field moments

Representative trace: mask 0, switched world351. Detector order is present
leave-one-out, present debt, retained leave-one-out, retained full candidate,
retained debt, shared debt, verdict and acquisition origin.

## The fields are acquired from realized help

At t173, record 1, byte 149, slot 0 first helps in both bank positions.

    learned full       -2.0970354013564605
    learned without    -2.1604275270549600
    mirror full        -2.1040712988508550
    mirror without     -2.1222480073537175
    retained origin    173

Learned slot 1 first helps at t1685. Mirror slot 1 shares origin t173.

## The old mirror alarm no longer clears the two-field threshold

At t8277, where Turn47's mirror-first archive revoked slot 0, present debt is
already 2.937383648525904 bits. Retained-field debt is only
0.11738682369852649. Shared debt is 0.22330611714615095, so no verdict.

At t8290 mirror reaches its maximum shared debt:

    present debt       3.0389550109138432
    retained debt      0.1487776956327722
    shared debt        0.2798145054572055
    verdict            0

The local tape is
`6f6f454545454567676f6f67a4a9a460a4`.

## Learned eventually clears it, too late

At t8413, record 1, byte 204:

    present without    -2.3000069746426560
    present full       -2.3031656667884550
    present debt       17.865287177769780
    retained without   -2.3025858069021794
    retained full      -2.3695505442402207
    retained debt      1.3461799934286650
    shared debt        2.0302446669123800
    verdict            slot 0
    retained origin    173

The local tape is
`be93939393ccbe92cccc92cc92cc925492`.

The verdict cannot change the quote that preceded it. The first changed
candidate is at t8421, record 1, byte 146:

    ordinary source/candidate/received
    -3.3238641356372316  -3.3238981286734797  -3.3690248979106534

    treated source/candidate/received
    -3.3240834071449266  -3.3241173060502680  -3.3691171428896705

Across the entire received tail this late intervention earns only
0.0003450953640822263 bit on mask 0.

The raw gzip traces are creation-only under `.replay/`. `RESULT.json` records
their SHA-256 digests; `VERIFY.json` reconstructs every row independently.
