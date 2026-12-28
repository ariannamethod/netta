/* Turn49: after Turn46's verdict, the field retained at an episode's first
 * positive realized contribution may propose one return against the present. */
#include "../turn46/.build/turn38_core.c"

typedef struct {
    SLWealth field;
    size_t time;
    int ready;
} Impression;

static void proposal_life(char **paths, int target) {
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
    double debt[2][2] = {{0}};
    Impression memory[2][2] = {{{{0},0,0}}};
    int proposer[2] = {-1,-1};
    double adv[2] = {0,0};
    int done[2] = {0,0};
    puts("t\ttruth\tk\theads\tcold_heads\trank\trecord\tnorm\tshadow\tadmitted\tbefore\tdetector\tproposal\tafter\tquotes");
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
        /* Leave-one-out and proposal forecasts before observing x. */
        double without[2][2][256], prop[2][256];
        int active[2][2] = {{0}}, live_prop[2];
        int visit = j >= 0 && j == target;
        for (int i = 0; i < 2; ++i) {
            int a = 2*i+1;
            live_prop[i] = proposer[i] >= 0 && !done[i];
            memcpy(prop[i], cand[a], sizeof(base));
            const double *votes[4];
            for (int k = 0; k < 4; ++k) votes[k] = book[a][k];
            for (int e = 0; e < 2; ++e) {
                if (!visit) {
                    memcpy(without[i][e], cand[a], sizeof(base));
                    continue;
                }
                SLWealth tmp = s->detail[a];
                active[i][e] = tmp.h[e] > 0;
                tmp.h[e] = 0;
                double muted[256];
                sl_source(&tmp, src[COARSE], votes, muted);
                r3_quote2(&s->permission, q.cold, muted, without[i][e]);
                norm = fmax(norm, validate(muted));
                norm = fmax(norm, validate(without[i][e]));
            }
            if (visit && live_prop[i]) {
                SLWealth past = s->detail[a];
                past.h[proposer[i]] = memory[i][proposer[i]].field.h[proposer[i]];
                double proposed[256];
                sl_source(&past, src[COARSE], votes, proposed);
                r3_quote2(&s->permission, q.cold, proposed, prop[i]);
                norm = fmax(norm, validate(proposed));
                norm = fmax(norm, validate(prop[i]));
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
        /* Retain the pre-observation field at a first positive contribution. */
        int captured[2][2] = {{0}};
        if (visit) {
            for (int i = 0; i < 2; ++i) {
                int a = 2*i+1;
                for (int e = 0; e < 2; ++e) {
                    if (!memory[i][e].ready && active[i][e] &&
                        cand[a][x] > without[i][e][x]) {
                        memory[i][e].field = s->detail[a];
                        memory[i][e].time = q.bf.t;
                        memory[i][e].ready = 1;
                        captured[i][e] = 1;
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
        /* Turn46 verbatim: only future visits can see a reset. */
        for (int i = 0; i < 2; ++i) {
            int a = 2*i+1;
            double prior[2] = {debt[i][0],debt[i][1]};
            if (visit) {
                for (int e = 0; e < 2; ++e)
                    debt[i][e] = active[i][e] ?
                        fmax(-2.0, prior[e]+without[i][e][x]-cand[a][x]) : 0;
            }
            int chosen = -1;
            if (debt[i][0] >= 2.0 || debt[i][1] >= 2.0)
                chosen = debt[i][0] >= debt[i][1] ? 0 : 1;
            for (int e = 0; e < 2; ++e)
                printf("%c%.17g,%.17g,%.17g,%d,%d,%lld", i || e ? ',' : '\t',
                       without[i][e][x], prior[e], debt[i][e], chosen == e,
                       captured[i][e],
                       memory[i][e].ready ? (long long)memory[i][e].time : -1LL);
            if (chosen >= 0) {
                s->detail[a].h[chosen] = 0;
                debt[i][0] = debt[i][1] = 0;
                if (proposer[i] < 0 && memory[i][chosen].ready) {
                    proposer[i] = chosen;
                    adv[i] = 0;
                }
            }
        }
        /* The armed proposal competes blind; two bits reinstate one weight. */
        for (int i = 0; i < 2; ++i) {
            int a = 2*i+1;
            double before = adv[i];
            int won = 0;
            if (visit && live_prop[i]) {
                adv[i] = fmax(-2.0, adv[i]+prop[i][x]-cand[a][x]);
                if (adv[i] >= 2.0) {
                    s->detail[a].h[proposer[i]] =
                        memory[i][proposer[i]].field.h[proposer[i]];
                    done[i] = 1;
                    won = 1;
                }
            }
            printf("%c%.17g,%.17g,%.17g,%d,%d,%d", i ? ',' : '\t',
                   prop[i][x], before, adv[i], proposer[i], live_prop[i], won);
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
    proposal_life(argv+1, (int)target);
    return 0;
}
