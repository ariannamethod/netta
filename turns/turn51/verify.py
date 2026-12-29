"""Independently replay the six lives with the established Turn50 arithmetic."""
from concurrent.futures import ProcessPoolExecutor
import csv
from decimal import Decimal, localcontext
import gzip
import importlib.util
import math

from inputs import HERE, JOBS, TURNS, check, read, save, sha, material

spec = importlib.util.spec_from_file_location('reader38', TURNS/'turn38/verify.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
p = base.p


class Detail(base.reader.SelWealth):
    def observe(self, pooled, episodes):
        earlier = self.h[:]
        super().observe(pooled, episodes)
        if all(price == pooled for price in episodes):
            # Reproduce the binary64 neutral update checked in Turn50.
            keep = math.log2(1.-2.**-10)
            for slot, wealth in enumerate(earlier):
                a = keep + float(wealth) + float(episodes[slot]) - float(pooled)
                hi, lo = max(a, -10.), min(a, -10.)
                value = hi+math.log1p(math.exp2(lo-hi))/math.log(2.)
                assert abs(value-float(self.h[slot])) <= 1e-7
                self.h[slot] = Decimal.from_float(value)


def muted(field, slot):
    other = Detail()
    other.h[:] = field.h
    other.h[slot] = 0
    return other


def replay(row, table, src, folder):
    world, reg = row['world'], row['regime']
    key = table[(0,)][0]
    assert key == row['target']
    trace = HERE/f'.replay/{world}-{reg}.tsv.gz'
    assert sha(trace) == row['trace']
    tape = (src/f'data/{folder}/{reg}.bin').read_bytes()
    assert len(tape) == 16384
    state = [base.Address() for _ in range(25)]
    for address in state:
        address.details = [Detail() for _ in range(4)]
    outer = [base.p33.SharedOuter() for _ in range(7)]
    history = []
    debt = [[[0., 0., 0.] for _ in range(2)] for _ in range(2)]
    memory = [[None, None], [None, None]]
    alarms = [[], []]
    samples = [[], []]
    identical = [True, True]
    visits, shadow, err = 0, 0., 0.
    admitted = False

    def close(actual, expected):
        nonlocal err
        for a, b in zip(actual, expected, strict=True):
            diff = abs(float(a)-float(b))
            assert diff <= 1e-7, (world, reg, t, a, b)
            err = max(err, diff)

    with gzip.open(trace, 'rt') as f, gzip.open(src/f'results/{folder}/{reg}.tsv.gz', 'rt') as g:
        rows = csv.DictReader(f, delimiter='\t')
        original = csv.DictReader(g, delimiter='\t')
        for t, (truth, r, old) in enumerate(zip(tape, rows, original, strict=True)):
            assert int(r['t']) == t and int(r['truth']) == truth and 0 <= float(r['norm']) <= 1e-8
            for field in ('t', 'truth', 'heads', 'cold_heads', 'rank', 'k', 'record', 'shadow', 'admitted'):
                assert r[field] == old[field], (world, reg, t, field)
            k = int(r['k'])
            rank = p.bindings(k, p.ints(r['heads']), truth, 'recipient')
            length, j, counts = p.suffix_match(table, history)
            assert j == int(r['record']) and rank == int(r['rank'])
            visits += j == key
            s = state[j+1]
            close(p.floats(r['before']), s.vector())
            q, oq = (p.floats(x['quotes']) for x in (r, old))
            assert len(q) == 28 and len(oq) == 44
            assert q[:4] == oq[4:8] and q[8:12] == oq[12:16] and q[16:] == oq[32:]
            cold, heads = q[-4], p.floats(r['cold_heads'])
            if rank:
                close([cold], [heads[rank-1]])
            if length:
                price = [p.source_candidate(cold, heads, rank, c) for c in counts[:11]]
                coarse = s.case.source(*price[:3])
                episodes = [price[3:7]]*2+[price[7:11]]*2
                sources = [d.source(coarse, e) for d, e in zip(s.details, episodes, strict=True)]
                sources.extend((coarse, price[0], cold))
            else:
                sources = [cold]*7
            candidates = [s.permission.quote(cold, value) for value in sources]
            close(q[::4], sources)
            close(q[1::4], candidates)
            close([float(r['shadow'])], [shadow])
            assert admitted == bool(int(r['admitted']))
            shadow += candidates[-2]-cold
            admit = not admitted and shadow >= 32
            for arm, track in enumerate(outer):
                value = track.step(t, cold, candidates[arm], admit)
                close(q[4*arm+2:4*arm+4], [value['live'], value['odds_before']])
                assert value['active_before'] == admitted
            admitted |= admit

            observed = p.floats(r['detector'])
            assert len(observed) == 40
            chosen = [-1, -1]
            for arm, a in enumerate((1, 3)):
                proposals = []
                alternatives = []
                for slot in range(2):
                    current = candidates[a]
                    quote = past_full = past_muted = current
                    old_slow, old_past, old_fast = debt[arm][slot]
                    retained = memory[arm][slot]
                    if j == key:
                        field = s.details[a]
                        quote = s.permission.quote(cold, muted(field, slot).source(coarse, episodes[a]))
                        if retained is not None:
                            _, past = retained
                            past_full = s.permission.quote(cold, past.source(coarse, episodes[a]))
                            past_muted = s.permission.quote(cold, muted(past, slot).source(coarse, episodes[a]))
                        active = field.h[slot] > 0
                        slow = past_debt = fast = 0.
                        if active:
                            delta = quote-current
                            slow, fast = max(-2., old_slow+delta), max(0., old_fast+delta)
                            if retained is None and current > quote:
                                copy = Detail()
                                copy.h[:] = field.h
                                memory[arm][slot] = (t, copy)
                            elif retained is not None:
                                past_debt = max(-2., old_past+(past_muted-past_full))
                        debt[arm][slot] = [slow, past_debt, fast]
                        if slow >= 2:
                            proposals.append((1, slow, -slot))
                        elif fast >= 2 and past_debt > 0:
                            proposals.append((0, fast, -slot))
                    slow, past_debt, fast = debt[arm][slot]
                    saved = memory[arm][slot]
                    alternatives.append((quote, old_slow, slow, past_muted, past_full, old_past,
                                         past_debt, fast, saved[0] if saved is not None else -1))
                if proposals:
                    priority, _, neg_slot = max(proposals)
                    chosen[arm] = -neg_slot
                    alarms[arm].append((t, -neg_slot, 'slow' if priority else 'fast'))
                for slot, (*values, origin) in enumerate(alternatives):
                    i = 20*arm+10*slot
                    close(observed[i:i+8], values)
                    assert observed[i+8:i+10] == [int(chosen[arm] == slot), origin], (world, reg, t)
                i = 8*arm
                identical[arm] &= q[i:i+4] == q[i+4:i+8]
                samples[arm].append(q[i+6]-q[i+2])

            if length:
                for detail, votes in zip(s.details, episodes, strict=True):
                    detail.observe(coarse, votes)
                s.case.observe(*price[:3])
                s.permission.observe(price[0], candidates[-2])
            for arm, slot in enumerate(chosen):
                if slot >= 0:
                    s.details[2*arm+1].h[slot] = 0
                    debt[arm] = [[0., 0., 0.] for _ in range(2)]
            close(p.floats(r['after']), s.vector())
            history = (history+[rank])[-32:]
    assert visits == row['visits']
    for i, expected in enumerate(row['banks']):
        assert alarms[i] == [(e['t'], e['slot'], e['route']) for e in expected['events']]
        assert identical[i] == expected['identical']
        assert math.fsum(samples[i]) == expected['whole']
        assert math.fsum(samples[i][8192:]) == expected['tail']
    return err


def verify_world(pair):
    continuing, switched = pair
    w = continuing['world']
    assert continuing['prefix'] == switched['prefix']
    src, folder, n = material(w)
    base.NS = 'netta-unique-voice-v1' if n == 39 else 'netta-functional-voice-v1'
    with localcontext() as ctx:
        ctx.prec = 50
        table = base.recount(src/f'memory/{folder}', *base.check_source(src/f'data/{folder}', w))
        return max(replay(row, table, src, folder) for row in pair)


if __name__ == '__main__':
    assert __debug__
    writer = read(HERE/'RESULT.json')
    assert writer['freeze'] == check()
    rows = writer['lives']
    assert [(r['world'], r['regime']) for r in rows] == JOBS
    with ProcessPoolExecutor(max_workers=3) as pool:
        errors = list(pool.map(verify_world, [rows[i:i+2] for i in range(0, len(rows), 2)]))
    continuing = [r for r in rows if r['regime'] == 'recombined']
    protected, = [r for r in rows if r['world'] == 349 and r['regime'] == 'switched']
    gates = dict(S1=all(b['identical'] and b['events'] == [] for r in continuing for b in r['banks']),
                 S2=min(b['whole'] for b in protected['banks']) >= -1-1e-7)
    assert writer['gates'] == gates
    receipt = dict(gates=dict(gates, S3=True), material_pass=all(gates.values()),
                   forecasts=len(rows)*7*16384, max_error=max(errors),
                   result_sha256=sha(HERE/'RESULT.json'))
    save('VERIFY.json', receipt)
    print(receipt)
