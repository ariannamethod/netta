"""Compare both completed replay trees to the sealed receipts."""
import hashlib, json
from pathlib import Path

here = Path(__file__).resolve().parents[1]
root = here.parents[1]
assert __debug__
hashes = {}
for turn in (44,45,46):
    names = ['FREEZE','RESULT','VERIFY','RAW','INTERVALS']
    if turn==44:
        names.append('audit/REPLAY')
    for name in names:
        rel = f'turns/turn{turn}/{name}.json'
        folder = 'chain' if name.startswith('audit/') else 'batch'
        data = (here/'.audit'/folder/rel).read_bytes()
        assert data == (root/rel).read_bytes(), rel
        if name=='VERIFY':
            v = json.loads(data)
            assert v['forecasts']==3670016 and v['max_error']<=1e-7
            assert v['minimum']>=-1-1e-7 and v['drawdown']<=16+1e-7
        hashes[rel] = hashlib.sha256(data).hexdigest()
        print(rel, hashes[rel])
with Path(__file__).with_name('REPLAY.json').open('x') as out:
    json.dump(hashes,out,indent=2,sort_keys=True)
    out.write('\n')
