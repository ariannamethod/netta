/* Turn38: one hidden join in each completed source family. */
#include "../turn37/.build/turn34_core.c"

static void locate(void) {
    enum { SIZE = 32768 };
    unsigned char x[SIZE];
    if (fread(x, 1, SIZE, stdin) != SIZE || fgetc(stdin) != EOF || ferror(stdin))
        fail("one complete rank history required");
    for (int i = 0; i < SIZE; ++i) if (x[i] > 6) fail("invalid rank");
    int lag = 0, matches = -1;
    for (int d = 1; d <= 512; ++d) {
        int hits = 0;
        for (int i = d; i < SIZE; ++i) hits += x[i] == x[i-d];
        if (hits > matches) { lag = d; matches = hits; }
    }
    int count = 0, best = -1, cut = 0;
    for (int i = lag; i < SIZE; ++i) {
        count += x[i] != x[i-lag];
        if (i >= 2*lag) count -= x[i-lag] != x[i-2*lag];
        if (i >= 2*lag-1 && count > best) {
            best = count;
            cut = i+1-lag;
        }
    }
    printf("%d %d %d %d\n", lag, matches, cut, best);
}

enum { LEARNED, MIRROR, ORACLE, SCRAMBLED, COARSE, POOL, COLD, ARMS };
typedef struct {
    R3Two permission;
    ERWealth coarse;
    SLWealth detail[COARSE];
} Record;

static void print_state(const Record *s) {
    printf("\t%.17g,%.17g,%.17g", s->permission.memory, s->coarse.a, s->coarse.b);
    for (int a = 0; a < COARSE; ++a)
        for (int e = 0; e < 4; ++e) printf(",%.17g", s->detail[a].h[e]);
}

static void check_projection(const Grammar *pool, const R3Bank *two, const SLBank *banks) {
    if (two->bytes != 912 || pool->bytes != 528 || pool->records != 24 ||
        two->book[0].records != pool->records) fail("parent shape");
    r3_same_rules(pool, &two->book[0]);
    for (int a = 0; a < COARSE; ++a) {
        if (banks[a].bytes != 1584 || banks[a].book[0].records != pool->records)
            fail("episode shape");
        r3_same_rules(pool, &banks[a].book[0]);
        for (size_t j = 0; j < pool->records; ++j) {
            const Branch *base = &pool->branch[j];
            for (int p = 0; p < 2; ++p) {
                const Branch *parent = &two->book[p].branch[j];
                const Branch *left = &banks[a].book[2*p].branch[j];
                const Branch *right = &banks[a].book[2*p+1].branch[j];
                if (base->rule_id != left->rule_id || base->prefix_len != left->prefix_len ||
                    base->rule_id != parent->rule_id || base->prefix_len != parent->prefix_len)
                    fail("address");
                for (int r = 0; r < 7; ++r)
                    if (left->counts[r]+right->counts[r] != parent->counts[r] ||
                        parent->counts[r]+two->book[1-p].branch[j].counts[r] != base->counts[r])
                        fail("parent projection");
            }
        }
    }
}

/* All four detail arms use one loop, including the scrambled control. */
static void run_life(char **paths) {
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
    Outer outer[ARMS] = {{0}};
    double shadow = 0;
    int admitted = 0;
    puts("t\ttruth\tk\theads\tcold_heads\trank\trecord\tnorm\tshadow\tadmitted\tbefore\tafter\tquotes");
    for (;;) {
        Quote q;
        quote_cold(front, &life, &q);
        Match m = branch_match(&pool, &hist);
        int j = m.nmatches ? m.matches[0] : -1;
        Record *s = &state[j+1]; /* slot zero is the untouched fallback */
        double base[256], parent[2][256], book[COARSE][4][256];
        double src[ARMS][256], cand[ARMS][256], live[ARMS][256];
        candidate(&q, &m, base);
        memcpy(src[POOL], base, sizeof(base));
        memcpy(src[COLD], q.cold, sizeof(q.cold));
        for (int p = 0; p < 2; ++p) {
            Match b = r3_record_match(&two.book[p], j);
            candidate(&q, &b, parent[p]);
        }
        er_source(&s->coarse, base, parent[0], parent[1], src[COARSE]);
        double norm = validate(q.cold);
        for (int a = 0; a < COARSE; ++a) {
            const double *votes[4];
            for (int e = 0; e < 4; ++e) {
                Match b = r3_record_match(&banks[a].book[e], j);
                candidate(&q, &b, book[a][e]);
                votes[e] = book[a][e];
                norm = fmax(norm, validate(votes[e]));
            }
            sl_source(&s->detail[a], src[COARSE], votes, src[a]);
            if (sl_silent(&s->detail[a]) && memcmp(src[a], src[COARSE], sizeof(base)))
                fail("silent detail");
        }
        for (int a = 0; a < ARMS; ++a) {
            if (outer[a].active != admitted) fail("shared admission");
            r3_quote2(&s->permission, q.cold, src[a], cand[a]);
            for (int b = 0; b < 256; ++b) {
                live[a][b] = !admitted || cand[a][b] == q.cold[b] ? q.cold[b] :
                    la(q.cold[b], outer[a].odds+cand[a][b])-la(0, outer[a].odds);
                if (!q.rank[b] && (cand[a][b] != q.cold[b] || live[a][b] != q.cold[b]))
                    fail("NEW changed");
            }
            norm = fmax(norm, validate(src[a]));
            norm = fmax(norm, validate(cand[a]));
            norm = fmax(norm, validate(live[a]));
        }
        int x = fgetc(stdin);
        if (x == EOF) break;
        printf("%zu\t%d\t%d\t", q.bf.t, x, q.k);
        print_heads(&q, 0); putchar('\t'); print_heads(&q, 1);
        printf("\t%u\t%d\t%.17g\t%.17g\t%d", (unsigned)q.rank[x], j, norm, shadow, admitted);
        print_state(s);
        shadow += cand[POOL][x]-q.cold[x];
        int admit = !admitted && shadow >= 32;
        if (admit) admitted = 1;
        if (j >= 0) {
            for (int a = 0; a < COARSE; ++a) {
                double truth[4];
                for (int e = 0; e < 4; ++e) truth[e] = book[a][e][x];
                sl_observe(&s->detail[a], src[COARSE][x], truth);
            }
            er_observe(&s->coarse, base[x], parent[0][x], parent[1][x]);
            r3_observe2(&s->permission, base[x], cand[POOL][x]);
        }
        print_state(s);
        for (int a = 0; a < ARMS; ++a) {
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
    else if (argc == 8 && !strcmp(argv[1], "life")) run_life(argv+2);
    else return inherited_episode_main(argc, argv);
    return 0;
}
