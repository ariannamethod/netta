"""Descriptive comparisons promised by the protocol; no gate is changed."""
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
WORLDS=range(344,352)


def main():
    receipt=json.loads((HERE/'VERIFY.json').read_text())
    lookup={(w['world'],r):w['lives'][r]['scores']
            for w in receipt['worlds'] for r in w['lives']}
    mean=lambda xs:math.fsum(xs)/len(xs)
    vals=lambda arm,key:[lookup[w,'switched'][arm][key] for w in WORLDS]
    comparisons={}
    for law in ('unique','ordinary'):
        comparisons[law]={}
        for control in ('mirror','scrambled','coarse'):
            control_arm='coarse' if control=='coarse' else law+'_'+control
            ds=[a-b for a,b in zip(vals(law+'_learned','tail'),vals(control_arm,'tail'))]
            comparisons[law][control]=dict(mean=mean(ds),wins=sum(x>0 for x in ds),per_world=ds)
    # Keep the construction explicit so malformed labels cannot silently enter a report.
    interaction={}
    for control in ('mirror','scrambled','coarse'):
        xs=[a-b for a,b in zip(comparisons['unique'][control]['per_world'],
                                comparisons['ordinary'][control]['per_world'])]
        interaction[control]=dict(mean=mean(xs),per_world=xs)
    output=dict(comparisons=comparisons,interaction=interaction,
                gate_direction=receipt['quantities']['direction'],
                law_mean=receipt['quantities']['law_mean'])
    with (HERE/'ANALYSIS.json').open('x') as f:
        json.dump(output,f,indent=2,sort_keys=True,allow_nan=False)
        f.write('\n')
    print(json.dumps(output,sort_keys=True))


if __name__=='__main__':
    main()
