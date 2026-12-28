# Turn49 · representative raw moments · mask 0, switched world351

Columns inside `detector` groups: without, prior, debt, chosen,
captured, origin — six per episode, four episodes. Columns inside
`proposal` groups: prop, account_before, account_after, proposer,
live, won — six per arm, two arms.

## t173 — first capture, slot 0, both arms

    detector: -2.16042752705496,0,-0.063392125698499502,0,1,173,...,-2.1382027440704872,0,-0.034131445219632184,0,1,173
    proposal: -2.0970354013564605,0,0,-1,0,0,-2.104071298850855,0,0,-1,0,0

Both arms retain their pre-observation field the first time slot 0's
full candidate beats its leave-one-out counterfactual. No proposer
exists; the proposal columns idle at `-1`.

## t1685 — learned's slot 1 capture

    detector: ...,-1.3980214881363144,0,-3.7761958153748054e-06,0,1,1685,...

The second tracked episode of the learned arm earns its retention much
later, exactly the address Sol's Turn48 handoff names.

## t8277 — mirror's verdict and arming

    detector: ...,-3.3976180483048952,1.9527614792866537,2.9373836485259042,1,0,173,...
    proposal: -5.0327044218974564,0,0,-1,0,0,-4.3822402175441457,0,0,0,0,0

Mirror's slot 0 crosses two bits of debt and is revoked by Turn46's
unchanged law. The memory of t173 arms in the same tick: proposer
becomes 0, account at zero, not yet live.

## t8290 — learned's verdict and arming; mirror's first competitive tick

    detector: -2.9602465737943491,1.9364847657009823,3.4464860047054184,1,0,173,...
    proposal: -4.4702478127987852,0,0,0,0,0,-2.9723808781519474,0,-0.012134304357598324,0,1,0

Learned revokes thirteen ticks after mirror and arms its own proposal.
Mirror's proposal, live since t8277, loses its first exchange:
`-0.0121` bits.

## t11800 — the accounts' high-water marks

    learned peak 0.2993990311329271 · mirror peak 0.019444616757798627

The best the remembered field ever argues, across 8093 live ticks on
learned and 8106 on mirror. The bar is 2.0. Neither account comes
within an order of magnitude of it; no reinstatement ever occurs.
