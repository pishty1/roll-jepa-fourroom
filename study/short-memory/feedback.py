"""No experiment ID, simulator state or route data enters this module."""
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'r0309/autonomous'))
from navigator import locate

def decide(camera,goal,plan,previous=None,*,memory):
    here=locate(camera)[0]
    delta=locate(goal)[0]-here
    request=plan.astype(float).sum(axis=0)*2.5
    axis=int(np.argmax(np.abs(request)))
    lateral=1-axis
    direction=1 if request[axis]>=0 else -1
    ray=np.tile(np.rint(here).astype(int),(7,1))
    ray[:,axis]+=direction*np.arange(5,12)
    dark=int((camera[ray[:,1],ray[:,0]].max(1)<100).sum())
    candidate=bool(abs(request[axis])>=9 and direction*delta[axis]>0 and dark>=3 and abs(delta[lateral])>=2.5)
    wanted=observed=shortfall=None
    blocked=False
    if memory and previous is not None:
        pos,expected=previous
        wanted=float(direction*expected[axis])
        observed=float(direction*(here[axis]-pos[axis]))
        shortfall=wanted-observed
        blocked=bool(wanted>=9 and observed<=2.5 and shortfall>=9)
    use=bool(candidate and (not memory or blocked))
    bias=float(np.clip(delta[lateral]/22.5,-.5,.5)) if use else 0.
    action=plan.copy()
    if use:action[:,lateral]=np.clip(action[:,lateral]+np.float32(bias),-1,1)
    state=(here,action.astype(float).sum(0)*2.5) if memory else None
    note=dict(pos=here.tolist(),target=(here+delta).tolist(),axis=axis,sign=direction,dark=dark,
              wanted=wanted,observed=observed,shortfall=shortfall,blocked=blocked,candidate=candidate,used=use,bias=bias)
    return action,state,note
