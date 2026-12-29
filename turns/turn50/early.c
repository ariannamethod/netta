/* Turn50. A retained loss may confirm an early alarm. */
#include "../turn46/.build/turn38_core.c"

typedef struct {
    SLWealth field;
    size_t time;
    int ready;
} Impression;

static void early_life(char **paths, int target) {
    Grammar pool = load_grammar(paths[0]);
    R3Bank two = r3_load_bank(paths[1]);
    SLBank banks[COARSE];
    for (int a = 0; a < COARSE; ++a) banks[a] = sl_load_bank(paths[2+a/2]);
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
    double debt[2][2][3] = {{{0}}}; /* arm, episode, slow/retained/fast */
    Impression memory[2][2] = {{{{0},0,0}}};
    puts("t\ttruth\tk\theads\tcold_heads\trank\trecord\tnorm\tshadow\tadmitted\tbefore\tdetector\tafter\tquotes");
    for (;;) {
        Quote q;
        quote_cold(front, &life, &q);
        Match m = branch_match(&pool, &hist);
        int j = m.nmatches ? m.matches[0] : -1;
        Record *s = &state[j+1];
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

        double without[2][2][256], retained[2][2][2][256];
        int active[2][2] = {{0}}, had[2][2] = {{0}};
        int visit = j >= 0 && j == target;
        for (int i = 0; i < 2; ++i) {
            int a = 2*i+1;
            for (int e = 0; e < 2; ++e) {
                memcpy(without[i][e], cand[a], sizeof(base));
                memcpy(retained[i][e][0], cand[a], sizeof(base));
                memcpy(retained[i][e][1], cand[a], sizeof(base));
                if (!visit) continue;
                const double *votes[4];
                for (int k = 0; k < 4; ++k) votes[k] = book[a][k];
                SLWealth tmp = s->detail[a];
                active[i][e] = tmp.h[e] > 0;
                tmp.h[e] = 0;
                double muted[256];
                sl_source(&tmp, src[COARSE], votes, muted);
                r3_quote2(&s->permission, q.cold, muted, without[i][e]);
                if (memory[i][e].ready) {
                    had[i][e] = 1;
                    SLWealth past = memory[i][e].field;
                    double remembered[256];
                    sl_source(&past, src[COARSE], votes, remembered);
                    r3_quote2(&s->permission, q.cold, remembered, retained[i][e][0]);
                    past.h[e] = 0;
                    sl_source(&past, src[COARSE], votes, remembered);
                    r3_quote2(&s->permission, q.cold, remembered, retained[i][e][1]);
                }
                norm = fmax(norm, validate(without[i][e]));
                norm = fmax(norm, validate(retained[i][e][0]));
                norm = fmax(norm, validate(retained[i][e][1]));
            }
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

        if (visit) {
            for (int i = 0; i < 2; ++i) {
                int a = 2*i+1;
                for (int e = 0; e < 2; ++e) {
                    if (!memory[i][e].ready && active[i][e] &&
                        cand[a][x] > without[i][e][x]) {
                        memory[i][e].field = s->detail[a];
                        memory[i][e].time = q.bf.t;
                        memory[i][e].ready = 1;
                    }
                }
            }
        }

        if (j >= 0) {
            for (int a = 0; a < COARSE; ++a) {
                double truth[4];
                for (int e = 0; e < 4; ++e) truth[e] = book[a][e][x];
                sl_observe(&s->detail[a], src[COARSE][x], truth);
            }
            er_observe(&s->coarse, base[x], parent[0][x], parent[1][x]);
            r3_observe2(&s->permission, base[x], cand[POOL][x]);
        }

        for (int i = 0; i < 2; ++i) {
            int slow = -1, fast = -1;
            double prior[2][3];
            memcpy(prior, debt[i], sizeof(prior));
            for (int e = 0; e < 2; ++e) {
                double *d = debt[i][e];
                if (!visit) continue;
                if (!active[i][e]) {
                    d[0] = d[1] = d[2] = 0;
                    continue;
                }
                d[0] = fmax(-2.0, prior[e][0]+without[i][e][x]-cand[2*i+1][x]);
                d[1] = had[i][e] ? fmax(-2.0, prior[e][1]+retained[i][e][1][x]
                                         -retained[i][e][0][x]) : 0;
                d[2] = fmax(0.0, prior[e][2]+without[i][e][x]-cand[2*i+1][x]);
                if (d[0] >= 2 && (slow < 0 || d[0] > debt[i][slow][0])) slow = e;
                if (d[2] >= 2 && d[1] > 0 && (fast < 0 || d[2] > debt[i][fast][2])) fast = e;
            }
            int chosen = slow >= 0 ? slow : fast;
            for (int e = 0; e < 2; ++e) {
                printf("%c%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%d,%lld",
                       i || e ? ',' : '\t', without[i][e][x], prior[e][0], debt[i][e][0],
                       retained[i][e][1][x], retained[i][e][0][x], prior[e][1], debt[i][e][1],
                       debt[i][e][2], chosen == e,
                       memory[i][e].ready ? (long long)memory[i][e].time : -1LL);
            }
            if (chosen >= 0) {
                s->detail[2*i+1].h[chosen] = 0;
                for (int e = 0; e < 2; ++e)
                    debt[i][e][0] = debt[i][e][1] = debt[i][e][2] = 0;
            }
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
    if (argc != 6) fail("expected pooled coarse learned mirror key_index");
    char *end = NULL;
    long target = strtol(argv[5], &end, 10);
    if (end == argv[5] || *end || target < -1 || target >= 24) fail("key index");
    early_life(argv+1, (int)target);
    return 0;
}
