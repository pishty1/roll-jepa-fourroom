"""Artifact-only physical replay and frozen-policy regeneration."""
import collect as runner
from collect import *
from signal_stats import summarize
import csv

def reconstruct(c,i,m,which,d,f,count,fork=None):
    name=identify(c,i)
    env,goal=setup(c)
    if fork is None:
        assert which=='B' and d['start']==0
        frame=env.render().copy();nav=Navigator(frame,goal)
        init=c['start']
    else:
        init,nav,frame=fork
    start=d['start'];end=d['end']
    assert start<end<=210
    obs=[init];cmd=[];flags=[];stages=[]
    for t in range(start+1,end+1):
        a=json.loads(next(f));b=json.loads(next(f));count+=1
        assert a[:5]==['ISSUED',count,name,which,t] and b[0]=='COMPLETED' and a[1:6]==b[1:6] and not b[-1]
        cmd.append(a[6]);stages.append(a[5]);flags.append(b[7]);obs.append(b[6])
    xy,_=replay(c|dict(start=init),cmd)
    np.testing.assert_array_equal(obs,xy)
    xy=xy.astype(float)
    np.testing.assert_array_equal(np.linalg.norm(xy[1:]-c['goal'],axis=1)<16,flags)
    assert not any(flags[:-1]) and (flags[-1] or end==210) and d['hit']==(end if flags[-1] else None)
    records={};corners={};used=set();points=[];idx=0;err=0.;next_t=start
    assert len(d['blue'])==end-start
    for j,t in enumerate(range(start,end+1)):
        switch=False
        if j:
            env._set_distractor_positions([d['blue'][j-1]])
            frame=env._render_frame(agent_pos=torch.tensor(obs[j],dtype=torch.float32)).permute(1,2,0).numpy()
            switch=nav.observe(frame)
        points.append(locate(frame)[0])
        if t==end:break
        if switch or t==next_t:
            if idx:assert d['blocks'][idx-1]['end']==t
            block=d['blocks'][idx];idx+=1
            stage=len(nav.events)-1
            assert block['start']==t and block['stage']==stage
            assert block['frame']==digest(frame) and block['target']==digest(nav.target)
            target=encode(m,nav.target)
            raw=predict(m,frame,target)
            corrected,_,note=decide(frame,nav.target,raw,memory=False)
            assert note==block['note']
            if which=='B':
                if note['used'] and t<180 and stage not in used and len(used)<2:
                    corners[t]=(obs[j],copy.deepcopy(nav),frame.copy())
                    used.add(stage)
                current=encode(m,frame)
                records[t]=(current[0].cpu().numpy().copy(),target[0].cpu().numpy().copy(),raw.copy())
            plan=raw if which!='B' and t==start else corrected
            if which!='B' and t==start:assert note['used']
            since=t;next_t=t+9
        assert stages[j]==len(nav.events)-1
        err=max(err,float(np.abs(plan[t-since]-cmd[j]).max()))
    assert idx==len(d['blocks']) and d['blocks'][-1]['end']==end and err<.00005
    assert json.loads(json.dumps(nav.events))==d['events']
    return count,dict(rgb=np.array(points),physical=xy,record=records,corners=corners,error=err)

def outcome(d,rec,t,key='rgb'):
    if d['hit'] is None:return steering.Outcome(None)
    path=rec[key][t-d['start']:]
    return steering.Outcome(d['hit']-t,float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()))

def make_row(c,i,b,q,block,branch=None):
    t=block['start'];note=block['note'];stage=block['stage']
    row=dict(id=c['id'],seed=i,move=t,stage=stage,task='final' if b['events'][stage]['selected'] is None else 'door',
             panel=c['panel'],doors=c['doors'],source='ordinary',direction='none',bias=note['bias'],
             a_hit=None,b_hit=None,a_px=None,b_px=None,reason='no_trigger',physical_agrees=None)
    length=block['end']-t
    if branch is None:
        answer=steering.label(note)
    else:
        a,r=branch
        left,right=outcome(a,r,t),outcome(b,q,t)
        answer=steering.label(note,(left,right))
        check=steering.label(note,(outcome(a,r,t,'physical'),outcome(b,q,t,'physical')))
        push=steering.prefer_push(left,right)
        if push is None:reason='both_miss'
        elif left.hit is None:reason='only_push'
        elif right.hit is None:reason='only_wait'
        elif push:reason='push_efficient'
        elif steering.prefer_push(right,left):reason='wait_efficient'
        else:reason='no_clear_edge'
        direction=('left' if note['bias']<0 else 'right') if note['axis']==1 else ('up' if note['bias']<0 else 'down')
        row.update(source='paired',direction=direction,a_hit=a['hit'],b_hit=b['hit'],a_px=left.pixels,b_px=right.pixels,
                   reason=reason,physical_agrees=answer==check)
        if push is False:length=a['blocks'][0]['end']-t
    row.update(choice=answer[0] if answer is not None else None,
               magnitude=answer[1] if answer is not None else None,length=length if answer is not None else None)
    return row

