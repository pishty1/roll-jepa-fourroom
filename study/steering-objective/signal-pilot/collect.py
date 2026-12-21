"""Public runner using the frozen case manifest and separately supplied weights."""
from pathlib import Path
from unittest.mock import patch
import argparse, sys, time, traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "fourroom"))
from runtime import *

if not __debug__:
    raise RuntimeError("Verification requires Python assertions")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path, help="Separate run directory outside this repository")
parser.add_argument("weights", type=Path, help="Folder with seed-8.pt, seed-9.pt and seed-10.pt")


def configure():
    global H, R, P, weights
    args = parser.parse_args()
    H = args.output.resolve()
    if H.is_relative_to(ROOT):
        parser.error("Use an output directory outside the release checkout")
    R, P, weights = H / "run-001", H / "protocol.json", args.weights.resolve()
    torch.set_num_threads(3)


def design():
    return manifest(HERE, weights, 37800)


def preflight(p):
    for c in p['panel']:
        env,goal=setup(c)
        nav=Navigator(env.render(),goal)
        assert any(abs(v) in (12,15,21,24,27) for v in c['offsets'].values())
        expected=[(112,x) if k in ('top','bottom') else (x,112) for k,x in positions(c).items() if k!=c['closed']]
        assert sorted(set(tuple(v[0]) for v in nav.edges.values()))==sorted(expected)
        copy_env,copy_nav=copy.deepcopy((env,nav))
        assert np.array_equal(env.render(),copy_env.render()) and np.array_equal(nav.target,copy_nav.target)
        assert env._distractor_controller is not copy_env._distractor_controller
    print('20 fresh training layouts, zero steps')

def identify(c,i):return f"{c['id']}-{i}"

def rollout(env,nav,net,route,which,start,fp,p,count,forks):
    t=start;blocks=[];blue=[];term=False
    while t<210 and not term:
        img=env.render().copy()
        raw=predict(net,img,encode(net,nav.target))
        pushed,_,note=decide(img,nav.target,raw,memory=False)
        stage=len(nav.events)-1
        if which=='B' and note['used'] and t<180 and stage not in forks and len(forks)<2:
            forks[stage]=(t,*copy.deepcopy((env,nav)))
        plan=raw if which!='B' and t==start else pushed
        block=dict(start=t,stage=stage,frame=digest(img),target=digest(nav.target),note=note)
        for action in plan[:min(9,210-t)]:
            assert count<p['max_commands']
            count+=1
            tag=[count,route,which,t+1,stage]
            journal(fp,['ISSUED',*tag,action.tolist()])
            _,_,term,trunc,_=env.step(action)
            journal(fp,['COMPLETED',*tag,env.agent_position.tolist(),bool(term),bool(trunc)])
            assert not trunc
            blue.append(env.distractor_positions[0].tolist())
            t+=1
            if nav.observe(env.render()) or term:break
        blocks.append(block|dict(end=t))
    return count,dict(start=start,end=t,hit=t if term else None,blocks=blocks,blue=blue,events=nav.events)

@torch.inference_mode()
def run(p):
    R.mkdir()
    ledger=R/'commands.jsonl';count=0;paired=0
    try:
        models={i:load(weights,i) for i in p['seeds']}
        fp={str(i):fingerprint(m) for i,m in models.items()}
        save(R/'start.json',dict(protocol=sha(P),start=time.time(),weights=fp))
        with ledger.open('x') as out:
            for c in p['panel']:
                for i,m in models.items():
                    name=identify(c,i)
                    env,goal=setup(c)
                    nav=Navigator(env.render(),goal)
                    forks={};rec={}
                    count,b=rollout(env,nav,m,name,'B',0,out,p,count,forks)
                    rec['B']=b
                    for j,(t,env_a,nav_a) in enumerate(forks.values()):
                        arm=f'A{j}'
                        count,a=rollout(env_a,nav_a,m,name,arm,t,out,p,count,None)
                        ref=next(z for z in b['blocks'] if z['start']==t)
                        assert all(a['blocks'][0][k]==ref[k] for k in ('note','frame','target','stage'))
                        overlap=min(b['end'],a['end'])-t
                        assert b['blue'][t:t+overlap]==a['blue'][:overlap]
                        rec[arm]=a;paired+=1
                    save(R/(name+'.json'),rec)
                print(c['id'],paired,'pairs',count,'commands',time.strftime('%H:%M:%S'))
        assert fp=={str(i):fingerprint(m) for i,m in models.items()} and p==design()
        save(R/'complete.json',dict(protocol=sha(P),issued=count,pairs=paired,finish=time.time(),
                                  files={f.name:sha(f) for f in R.iterdir()}))
    except BaseException:
        save(R/'failure.json',dict(error=traceback.format_exc(),issued=sum(line.startswith('["ISSUED"') for line in ledger.open()) if ledger.exists() else 0))
        raise

if __name__ == "__main__":
    configure()
    H.mkdir(parents=True, exist_ok=False)
    p = design()
    with patch.object(Env, 'step', side_effect=AssertionError('no commands')):
        preflight(p)
    save(P, p)
    run(p)
