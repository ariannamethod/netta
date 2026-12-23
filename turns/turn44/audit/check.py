"""Check both historical repairs and reprice the retained Turn43 tape."""
import csv, gzip, hashlib, json, math, sys
from pathlib import Path

here = Path(__file__).resolve().parent
t42, t43 = (here.parents[1]/f'turn{n}' for n in (42,43))
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p: json.loads(p.read_bytes())

def repairs():
    for which in ['reader','freeze_path']:
        record = read(t42/(which.upper()+'_REPAIR.json'))
        d = t42/f'audit/{which}_pre_repair'
        for n,k in [('VERIFY','verify_receipt'),('RAW','raw')]:
            assert sha((d/(n+'.json')).read_bytes())==record['old_'+k+'_sha256']
        v = read(d/'VERIFY.json')
        assert v['result_sha256']==record['old_result_sha256']
        if which=='reader':
            for key in ('local','other'):
                v[key]['received'][3] *= -1
        v['result_sha256']=sha((t42/'RESULT.json').read_bytes())
        assert v==read(t42/'VERIFY.json')
    fix = read(t43/'READER_REPAIR.json')
    v = (t43/'verify.py').read_bytes()
    f = (t43/'FREEZE.json').read_bytes()
    assert sha(v)==fix['new_verify_sha256'] and sha(f)==fix['new_freeze_sha256']
    original = v.replace(b"replayed['snapshot']==read(T42/'VERIFY.json')['snapshot']",
                         b"replayed['snapshot']==snapshot_quote")
    assert sha(original)==fix['old_verify_sha256']
    assert sha(f.replace(sha(v).encode(),sha(original).encode()))==fix['old_freeze_sha256']

def audit(path):
    result,verified = read(t43/'RESULT.json'),read(t43/'VERIFY.json')
    assert sha(path.read_bytes())==result['trace']
    local = [[],[]]
    carry = [[],[]]
    with gzip.open(path,'rt') as f:
        for t,row in enumerate(csv.DictReader(f,delimiter='\t')):
            assert t==int(row['t'])
            q = list(map(float,row['quotes'].split(',')))
            if t<8192:
                assert q[:4]==q[4:8] and q[8:12]==q[12:16]
                previous = list(map(float,row['target_after'].split(',')))
                continue
            if t==8192:
                previous[4:6]=previous[12:14]=[0.,0.]
                assert previous==list(map(float,row['target_before'].split(',')))
            for i,k in enumerate((0,8)):
                dest = local if int(row['record'])==1 else carry
                dest[i].append(q[k+6]-q[k+2])
                if dest is carry:
                    assert q[k:k+2]==q[k+4:k+6]
    assert t==16383
    for i,label in enumerate(['learned','mirror']):
        a,b=math.fsum(local[i]),math.fsum(carry[i])
        assert abs(a+b-(verified['tail'][label+'_zeroed']-verified['tail'][label]))<1e-7
        print(label,a,b,a+b)
    assert not verified['material_pass'] and not verified['conditions']['R4']

if __name__=='__main__':
    assert __debug__
    repairs()
    audit(Path(sys.argv[1]))
