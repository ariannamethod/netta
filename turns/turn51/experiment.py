"""Run the sealed Turn50 executable on the six Turn46 control tapes."""
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import hashlib
import math
import shutil
import subprocess
import sys

from inputs import BOOKS, EPISODE, HERE, JOBS, ORDINARY, T46, check, inventory, material, save, sha, target


def inspect(trace, world, reg):
    key = target(world)
    stats = [dict(bank=bank, events=[], blocked=0, first_block=None,
                  first_change=None, changed_candidates=0, better=0, worse=0,
                  off_address_received_changes=0, identical=True)
             for bank in BOOKS[2:]]
    gains = [[], []]
    prefix = hashlib.sha256()
    visits = 0
    with gzip.open(trace, 'rt') as stream, gzip.open(T46/'.replay'/trace.name, 'rt') as control:
        rows = csv.DictReader(stream, delimiter='\t')
        baseline = csv.DictReader(control, delimiter='\t')
        for t, (row, old) in enumerate(zip(rows, baseline, strict=True)):
            assert int(row['t']) == t
            for field in ('t', 'truth', 'record', 'rank'):
                assert row[field] == old[field]
            if t < 8192:
                prefix.update(('\t'.join(row.values())+'\n').encode())
            q, before = (r['quotes'].split(',') for r in (row, old))
            assert all(q[j:j+4] == before[j:j+4] for j in ORDINARY)
            d = list(map(float, row['detector'].split(',')))
            assert len(d) == 40
            at_key = int(row['record']) == key
            visits += at_key
            for arm, out in enumerate(stats):
                j = 8*arm
                out['identical'] &= q[j:j+4] == q[j+4:j+8]
                candidate = float(q[j+5])-float(q[j+1])
                paid = float(q[j+6])-float(q[j+2])
                gains[arm].append(paid)
                if candidate:
                    assert at_key
                    out['changed_candidates'] += 1
                    out['better'] += candidate > 0
                    out['worse'] += candidate < 0
                    if out['first_change'] is None:
                        out['first_change'] = dict(t=t, byte=int(row['truth']),
                            ordinary=float(q[j+1]), treated=float(q[j+5]), received=paid)
                out['off_address_received_changes'] += not at_key and paid != 0
                if not at_key:
                    continue
                for slot in range(2):
                    k = 20*arm+10*slot
                    slow, retained, fast = d[k+2], d[k+6], d[k+7]
                    chosen = bool(d[k+8])
                    blocked = slow < 2 <= fast and retained <= 0
                    if chosen or blocked:
                        event = dict(t=t, byte=int(row['truth']), slot=slot, slow=slow,
                                     retained=retained, fast=fast, origin=int(d[k+9]))
                        if chosen:
                            out['events'].append(dict(event, route='slow' if slow >= 2 else 'fast'))
                        if blocked:
                            out['blocked'] += 1
                            if out['first_block'] is None:
                                out['first_block'] = event
        assert t == 16383
    for samples, out in zip(gains, stats, strict=True):
        out['whole'] = math.fsum(samples)
        out['tail'] = math.fsum(samples[8192:])
    return dict(world=world, regime=reg, target=key, visits=visits, prefix=prefix.hexdigest(),
                trace=sha(trace), banks=stats)


def run(job):
    world, reg = job
    src, folder, _ = material(world)
    books = src/'memory'/folder
    command = [EPISODE, *(books/f'{name}.bin' for name in BOOKS), str(target(world))]
    trace = HERE/f'.replay/{world}-{reg}.tsv.gz'
    with (src/f'data/{folder}/{reg}.bin').open('rb') as tape, trace.open('xb') as raw:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw, compresslevel=2, mtime=0) as output:
            with subprocess.Popen(command, stdin=tape, stdout=subprocess.PIPE) as worker:
                shutil.copyfileobj(worker.stdout, output)
                assert worker.wait() == 0
    return inspect(trace, world, reg)


def judge(rows):
    assert [(r['world'], r['regime']) for r in rows] == JOBS
    return dict(S1=all(b['identical'] and not b['events']
                      for r in rows if r['regime'] == 'recombined' for b in r['banks']),
                S2=all(b['whole'] >= -1-1e-7
                      for r in rows if (r['world'], r['regime']) == (349, 'switched')
                      for b in r['banks']))


if __name__ == '__main__':
    assert __debug__
    if sys.argv[1:] == ['freeze']:
        assert all(not (HERE/name).exists() for name in ('.replay', 'RESULT.json', 'VERIFY.json'))
        save('FREEZE.json', inventory())
    elif sys.argv[1:] == ['run']:
        digest = check()
        (HERE/'.replay').mkdir()
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(run, JOBS))
        gates = judge(rows)
        save('RESULT.json', dict(freeze=digest, lives=rows, gates=gates))
        print(gates)
    else:
        raise SystemExit('use freeze or run')
