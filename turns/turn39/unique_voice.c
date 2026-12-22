/* Turn39: exact duplicate source memories receive one predictive voice. */
#include ".build/turn38_core.c"

enum {
    U_LEARNED, O_LEARNED,
    U_MIRROR, O_MIRROR,
    U_ORACLE, O_ORACLE,
    U_SCRAMBLED, O_SCRAMBLED,
    U_COARSE, U_POOL, U_COLD, U_ARMS
};

static int same_counts(const SLBank *bank, int record, int a, int b) {
    const Branch *x = &bank->book[a].branch[record];
    const Branch *y = &bank->book[b].branch[record];
    return !memcmp(x->counts, y->counts, sizeof(x->counts));
}

static int representatives(const SLBank *bank, int record, int rep[4]) {
    int groups = 0;
    for (int e = 0; e < 4; ++e) {
        rep[e] = e;
        for (int prior = 0; prior < e; ++prior) {
            if (same_counts(bank, record, e, prior)) {
                rep[e] = rep[prior];
                break;
            }
        }
        groups += rep[e] == e;
    }
    return groups;
}

static void unique_source(const SLWealth *state, const double pooled[256],
                          const double *episode[4], const SLBank *bank, int record,
                          double out[256], int *group_count, int *active_duplicate) {
    int rep[4], size[4] = {0};
    *group_count = representatives(bank, record, rep);
    *active_duplicate = 0;
    for (int e = 0; e < 4; ++e) size[rep[e]]++;
    for (int e = 0; e < 4; ++e) {
        if (rep[e] == e) continue;
        if (state->h[e] != state->h[rep[e]]) fail("duplicate wealth diverged");
        if (memcmp(episode[e], episode[rep[e]], 256 * sizeof(double)))
            fail("duplicate prediction diverged");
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
        if (size[e] > 1 && state->h[e] > 0.0) *active_duplicate = 1;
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

static void print_four(const int value[4]) {
    for (int i = 0; i < 4; ++i) printf("%s%d", i ? "," : "", value[i]);
}

static void unique_life(char **paths) {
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
    puts("t\ttruth\tk\theads\tcold_heads\trank\trecord\tnorm\tshadow\tadmitted\tgroups\tduplicate_active\tany_changed\tforecast_changed\tbefore\tafter\tquotes");
    for (;;) {
        Quote q;
        quote_cold(front, &life, &q);
        Match m = branch_match(&pool, &hist);
        int j = m.nmatches ? m.matches[0] : -1;
        Record *s = &state[j+1];
        double base[256], parent[2][256], book[COARSE][4][256];
        double src[U_ARMS][256], cand[U_ARMS][256], live[U_ARMS][256];
        int groups[4] = {4,4,4,4}, duplicate_active[4] = {0}, changed[4] = {0};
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
            if (j < 0) memcpy(src[unique], src[ordinary], sizeof(base));
            else unique_source(&s->detail[a], src[U_COARSE], votes, &banks[a], j,
                               src[unique], &groups[a], &duplicate_active[a]);
            changed[a] = memcmp(src[unique], src[ordinary], sizeof(base)) != 0;
            if (changed[a] && !duplicate_active[a]) fail("unique changed without active duplicate");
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
        int forecast_changed[4];
        for (int a = 0; a < COARSE; ++a)
            forecast_changed[a] = src[2*a][x] != src[2*a+1][x];
        printf("%zu\t%d\t%d\t", q.bf.t, x, q.k);
        print_heads(&q, 0); putchar('\t'); print_heads(&q, 1);
        printf("\t%u\t%d\t%.17g\t%.17g\t%d\t", (unsigned)q.rank[x], j,
               norm, shadow, admitted);
        print_four(groups); putchar('\t');
        print_four(duplicate_active); putchar('\t');
        print_four(changed); putchar('\t');
        print_four(forecast_changed); print_state(s);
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
    if (argc == 2 && !strcmp(argv[1], "locate")) locate();
    else if (argc == 8 && !strcmp(argv[1], "life")) unique_life(argv+2);
    else return turn38_boundary_main(argc, argv);
    return 0;
}
