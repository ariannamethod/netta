"""Swap the two archives to run the frozen DIRECT path on the scrambled counts."""
import csv
from decimal import Decimal, localcontext
import gzip
import json
import math
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.parents[1] / 'turn37'
sys.path.insert(0, str(PARENT))
import verify as v


def life(w):
    path = f'world{w}/switched'
    folder = PARENT / 'memory' / f'world{w}'
    books = ['null4_full.bin', 'bank2_full.bin', 'pooled_full.bin', 'bank4_full.bin']
    args = [PARENT/'episode', 'predict', *(folder/n for n in books)]
    outer = v.p33.SharedOuter()
    wealth = [v.p34.SelWealth() for _ in range(24)]
    deltas = {k: [] for k in ('coarse', 'hier', 'null', 'direct_null', 'candidate_coarse')}
    error = shadow = 0.
    changed, first, events = 0, None, []
    with (PARENT/'data'/(path+'.bin')).open('rb') as inp, \
            gzip.open(PARENT/'results'/(path+'.tsv.gz'), 'rt') as src, \
            subprocess.Popen(args, stdin=inp, stdout=subprocess.PIPE, text=True) as proc:
        rows = csv.DictReader(src, delimiter='\t')
        rerun = csv.DictReader(proc.stdout, delimiter='\t')
        for t in range(v.N):
            old, swap = next(rows), next(rerun)
            for key in ('t','truth','logcold','record','coarse_live','pooled_candidate','admitted','admission_shadow'):
                assert old[key] == swap[key]
            prices = v.floats(old['sources'])
            assert v.floats(swap['sources']) == prices[:3]+prices[7:]+prices[3:7]
            assert swap['hier_live'] == old['null_live'] and swap['null_live'] == old['hier_live']
            j = int(old['record'])
            cold = float(old['logcold'])
            coarse = v.floats(old['corrected'])[1]
            state = wealth[j] if j >= 0 else v.p34.SelWealth()
            corrected = state.source(coarse, prices[7:])
            u = Decimal(old['state_before'].split(',')[0])
            q = v.p33.log_mix(u, corrected, cold)
            shadow += float(old['pooled_candidate']) - cold
            quote = outer.step(t, cold, q, not outer.active and shadow >= 32)
            error = max(error, abs(q-float(swap['direct_candidate'])),
                        abs(quote['live']-float(swap['direct_live'])),
                        abs(corrected-v.floats(swap['corrected'])[0]))
            if j >= 0:
                state.observe(coarse, prices[7:])
            if abs(float(swap['direct_candidate'])-float(old['null_candidate'])) > 1e-7:
                changed += 1
                if first is None:
                    first = dict(t=t, old=float(old['null_candidate']), repaired=float(swap['direct_candidate']))
            if t >= v.MOVE:
                for arm in ('coarse','hier','null'):
                    deltas[arm].append(float(old['direct_live'])-float(old[arm+'_live']))
                deltas['candidate_coarse'].append(float(old['direct_candidate'])-float(old['coarse_candidate']))
                deltas['direct_null'].append(float(old['direct_live'])-float(swap['direct_live']))
                if (w,t) in ((328,10021),(333,11957)):
                    events.append(dict(row=old, corrected_null_live=swap['direct_live']))
        assert next(rows,None) is next(rerun,None) is None and proc.wait() == 0 and error < 1e-7
    return dict(world=w, tail={k:math.fsum(x) for k,x in deltas.items()},
                changed=changed, first=first, error=error, events=events)


if __name__ == '__main__':
    with localcontext() as ctx:
        ctx.prec = 50
        worlds = [life(w) for w in v.WORLDS]
    sums = {}
    for k in worlds[0]['tail']:
        x = [r['tail'][k] for r in worlds]
        sums[k] = dict(mean=math.fsum(x)/8, wins=sum(i>0 for i in x), values=x)
    d3 = sums['direct_null']
    receipt = dict(worlds=worlds, comparisons=sums, D3=d3['mean']>1 and d3['wins']>=5)
    with (HERE/'REPRICE37.json').open('x') as stream:
        json.dump(receipt, stream, indent=2, allow_nan=False)
    print(sums, receipt['D3'])
