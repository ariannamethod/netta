/* Turn40: functionally equivalent source memories receive one predictive voice.
 * The single change against Turn39: the unique law's equivalence relation is
 * functional (cross-multiplication equality of normalized predictions per
 * context row) instead of exact counter equality. Everything else inherited. */
#include ".build/turn39_core.c"

/* Two zero-total rows are equivalent; a zero-total row matches no positive
 * row; otherwise integer-exact proportionality over the seven count slots. */
static int functional_rows_equal(const Branch *x, const Branch *y) {
    unsigned long long tx = 0, ty = 0;
    for (int j = 0; j < 7; ++j) { tx += x->counts[j]; ty += y->counts[j]; }
    if (tx == 0 || ty == 0) return tx == ty;
    for (int j = 0; j < 7; ++j)
        if ((unsigned long long)x->counts[j] * ty !=
            (unsigned long long)y->counts[j] * tx) return 0;
    return 1;
}

static int functional_equal(const SLBank *bank, int record, int a, int b) {
    return functional_rows_equal(&bank->book[a].branch[record],
                                 &bank->book[b].branch[record]);
}

static int functional_representatives(const SLBank *bank, int record, int rep[4]) {
    int groups = 0;
    for (int e = 0; e < 4; ++e) {
        rep[e] = e;
        for (int prior = 0; prior < e; ++prior) {
            if (functional_equal(bank, record, e, prior)) {
                rep[e] = rep[prior];
                break;
            }
        }
        groups += rep[e] == e;
    }
    return groups;
}

/* The class speaks with one voice (PROTOCOL): representative = lowest index;
 * the class contributes the representative's episode with the representative's
 * wealth. Member wealths may diverge — no wealth assertion inside a class.
 * The definition itself is asserted; float episode bit-equality is recorded
 * per bank as a descriptive flag, not a gate. */
static void functional_source(const SLWealth *state, const double pooled[256],
                              const double *episode[4], const SLBank *bank, int record,
                              double out[256], int *exact_groups, int *func_groups,
                              int *cdistinct_active, int *episodes_bitequal) {
    int rep[4], xrep[4], size[4] = {0};
    *func_groups = functional_representatives(bank, record, rep);
    *exact_groups = representatives(bank, record, xrep);
    *cdistinct_active = 0;
    *episodes_bitequal = 1;
    for (int e = 0; e < 4; ++e) size[rep[e]]++;
    for (int e = 0; e < 4; ++e) {
        if (rep[e] == e) continue;
        if (!functional_equal(bank, record, e, rep[e]))
            fail("functional member diverged from the definition");
        if (memcmp(episode[e], episode[rep[e]], 256 * sizeof(double)))
            *episodes_bitequal = 0;
    }
    sl_check(state);
    if (sl_silent(state)) {
        memcpy(out, pooled, 256 * sizeof(double));
        return;
    }
    double excess[4], mix = -INFINITY;
    for (int e = 0; e < 4; ++e) {
        excess[e] = -INFINITY;
        if (rep[e] != e) continue;
        excess[e] = er_log_excess(state->h[e]);
        mix = la(mix, excess[e]);
        if (size[e] > 1 && state->h[e] > 0.0)
            for (int m = e + 1; m < 4; ++m)
                if (rep[m] == e && !same_counts(bank, record, m, e))
                    *cdistinct_active = 1;       /* F1: counter-distinct, functionally equal, positively weighted */
    }
    double normalizer = la(0.0, mix);
    for (int byte = 0; byte < 256; ++byte) {
        int all_cold = 1;
        for (int e = 0; e < 4; ++e)
            if (rep[e] == e) all_cold &= episode[e][byte] == pooled[byte];
        if (all_cold) {
            out[byte] = pooled[byte];
            continue;
        }
        double residual = -INFINITY;
        for (int e = 0; e < 4; ++e)
            if (rep[e] == e) residual = la(residual, excess[e] + episode[e][byte]);
        out[byte] = la(pooled[byte], residual) - normalizer;
    }
}

