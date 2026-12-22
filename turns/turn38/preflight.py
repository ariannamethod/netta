"""Only previously opened input. No new world in this check."""
from decimal import localcontext
import gzip
from pathlib import Path
import tempfile
import experiment as w
import verify as v


def main():
    prior = w.P37/'data/world328'
    with tempfile.TemporaryDirectory(dir=w.HERE) as tmp:
        folder = Path(tmp)
        for j,names in enumerate((('sourceAB','sourceBA'),('sourceCD','sourceDC'))):
            raw = b''.join((prior/(n+'.bin')).read_bytes() for n in names)
            (folder/f'parent{j}.bin').write_bytes(raw)
        tapes, decisions = [], []
        for j in range(2):
            stem = folder/f'parent{j}'
            path = stem.with_suffix('.tsv.gz')
            w.trace([v.HERE/'episode','trace','compact'],stem.with_suffix('.bin'),path)
            with gzip.open(path,'rt') as f:
                tape = bytes(int(row.split('\t')[5]) for row in list(f)[1:])
            decision = w.locate(tape)
            assert decision==v.locate(tape)
            tapes.append(tape)
            decisions.append(decision)
        memory = folder/'books'
        w.build(tapes,[x['cut'] for x in decisions],[16384]*2,memory)
        table = v.recount(memory,tapes,decisions,[16384]*2)
        path = folder/'test.tsv.gz'
        scores = w.run(328,'switched',prior,memory,path)
        with localcontext() as ctx:
            ctx.prec = 50
            result = v.replay(path,(prior/'switched.bin').read_bytes(),table,scores)
        receipt = dict(world=328,regime='switched',forecasts=7*16384,
                       locator=decisions,max_error=result['max_error'])
        w.save(v.HERE/'PREFLIGHT.json',receipt)
        print(receipt)


if __name__=='__main__':
    main()
