"""Preflight the functional-voice organ on already-open Turn39/world351."""
from decimal import localcontext
import json
from pathlib import Path
import tempfile
import experiment as w
import verify as v


def main():
    prior = w.P39
    assert (prior/'data/world351').is_dir() and (prior/'memory/world351').is_dir()
    predicate = dict(
        prop_12_24 = v.functional_eq([1,2,0,0,0,0,0],[2,4,0,0,0,0,0]),
        edge_12_13 = v.functional_eq([1,2,0,0,0,0,0],[1,3,0,0,0,0,0]),
        zero_zero  = v.functional_eq([0]*7,[0]*7),
        zero_pos   = v.functional_eq([0]*7,[1,0,0,0,0,0,0]))
    assert predicate == dict(prop_12_24=True,edge_12_13=False,
                             zero_zero=True,zero_pos=False)
    with tempfile.TemporaryDirectory(dir=w.HERE) as tmp:
        path = Path(tmp)/'world351-switched.tsv.gz'
        scores,writer_exposure = w.run(351,'switched',prior/'data/world351',
                                       prior/'memory/world351',path)
        old_here,old_ns = v.base.HERE,v.base.NS
        v.base.HERE,v.base.NS = prior,'netta-unique-voice-v1'
        try:
            tapes,decisions,labels = v.base.check_source(prior/'data/world351',351)
            table = v.base.recount(prior/'memory/world351',tapes,decisions,labels)
        finally:
            v.base.HERE,v.base.NS = old_here,old_ns
        with localcontext() as ctx:
            ctx.prec = 50
            result = v.replay(path,(prior/'data/world351/switched.bin').read_bytes(),
                              table,scores)
        assert result['exposure'] == writer_exposure
        receipt = dict(world=351,regime='switched',forecasts=len(w.ARMS)*w.N,
                       predicate=predicate,exposure=writer_exposure,
                       max_error=result['max_error'])
        assert sum(writer_exposure['exact_rows'])>0
        assert all(f<=x for f,x in zip(writer_exposure['func_rows'],
                                       writer_exposure['exact_rows']))
        w.save(w.HERE/'PREFLIGHT.json',receipt)
        print(json.dumps(receipt,sort_keys=True))


if __name__=='__main__':
    main()
