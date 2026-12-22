/* Turn42: copy only the first episode pair's wealth at the recipient switch. */
#include ".build/turn38_core.c"

enum {
    S42_LEARNED, S42_LEARNED_FROM_MIRROR,
    S42_MIRROR, S42_MIRROR_FROM_LEARNED,
    S42_COARSE, S42_POOL, S42_COLD, S42_ARMS
};

typedef struct {
    R3Two permission;
    ERWealth coarse;
    SLWealth detail[4];
} SwitchRecord;

static void print_switch_state(const SwitchRecord *s) {
    printf("\t%.17g,%.17g,%.17g", s->permission.memory, s->coarse.a, s->coarse.b);
    for (int a = 0; a < 4; ++a)
        for (int e = 0; e < 4; ++e) printf(",%.17g", s->detail[a].h[e]);
}

static void print_target_detail(const SwitchRecord *s) {
    for (int a = 0; a < 4; ++a)
        for (int e = 0; e < 4; ++e)
            printf("%s%.17g", a || e ? "," : "", s->detail[a].h[e]);
}

static void switch_life(char **paths, int target) {
    Grammar pool = load_grammar(paths[0]);
    R3Bank two = r3_load_bank(paths[1]);
    SLBank banks[4];
    for (int a = 0; a < 4; ++a) banks[a] = sl_load_bank(paths[2 + (a >= 2)]);
    check_projection(&pool, &two, banks);
    if (target < 0 || (size_t)target >= banks[0].book[0].records) fail("target record");
    BFState *front = bf_create();
    if (!front) fail("frontend");
    PRLife life;
    pr_life_init(&life);
    SwitchRecord state[MAX_RECORDS+1] = {0};
    for (int i = 0; i <= MAX_RECORDS; ++i) r3_init2(&state[i].permission);
    History hist = {{0}, 0};
    Outer outer[S42_ARMS] = {{0}};
    double shadow = 0.0;
    int admitted = 0, copied = 0;
    double snapshot[4] = {0};
    puts("t\ttruth\tk\theads\tcold_heads\trank\trecord\tnorm\tshadow\tadmitted\tcopied\tsnapshot\tbefore\ttarget_before\tafter\ttarget_after\tquotes");
    for (;;) {
        Quote q;
        quote_cold(front, &life, &q);
        if (q.bf.t == 8192) {
            SwitchRecord *z = &state[target+1];
            if (memcmp(&z->detail[0], &z->detail[1], sizeof(SLWealth)) ||
                memcmp(&z->detail[2], &z->detail[3], sizeof(SLWealth)))
                fail("pre-switch clones diverged");
            snapshot[0] = z->detail[0].h[0]; snapshot[1] = z->detail[0].h[1];
            snapshot[2] = z->detail[2].h[0]; snapshot[3] = z->detail[2].h[1];
            z->detail[1].h[0] = snapshot[2]; z->detail[1].h[1] = snapshot[3];
            z->detail[3].h[0] = snapshot[0]; z->detail[3].h[1] = snapshot[1];
            copied = 1;
        }
        Match m = branch_match(&pool, &hist);
        int j = m.nmatches ? m.matches[0] : -1;
        SwitchRecord *s = &state[j+1];
        double base[256], parent[2][256], book[4][4][256];
        double src[S42_ARMS][256], cand[S42_ARMS][256], live[S42_ARMS][256];
        candidate(&q, &m, base);
        memcpy(src[S42_POOL], base, sizeof(base));
        memcpy(src[S42_COLD], q.cold, sizeof(q.cold));
        for (int p = 0; p < 2; ++p) {
            Match b = r3_record_match(&two.book[p], j);
            candidate(&q, &b, parent[p]);
        }
        er_source(&s->coarse, base, parent[0], parent[1], src[S42_COARSE]);
        double norm = validate(q.cold);
        for (int a = 0; a < 4; ++a) {
            const double *votes[4];
            for (int e = 0; e < 4; ++e) {
                Match b = r3_record_match(&banks[a].book[e], j);
                candidate(&q, &b, book[a][e]);
                votes[e] = book[a][e];
                norm = fmax(norm, validate(votes[e]));
            }
            sl_source(&s->detail[a], src[S42_COARSE], votes, src[a]);
            if (sl_silent(&s->detail[a]) && memcmp(src[a], src[S42_COARSE], sizeof(base)))
                fail("silent detail");
        }
        for (int a = 0; a < S42_ARMS; ++a) {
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
        printf("%zu\t%d\t%d\t", q.bf.t, x, q.k);
        print_heads(&q, 0); putchar('\t'); print_heads(&q, 1);
        printf("\t%u\t%d\t%.17g\t%.17g\t%d\t%d\t%.17g,%.17g,%.17g,%.17g",
               (unsigned)q.rank[x], j, norm, shadow, admitted, copied,
               snapshot[0], snapshot[1], snapshot[2], snapshot[3]);
        print_switch_state(s); putchar('\t'); print_target_detail(&state[target+1]);
        shadow += cand[S42_POOL][x]-q.cold[x];
        int admit = !admitted && shadow >= 32;
        if (admit) admitted = 1;
        if (j >= 0) {
            for (int a = 0; a < 4; ++a) {
                double truth[4];
                for (int e = 0; e < 4; ++e) truth[e] = book[a][e][x];
                sl_observe(&s->detail[a], src[S42_COARSE][x], truth);
            }
            er_observe(&s->coarse, base[x], parent[0][x], parent[1][x]);
            r3_observe2(&s->permission, base[x], cand[S42_POOL][x]);
        }
        print_switch_state(s); putchar('\t'); print_target_detail(&state[target+1]);
        for (int a = 0; a < S42_ARMS; ++a) {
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
    for (int a = 0; a < 4; ++a) sl_free_bank(&banks[a]);
    r3_free_bank(&two);
    r3_free_grammar(&pool);
}

int main(int argc, char **argv) {
    if (argc == 7 && !strcmp(argv[1], "life42")) {
        char *end = NULL;
        long target = strtol(argv[6], &end, 10);
        if (!end || *end || target < 0 || target > MAX_RECORDS) fail("target argument");
        switch_life(argv+2, (int)target);
    } else return turn38_boundary_main(argc, argv);
    return 0;
}