@torch.inference_mode()
def verify():
    p=read(P);receipt=read(R/'complete.json');initial=read(R/'start.json')
    assert p==design() and sha(P)==receipt['protocol']==initial['protocol']
    for k,h in receipt['files'].items():assert sha(R/k)==h
    models={i:load(weights,i) for i in p['seeds']}
    assert initial['weights']=={str(i):fingerprint(m) for i,m in models.items()}
    count=0;features=[];rows=[];errors=[];tracks={}
    with (R/'commands.jsonl').open() as f:
        for c in p['panel']:
            blues={}
            for i,m in models.items():
                name=identify(c,i);rec=read(R/(name+'.json'));b=rec['B']
                count,q=reconstruct(c,i,m,'B',b,f,count)
                errors.append(q['error'])
                assert len(rec)==1+len(q['corners'])
                branches={}
                for k,(t,state) in enumerate(q['corners'].items()):
                    arm=f'A{k}';a=rec[arm]
                    assert a['start']==t
                    count,r=reconstruct(c,i,m,arm,a,f,count,state)
                    errors.append(r['error'])
                    branches[t]=(a,r)
                    tracks[f'{name}-{t}']=dict(wait=r['physical'].tolist(),push=q['physical'][t:].tolist())
                for d in rec.values():
                    for t,blue in enumerate(d['blue'],d['start']+1):
                        assert blues.setdefault(t,blue)==blue
                anchors=set()
                for z in b['blocks']:
                    t=z['start']
                    if z['note']['used']:
                        if t not in branches:continue
                    else:
                        if z['stage'] in anchors or len(anchors)>=4:continue
                        anchors.add(z['stage'])
                    row=make_row(c,i,b,q,z,branches.get(t))
                    if row['choice'] is not None:
                        row['index']=len(features);features.append(q['record'][t])
                    else:row['index']=None
                    rows.append(row)
            print(c['id'],count,'verified')
        assert not f.readline()
    assert count==receipt['issued']<=p['max_commands'] and len(tracks)==receipt['pairs']
    assert initial['weights']=={str(i):fingerprint(m) for i,m in models.items()}
    eligible=[r for r in rows if r['index'] is not None]
    data={k:np.stack([v[j] for v in features]) for j,k in enumerate(('current','target','base'))}
    for k in ('choice','magnitude','length','seed'):
        data[k]=np.asarray([r[k] for r in eligible],dtype='f' if k=='magnitude' else 'int64')
    assert all(np.isfinite(v).all() for v in data.values())
    assert data['current'].shape==data['target'].shape==(len(eligible),384)
    assert data['base'].shape==(len(eligible),9,2) and np.max(np.abs(data['base']))<=1
    assert data['length'].min()>=1 and data['length'].max()<=9
    stats=summarize(rows,data)
    save(H/'summary.json',stats)
    with (H/'examples.npz').open('xb') as out:np.savez_compressed(out,**data)
    with (H/'paths.json').open('x') as out:json.dump(tracks,out,allow_nan=False,separators=(',',':'))
    with (H/'decisions.csv').open('x',newline='') as out:
        dest=csv.DictWriter(out,fieldnames=list(rows[0]));dest.writeheader();dest.writerows(rows)
    save(H/'verified.json',dict(protocol=sha(P),receipt=sha(R/'complete.json'),issued=count,
          max_error=max(errors),files={k:sha(H/k) for k in ('examples.npz','decisions.csv','summary.json','paths.json')}))


if __name__ == "__main__":
    runner.configure()
    H, R, P, weights = runner.H, runner.R, runner.P, runner.weights
    with patch.object(Env, 'step', side_effect=AssertionError('offline only')):
        verify()
