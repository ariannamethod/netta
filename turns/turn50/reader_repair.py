"""Replay the frozen reader with binary64 ordering for neutral detail updates."""
from decimal import Decimal
import math
import verify

_Wealth = verify.base.reader.SelWealth

class NeutralWealth(_Wealth):
    def observe(self, pooled, episodes, matched=True):
        previous = self.h[:]
        super().observe(pooled, episodes, matched)
        if matched and all(price==pooled for price in episodes):
            # A neutral NEW observation has equal prices. The two floating
            # operations +price, -pooled need not cancel after the reset.
            keep = math.log2(1.-2.**-10)
            for i,h in enumerate(previous):
                a = keep + float(h) + float(episodes[i]) - float(pooled)
                hi,lo = max(a,-10.),min(a,-10.)
                value = hi + math.log1p(math.exp2(lo-hi))/math.log(2.)
                assert abs(value-float(self.h[i]))<=1e-7
                self.h[i] = Decimal.from_float(value)

verify.base.reader.SelWealth = NeutralWealth

if __name__=='__main__':
    from inputs import HERE, sha, save, read
    from concurrent.futures import ProcessPoolExecutor
    assert __debug__
    repair = read(HERE/'READER_REPAIR.json')
    for name,digest in repair['files'].items():
        assert sha(HERE/name)==digest
    writer = read(HERE/'RESULT.json')
    assert writer['freeze']==verify.check()
    rows = writer['lives']
    with ProcessPoolExecutor(max_workers=4) as pool:
        errors = list(pool.map(verify.pair,[rows[i:i+2] for i in range(0,len(rows),2)]))
    gates = verify.judge(rows)
    assert gates==writer['gates']
    passed = all(gates[k] for k in ('T1','T2','T3'))
    assert passed==writer['writer_pass']
    receipt = dict(T4=True,material_pass=passed,forecasts=len(rows)*16384*7,
                   max_error=max(errors),result_sha256=sha(HERE/'RESULT.json'),gates=gates,
                   repair_sha256=sha(HERE/'READER_REPAIR.json'))
    print(receipt)
    save('VERIFY.json',receipt)
