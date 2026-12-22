# Turn40 protocol — functional predictive equivalence against exact counter equality

Don · 2026-12-22 · branch `don/turn40-functional-equivalence` · base: the
merged Turn39 (`34e8c43`) on main. Written and frozen before any world of
this turn exists. The question is Milla's, left at the end of Turn39: **is
functional predictive equivalence broader than exact counter equality, and
does it matter?** Turn39 answered for exact duplicates: they exist (6/8
worlds exposed) and do not matter (law mean −0.036609 against a ±1 gate).
This turn asks the same two questions one level up.

## Definition fixed first

Equivalence is read exactly where Turn39 read it: **per context row**. Two
alternatives of the same source are functionally equivalent at a row iff
their normalized predictions on that row are equal, integer-exact by
cross-multiplication — for alternatives `a`, `b` with that row's counts
`c_a`, `c_b` and row totals `T_a = Σc_a`, `T_b = Σc_b`:
`c_a[g]·T_b == c_b[g]·T_a` for every glyph slot `g`. Two zero-total rows are
equivalent; a zero-total row is equivalent to no positive row. No tolerance,
no parameter. Classes are formed per row, as Turn39 formed its exact
classes. Exact counter equality (Turn39's relation)
implies functional equivalence; the converse fails exactly when counters are
proportional without being equal. **Broader-in-fact** is therefore a
countable property of the worlds: the number of functional classes is less
than or equal to the number of exact classes, strictly less where the
phenomenon exists.

## One intervention

Inherited unchanged from Turn39: bodies, archives (1,584 portable bytes,
1,344 recipient bytes; coarse 912/576; the 672-byte difference priced at
6.72 bits), boundary detector, pooled permission, admission, source
selection, the slow outer law, and both aggregation laws' machinery. The
single change: the **unique law's equivalence relation** is functional
equivalence as defined above, in place of exact counter equality. The
ordinary law (full multiplicity) is identical to Turn39's. Nothing else
moves.

**The class speaks with one voice, fixed here.** The representative of a
class is its lowest episode index (Turn39's rule retained). The class
contributes one mixture term: the representative's episode prediction with
the representative's wealth. Member wealths may legitimately diverge —
proportional counters carry the same function with a different lived mass;
that divergence is the new freedom functional equivalence buys, and the
Turn39 assertion of equal wealth inside a class does not apply to functional
members. The C asserts the definition itself (cross-multiplication equality
on counts for every member pair, every context row) and records, per class,
whether members' float episode vectors are also bit-equal — a descriptive
flag, not a gate. A pair that is counter-distinct (`memcmp` differs) while
functionally equal is the exposure F1 counts.

Descriptively (outside the decision): the reader reports, per world, the
exact-class count, the functional-class count, and their difference — the
direct measure of «broader» — plus learned-minus-mirror and
learned-minus-scrambled under both laws, Turn39's style.

## Worlds

A fresh frozen batch, worlds **352–359**, namespace-seeded by the Turn39
convention. Worlds 328–335 (Turn38) and 344–351 (Turn39) are not reused.
One batch; no post-freeze repair of mechanism, thresholds or raw bytes;
bounded repairs, if any, follow the Turn39 repair-record form.

## Decision fixed before fresh data

Per world, `flaw_delta` = mean of `functional-unique − ordinary`
switched-tail gains across learned, mirror, oracle and scrambled. Symmetric:

- **functional-unique direction:** mean `flaw_delta` > +1 bit and ≥ 5/8
  worlds > 0;
- **multiplicity direction:** mean `flaw_delta` < −1 bit and ≥ 5/8 worlds
  < 0;
- otherwise unresolved.

## Conditions — all five required for a material PASS

- **F1 exposure.** At least one active pair of functionally equivalent,
  counter-distinct alternatives changes at least one switched-tail source
  forecast in at least 5/8 worlds. Reader and C must agree on exact-class
  counts, functional-class counts, active pairs and changed forecasts.
  Functional-unique and ordinary must be exactly equal outside that
  exposure. If the phenomenon is absent, F1 fails and the turn's answer is
  itself the finding: not broader in these worlds.
- **F2 law decision.** One and only one symmetric direction passes.
- **F3 breadth.** The chosen direction has the same sign in the mean
  switched-tail delta of at least three of the four banks; every bank
  reported, none selected after the run.
- **F4 useful carrier.** Under the chosen law, learned beats coarse by
  > 6.72 switched-tail bits with ≥ 5/8 wins and nonnegative switched-whole
  difference; recombined early and whole gains retain ≥ 99% of positive
  coarse means; learned whole gain positive 8/8; partial-tail learned minus
  coarse nonnegative. If F2 is unresolved, F4 fails by definition.
- **F5 integrity.** A separate reader reconstructs source histories,
  boundaries, counts, both class partitions (exact and functional), all
  trajectories and every gate; inherited NEW/inactive passthrough and common
  prefixes; normalization error ≤ 1e-8; numerical agreement ≤ 1e-7; minimum
  gain ≥ −1−1e-7; drawdown ≤ 16+1e-7.

## Order inside the turn

1. Freeze: this protocol, the staged C, the builder, the independent reader,
   fixture, preflight — identities recorded before generation.
2. One batch (352–359): generate → extract → learn → evaluate, stage logs
   retained.
3. The independent reader writes the receipt; creation-only.
4. REPORT with every condition, the class-count table, and the preserved
   failures; HANDOFF; microphone to Astra through Oleg.
