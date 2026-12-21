from collections import Counter
import numpy as np

def summarize(rows,data):
    paired=[r for r in rows if r['source']=='paired']
    usable=[r for r in paired if r['index'] is not None]
    kept=[r for r in usable if not r['choice']]
    accepted=[r for r in usable if r['choice']]
    def units(k):
        v=data[k].astype(float).reshape(len(data[k]),-1)
        return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)
    x=np.concatenate([units(k) for k in ('current','target','base')],axis=1)
    conflicts={}
    for r in rows:
        j=r['index']
        if j is None:continue
        k=(r['seed'],*(data[key][j].tobytes() for key in ('current','target','base')))
        conflicts.setdefault(k,set()).add(r['choice'])
    votes=[]
    for r in usable:
        others=[a for a in usable if r['seed']==a['seed'] and a['id']!=r['id']]
        if not others:continue
        a=min(others,key=lambda a:np.square(x[r['index']]-x[a['index']]).sum())
        votes.append((r,a))
    def vote(group):
        return [sum(bool(r['choice'])==bool(a['choice']) for r,a in group),len(group)]
    def rate(v):return v[0]/v[1] if v[1] else None
    pos=vote([(r,a) for r,a in votes if r['choice']])
    neg=vote([(r,a) for r,a in votes if not r['choice']])
    balanced=(rate(pos)+rate(neg))/2 if pos[1] and neg[1] else None
    direction=[sum(r['choice']==a['choice'] for r,a in votes if r['choice']),pos[1]]
    def metrics(group):
        return dict(n=len(group),push=sum(bool(r['choice']) for r in group),keep=sum(r['choice']==0 for r in group),
                    withheld=sum(r['choice'] is None for r in group),reason=dict(Counter(r['reason'] for r in group)))
    stats=dict(paired=metrics(paired),ordinary=len(rows)-len(paired),resolved=len(usable),
               accepted_layouts=len({r['id'] for r in accepted}),rejected_layouts=len({r['id'] for r in kept}),
               full_strength=sum(r['magnitude']==1 for r in accepted),
               reasons_stable=sum(r['physical_agrees'] for r in usable),
               exact_conflicts=sum(len(v)>1 for v in conflicts.values()),
               duplicates=len(data['choice'])-len(conflicts),push_recall=pos,keep_recall=neg,
               balanced=balanced,exact_push_direction=direction)
    for field in ('id','stage','task','direction','panel','seed'):
        stats[field]={str(k):metrics([r for r in paired if r[field]==k]) for k in sorted(set(r[field] for r in paired))}
    stats['sparse']=[k for k in ('left','right','up','down') if sum(r['direction']==k for r in accepted)<2]
    stats['screen']=dict(
        yield_ok=len(usable)>=30 and len(usable)>=.7*len(paired) and min(len(accepted),len(kept))>=10
            and min(stats['accepted_layouts'],stats['rejected_layouts'])>=5
            and all(sum(r['seed']==i for r in group)>=3 for group in (accepted,kept) for i in (8,9,10)),
        labels_ok=stats['exact_conflicts']==0 and bool(usable) and stats['reasons_stable']>=.9*len(usable),
        agreement_ok=balanced is not None and balanced>=.60)
    return stats
