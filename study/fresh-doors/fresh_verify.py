"""Reconstruct both arms without environment steps."""
import fresh_trial as runner
from fresh_trial import *
import csv

def grade(c,xy,clipped,term):
    pos=xy.astype(float)
    distance=np.linalg.norm(pos-c['goal'],axis=1)
    near=distance<16
    np.testing.assert_array_equal(near[1:],term)
    dest=c['rooms'].split('-')[-1]
    inside=(np.abs(pos-112)>8.5).all(1)&((pos>112)==[dest[1]=='E',dest[0]=='S']).all(1)
    def first(mask):return int(np.argmax(mask)) if mask.any() else None
    hit=first(near);end=hit or 210
    return dict(hit=hit,strict=first(near&inside),entered=first(inside),closest=float(distance.min()),
                contacts=int(clipped[:end].sum()),travel=float(np.linalg.norm(np.diff(pos[:end+1],axis=0),axis=1).sum()))

def rebuild(c,i,arm,net,f,count):
    data=read(R/(key(c,i,arm)+'.json'))
    env,goal=setup(c);frame=env.render().copy()
    assert data['initial']==[digest(frame),digest(goal)] and len(data['blue'])==210
    cmd=[];obs=[c['start']];flags=[];stages=[]
    for t in range(1,211):
        a=json.loads(next(f));b=json.loads(next(f));count+=1
        assert a[:6]==['ISSUED',count,c['id'],i,arm,t]
        assert b[0]=='COMPLETED' and a[1:7]==b[1:7] and not b[-1]
        cmd.append(a[7]);stages.append(a[6]);obs.append(b[7]);flags.append(b[8])
    xy,clipped=replay(c,cmd)
    np.testing.assert_array_equal(xy,obs)
    score=grade(c,xy,clipped,flags)
    nav=Navigator(frame,goal)
    z=encode(net,nav.target)
    switches=[0];active=[];idx=0;err=0.;end=0
    for t in range(211):
        switch=False
        if t:
            env._set_distractor_positions([data['blue'][t-1]])
            frame=env._render_frame(agent_pos=torch.tensor(obs[t],dtype=torch.float32)).permute(1,2,0).numpy()
            switch=nav.observe(frame)
            if switch:
                switches.append(t);z=encode(net,nav.target)
        if t==210:break
        if switch or t==end:
            if idx:assert data['blocks'][idx-1]['end']==t
            b=data['blocks'][idx];idx+=1
            assert b['start']==t and b['frame']==digest(frame) and b['target']==digest(nav.target)
            plan=predict(net,frame,z)
            note=None
            if arm=='steer':
                plan,_,note=decide(frame,nav.target,plan,memory=False)
                if note['used']:active.append([t,b['end'],note['axis'],note['bias'],note['target']])
            assert note==b['note']
            start=t;end=t+9
        assert stages[t]==len(switches)-1
        err=max(err,float(np.abs(plan[t-start]-cmd[t]).max()))
    assert err<.00005 and idx==len(data['blocks']) and data['blocks'][-1]['end']==210
    assert switches==data['switches'] and json.loads(json.dumps(nav.events))==data['events']
    return count,dict(xy=obs,cmd=cmd,error=err,active=active,switches=switches,score=score), (data['initial'],data['blue'])

def paired(c,i,d):
    a,b=d['auto'],d['steer']
    cut=b['active'][0][0] if b['active'] else 210
    np.testing.assert_array_equal(a['cmd'][:cut],b['cmd'][:cut])
    np.testing.assert_array_equal(a['xy'][:cut+1],b['xy'][:cut+1])
    uses=[evt for evt in b['active'] if evt[0]<(b['score']['hit'] or 210)]
    row=dict(id=c['id'],seed=i,panel=c['panel'],doors=c['doors'],rooms=c['rooms'],closed=c['closed'] or 'open',
            first=uses[0][0] if uses else None,uses=len(uses),command_error=max(a['error'],b['error']))
    for name,v in [('old',a),('new',b)]:row.update({name+'_'+k:x for k,x in v['score'].items()})
    return row,dict(original=a['xy'],steered=b['xy'],active=uses,old_switches=a['switches'],new_switches=b['switches'])

def interval(rows):
    rng=np.random.default_rng(2026122102)
    reps=np.zeros(20000)
    for band in ['inside','blocked']:
        for n in [1,2,3]:
            by_id={}
            for r in rows:
                if r['panel']==band and r['doors']==n:
                    by_id.setdefault(r['id'],[]).append(int(bool(r['new_hit']))-int(bool(r['old_hit'])))
            assert all(len(v)==3 for v in by_id.values())
            values=[sum(v) for v in by_id.values()]
            assert len(values)==(8 if n==3 else 6)
            reps+=rng.choice(values,size=(20000,len(values))).sum(axis=1)
    return np.percentile(reps/len(rows)*100,[2.5,97.5]).tolist()

@torch.inference_mode()
def verify():
    p=read(P);receipt=read(R/'complete.json');initial=read(R/'start.json')
    assert p==design() and sha(P)==receipt['protocol']==initial['protocol']
    assert receipt['issued']==p['max_commands']==50400
    for f,h in receipt['files'].items():assert sha(R/f)==h
    models={i:load(weights,i) for i in p['seeds']}
    assert initial['weights']=={str(i):fingerprint(m) for i,m in models.items()}
    rows=[];tracks={};count=0
    with (R/'commands.jsonl').open() as f:
        for j,c in enumerate(p['panel']):
            ref=None
            for i,m in models.items():
                rec={}
                for arm in order(p,j,i):
                    count,rec[arm],match=rebuild(c,i,arm,m,f,count)
                    if ref is None:ref=match
                    assert ref==match
                row,track=paired(c,i,rec)
                rows.append(row);tracks[c['id']+'-'+str(i)]=track
            print(c['id'],count,time.strftime('%H:%M:%S'))
        assert f.read()==''
    assert initial['weights']=={str(i):fingerprint(m) for i,m in models.items()}
    assert count==50400 and len(rows)==len(tracks)==120
    bounds=interval(rows)
    with (H/'scores.csv').open('x') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
    with (H/'paths.json').open('x') as f:json.dump(tracks,f,separators=(',',':'),allow_nan=False)
    save(H/'verified.json',dict(protocol=sha(P),receipt=sha(R/'complete.json'),issued=count,
        max_error=max(r['command_error'] for r in rows),interval_pp=bounds,scores=sha(H/'scores.csv'),paths=sha(H/'paths.json')))

if __name__ == "__main__":
    runner.configure()
    H, R, P, weights = runner.H, runner.R, runner.P, runner.weights
    with patch.object(Env, 'step', side_effect=AssertionError('offline only')):
        verify()
