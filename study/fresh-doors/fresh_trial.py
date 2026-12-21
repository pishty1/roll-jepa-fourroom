"""Public runner using the frozen case manifest and separately supplied weights."""
from pathlib import Path
from unittest.mock import patch
import argparse, sys, time, traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "fourroom"))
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
    return manifest(HERE, weights, 50400)


def preflight(p):
    for c in p['panel']:
        env,goal=setup(c)
        nav=Navigator(env.render(),goal)
        wall,gap=env._wall_and_door_masks()
        expected=[]
        for k,center in positions(c).items():
            axis=int(k in ('left','right'))
            if k!=c['closed']:
                assert abs(c['offsets'][k]) in (13,16,18,19,22,26)
                expected.append((center,112) if axis else (112,center))
            for pos in (center,ORIGIN[k],center-16,center+16,center-19,center+19):
                xy=[112,112];xy[1-axis]=pos
                want=k!=c['closed'] and abs(pos-center)<=16
                assert bool(gap[xy[1],xy[0]])==want
                if pos==ORIGIN[k]:assert want==(k!=c['closed'] and c['panel']=='inside')
                for sign in [-1,1]:
                    before=torch.tensor(xy,dtype=torch.float32);before[axis]+=9*sign
                    after=before.clone();after[axis]-=2.5*sign
                    q=env._apply_collisions(before,after)
                    assert bool(q[axis]==after[axis])==want
        assert sorted(set(tuple(v[0]) for v in nav.edges.values()))==sorted(expected)
    print('40 new layouts checked. No steps or model calls.')

def key(c,i,arm):return f"{c['id']}-{i}-{arm}"
def order(p,j,i):return p['arms'][::1 if (j+i)%2==0 else -1]

@torch.inference_mode()
def episode(c,i,m,arm,p,f,count):
    env,goal=setup(c)
    frame=env.render().copy()
    initial=[digest(frame),digest(goal)]
    nav=Navigator(frame,goal)
    z=encode(m,nav.target)
    t=0;blocks=[];blue=[];switches=[0]
    while t<p['moves']:
        raw=predict(m,frame,z)
        if arm=='steer':
            plan,state,note=decide(frame,nav.target,raw,memory=False)
            assert state is None
        else:plan,note=raw,None
        block=dict(start=t,frame=digest(frame),target=digest(nav.target),note=note)
        for a in plan[:min(9,p['moves']-t)]:
            assert count<p['max_commands']
            count+=1
            tag=[count,c['id'],i,arm,t+1,len(switches)-1]
            journal(f,['ISSUED',*tag,a.tolist()])
            _,_,term,trunc,_=env.step(a)
            journal(f,['COMPLETED',*tag,env.agent_position.tolist(),bool(term),bool(trunc)])
            assert not trunc and env.target_position.tolist()==c['goal']
            blue.append(env.distractor_positions[0].tolist())
            frame=env.render().copy();t+=1
            if nav.observe(frame):
                switches.append(t)
                z=encode(m,nav.target)
                break
        blocks.append(block|dict(end=t))
    save(R/(key(c,i,arm)+'.json'),dict(initial=initial,blue=blue,blocks=blocks,switches=switches,events=nav.events))
    return count,(initial,blue)

def run(p):
    R.mkdir()
    ledger=R/'commands.jsonl';count=0
    try:
        models={i:load(weights,i) for i in p['seeds']}
        fp={str(i):fingerprint(m) for i,m in models.items()}
        save(R/'start.json',dict(protocol=sha(P),start=time.time(),weights=fp))
        with ledger.open('x') as f:
            for j,c in enumerate(p['panel']):
                ref=None
                for i,m in models.items():
                    for arm in order(p,j,i):
                        count,match=episode(c,i,m,arm,p,f,count)
                        if ref is None:ref=match
                        assert ref==match
                print(c['id'],count,time.strftime('%H:%M:%S'))
        assert count==p['max_commands'] and fp=={str(i):fingerprint(m) for i,m in models.items()}
        assert p==design()
        save(R/'complete.json',dict(protocol=sha(P),finish=time.time(),issued=count,files={f.name:sha(f) for f in R.iterdir()}))
    except BaseException:
        save(R/'failure.json',dict(error=traceback.format_exc(),issued=sum(l.startswith('["ISSUED"') for l in ledger.open()) if ledger.exists() else 0))
        raise


if __name__ == "__main__":
    configure()
    H.mkdir(parents=True, exist_ok=False)
    p = design()
    with patch.object(Env, 'step', side_effect=AssertionError('no commands')):
        preflight(p)
    save(P, p)
    run(p)
