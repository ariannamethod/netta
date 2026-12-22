"""Preflight the unique-voice organ on already-open Turn38/world339."""
from decimal import localcontext
import json
from pathlib import Path
import tempfile
import experiment as w
import verify as v


def main():
    prior=Path('/Users/ataeff/arianna-codex/repos/netta-astra-turn38-20261222/turns/turn38')
    assert prior.is_dir()
    with tempfile.TemporaryDirectory(dir=w.HERE) as tmp:
        path=Path(tmp)/'world339-switched.tsv.gz'
        scores,writer_exposure=w.run(339,'switched',prior/'data/world339',
                                     prior/'memory/world339',path)
        old_here,old_ns=v.base.HERE,v.base.NS
        v.base.HERE,v.base.NS=prior,'netta-hidden-seam-v1'
        try:
            tapes,decisions,labels=v.base.check_source(prior/'data/world339',339)
            table=v.base.recount(prior/'memory/world339',tapes,decisions,labels)
        finally:
            v.base.HERE,v.base.NS=old_here,old_ns
        with localcontext() as ctx:
            ctx.prec=50
            result=v.replay(path,(prior/'data/world339/switched.bin').read_bytes(),table,scores)
        assert result['exposure']==writer_exposure
        receipt=dict(world=339,regime='switched',forecasts=len(w.ARMS)*w.N,
                     exposure=writer_exposure,max_error=result['max_error'])
        assert writer_exposure['duplicate_rows'][1]>0
        assert writer_exposure['active'][1]>0
        w.save(w.HERE/'PREFLIGHT.json',receipt)
        print(json.dumps(receipt,sort_keys=True))


if __name__=='__main__':
    main()