static void functional_life(char **paths) {
    Grammar pool = load_grammar(paths[0]);
    R3Bank two = r3_load_bank(paths[1]);
    SLBank banks[COARSE];
    for (int a = 0; a < COARSE; ++a) banks[a] = sl_load_bank(paths[2+a]);
    check_projection(&pool, &two, banks);
    BFState *front = bf_create();
    if (!front) fail("frontend");
    PRLife life;
    pr_life_init(&life);
    Record state[MAX_RECORDS+1] = {0};
    for (int i = 0; i <= MAX_RECORDS; ++i) r3_init2(&state[i].permission);
    History hist = {{0}, 0};
    Outer outer[U_ARMS] = {{0}};
    double shadow = 0.0;
    int admitted = 0;
    puts("t\ttruth\tk\theads\tcold_heads\trank\trecord\tnorm\tshadow\tadmitted\t"
         "exact_groups\tfunc_groups\tcdistinct_active\tbitequal\tchanged\t"
         "beyond_exact\tforecast_changed\tforecast_beyond\tbefore\tafter\tquotes");
    for (;;) {
        Quote q;
        quote_cold(front, &life, &q);
        Match m = branch_match(&pool, &hist);
        int j = m.nmatches ? m.matches[0] : -1;
        Record *s = &state[j+1];
        double base[256], parent[2][256], book[COARSE][4][256];
        double src[U_ARMS][256], cand[U_ARMS][256], live[U_ARMS][256];
        double exact_src[256];
        int exact_groups[4] = {4,4,4,4}, func_groups[4] = {4,4,4,4};
        int cdistinct[4] = {0}, bitequal[4] = {1,1,1,1};
        int changed[4] = {0}, beyond_exact[4] = {0};
        candidate(&q, &m, base);
        memcpy(src[U_POOL], base, sizeof(base));
        memcpy(src[U_COLD], q.cold, sizeof(q.cold));
        for (int p = 0; p < 2; ++p) {
            Match b = r3_record_match(&two.book[p], j);
            candidate(&q, &b, parent[p]);
        }
        er_source(&s->coarse, base, parent[0], parent[1], src[U_COARSE]);
        double norm = validate(q.cold);
        for (int a = 0; a < COARSE; ++a) {
            const double *votes[4];
            for (int e = 0; e < 4; ++e) {
                Match b = r3_record_match(&banks[a].book[e], j);
                candidate(&q, &b, book[a][e]);
                votes[e] = book[a][e];
                norm = fmax(norm, validate(votes[e]));
            }
            int ordinary = 2*a+1, unique = 2*a;
            sl_source(&s->detail[a], src[U_COARSE], votes, src[ordinary]);
            if (j < 0) {
                memcpy(src[unique], src[ordinary], sizeof(base));
                memcpy(exact_src, src[ordinary], sizeof(base));
            } else {
                int xg, xa;
                functional_source(&s->detail[a], src[U_COARSE], votes, &banks[a], j,
                                  src[unique], &exact_groups[a], &func_groups[a],
                                  &cdistinct[a], &bitequal[a]);
                unique_source(&s->detail[a], src[U_COARSE], votes, &banks[a], j,
                              exact_src, &xg, &xa);   /* Turn39's law, transient: attribution only */
                if (xg != exact_groups[a]) fail("exact partitions disagree");
            }
            changed[a] = memcmp(src[unique], src[ordinary], sizeof(base)) != 0;
            beyond_exact[a] = memcmp(src[unique], exact_src, sizeof(base)) != 0;
            if (beyond_exact[a] && !cdistinct[a])
                fail("functional changed beyond exact without an active counter-distinct pair");
            if (sl_silent(&s->detail[a]) &&
                (memcmp(src[unique], src[U_COARSE], sizeof(base)) ||
                 memcmp(src[ordinary], src[U_COARSE], sizeof(base))))
                fail("silent detail");
        }
        for (int a = 0; a < U_ARMS; ++a) {
            if (outer[a].active != admitted) fail("shared admission");
            r3_quote2(&s->permission, q.cold, src[a], cand[a]);
            for (int byte = 0; byte < 256; ++byte) {
                live[a][byte] = !admitted || cand[a][byte] == q.cold[byte] ? q.cold[byte] :
                    la(q.cold[byte], outer[a].odds+cand[a][byte])-la(0, outer[a].odds);
                if (!q.rank[byte] &&
                    (cand[a][byte] != q.cold[byte] || live[a][byte] != q.cold[byte]))
                    fail("NEW changed");
            }
            norm = fmax(norm, validate(src[a]));
            norm = fmax(norm, validate(cand[a]));
            norm = fmax(norm, validate(live[a]));
        }
        int x = fgetc(stdin);
        if (x == EOF) break;
        int forecast_changed[4], forecast_beyond[4];
        for (int a = 0; a < COARSE; ++a) {
            forecast_changed[a] = src[2*a][x] != src[2*a+1][x];
            forecast_beyond[a] = 0;
        }
        if (j >= 0) {
            for (int a = 0; a < COARSE; ++a) {
                const double *votes[4];
                for (int e = 0; e < 4; ++e) votes[e] = book[a][e];
                double tmp[256]; int xg, xa;
                unique_source(&s->detail[a], src[U_COARSE], votes, &banks[a], j, tmp, &xg, &xa);
                forecast_beyond[a] = src[2*a][x] != tmp[x];
            }
        }
        printf("%zu\t%d\t%d\t", q.bf.t, x, q.k);
        print_heads(&q, 0); putchar('\t'); print_heads(&q, 1);
        printf("\t%u\t%d\t%.17g\t%.17g\t%d\t", (unsigned)q.rank[x], j,
               norm, shadow, admitted);
        print_four(exact_groups); putchar('\t');
        print_four(func_groups); putchar('\t');
        print_four(cdistinct); putchar('\t');
        print_four(bitequal); putchar('\t');
        print_four(changed); putchar('\t');
        print_four(beyond_exact); putchar('\t');
        print_four(forecast_changed); putchar('\t');
        print_four(forecast_beyond); print_state(s);
        shadow += cand[U_POOL][x]-q.cold[x];
        int admit = !admitted && shadow >= 32;
        if (admit) admitted = 1;
        if (j >= 0) {
            for (int a = 0; a < COARSE; ++a) {
                double truth[4];
                for (int e = 0; e < 4; ++e) truth[e] = book[a][e][x];
                sl_observe(&s->detail[a], src[U_COARSE][x], truth);
            }
            er_observe(&s->coarse, base[x], parent[0][x], parent[1][x]);
            r3_observe2(&s->permission, base[x], cand[U_POOL][x]);
        }
        print_state(s);
        for (int a = 0; a < U_ARMS; ++a) {
            printf("%c%.17g,%.17g,%.17g,%.17g", a ? ',' : '\t',
                   src[a][x], cand[a][x], live[a][x], outer[a].odds);
            r3_observe_outer(&outer[a], q.bf.t, q.cold[x], cand[a][x], live[a][x], admit);
        }
        putchar('\n');
        observe_cold(front, &life, &q, (uint8_t)x);
        if (hist.length == HORIZON) {
            memmove(hist.event, hist.event+1, HORIZON-1);
            hist.length--;
        }
        hist.event[hist.length++] = q.rank[x];
    }
    stream_end();
    bf_destroy(front);
    for (int a = 0; a < COARSE; ++a) sl_free_bank(&banks[a]);
    r3_free_bank(&two);
    r3_free_grammar(&pool);
}

int main(int argc, char **argv) {
    if (argc == 8 && !strcmp(argv[1], "life")) functional_life(argv+2);
    else return turn39_unique_main(argc, argv);
    return 0;
}
