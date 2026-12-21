"""FourRoom high-level controller. Its only observations are two RGB arrays."""
from collections import deque
import numpy as np

def runs(mask):
    edges=np.flatnonzero(np.diff(np.r_[False,mask,False].astype(int)))
    return [(int(a),int(b-1)) for a,b in edges.reshape(-1,2)]

def locate(img):
    # Estimate dot center from the red peak and curvature from the local halo.
    red=img[:,:,0].astype(float)-img[:,:,2]
    y,x=np.unravel_index(red.argmax(),red.shape)
    assert red[y,x]>220
    v=red[y-4:y+5,x-4:x+5]
    j,i=np.indices(v.shape)-4
    valid=v>70
    i=i[valid];j=j[valid]
    A=np.stack([np.ones(len(i)),i,j,i*i+j*j],axis=1)
    _,dx,dy,q=np.linalg.lstsq(A,np.log(v[valid]),rcond=None)[0]
    # An overlapping distractor can corrupt the halo. Keep the observed peak then.
    if q>=0 or max(abs(dx),abs(dy))>2*abs(q):
        return np.array([x,y],float),None
    return np.array([x,y])-np.array([dx,dy])/(2*q),float(np.sqrt(-.5/q))

def parse(first,goal):
    # Two orthogonal interior dividers. Ignore the outer border when finding them.
    black=np.minimum(first.max(2),goal.max(2))<100
    bands=[]
    for axis in (0,1):
        frac=black.mean(axis=axis)
        n=len(frac)
        candidates=[(a,b) for a,b in runs(frac>.5) if n/4<a and b<3*n/4]
        bands.append(max(candidates,key=lambda ab:ab[1]-ab[0]))
    center=np.mean(bands,axis=1)
    edges={}
    for axis,(lo,hi) in enumerate(bands):
        slab=black[:,lo:hi+1] if axis==0 else black[lo:hi+1,:]
        openings=runs(slab.mean(axis=1-axis)<.5)
        for a,b in openings:
            if b-a<hi-lo:continue
            mid=center.copy()
            mid[1-axis]=(a+b)/2
            side=int(mid[1-axis]>center[1-axis])
            u=[side,side];u[axis]=0
            v=u.copy();v[axis]=1
            edges[tuple(u),tuple(v)]=(mid,(b-a)/2)
            edges[tuple(v),tuple(u)]=(mid,(b-a)/2)
    return np.array(bands),center,edges

def next_room(edges,source,destination):
    todo=deque([[source]])
    seen={source}
    while todo:
        chain=todo.popleft()
        if chain[-1]==destination:return chain[1] if len(chain)>1 else None
        for a,b in sorted(edges):
            if a==chain[-1] and b not in seen:
                seen.add(b);todo.append(chain+[b])
    raise ValueError('No visible route')

class Navigator:
    def __init__(self,first,goal):
        self.real=goal.copy()
        self.bands,self.center,self.edges=parse(first,goal)
        loc,r=locate(goal)
        self.destination=self.room(loc)
        self.radius=round(r*2)/2
        self.blank=goal.copy()
        # Replace the goal's red halo with static wall/floor pixels from the two views.
        y,x=np.indices(goal.shape[:2],dtype='f')
        self.grid=(x,y)
        halo=(x-loc[0])**2+(y-loc[1])**2<=(6.5*self.radius)**2
        mask=(first.max(2)>127)
        self.blank[halo]=np.where(mask[halo,None],255,0)
        self.active=None
        self.aim=None
        self.target=self.real
        self.events=[]
        self.observe(first)
    def room(self,pos):return tuple(map(int,pos>self.center))
    def inside(self,pos,room):
        return all(pos[j]>self.bands[j,1]+self.radius if bit else pos[j]<self.bands[j,0]-self.radius
                   for j,bit in enumerate(room))
    def draw(self,xy):
        x,y=self.grid
        alpha=np.exp(-((x-xy[0])**2+(y-xy[1])**2)/(2*self.radius**2))
        alpha=(alpha/alpha.max()).astype('f')[:,:,None]
        return (self.blank.astype('f')*(1-alpha)+np.array([255,0,0],dtype='f')*alpha).astype('uint8')
    def observe(self,img):
        pos,_=locate(img)
        room=self.room(pos)
        if self.active is not None:
            if not self.inside(pos,self.active):return False
        elif self.events and (room==self.destination or not self.inside(pos,room)):
            return False
        self.active=next_room(self.edges,room,self.destination)
        self.aim=None
        self.target=self.real
        gap=None
        if self.active is not None:
            mid,half=self.edges[room,self.active]
            gap=mid.tolist()
            self.aim=mid+1.5*half*(np.array(self.active)-room)
            self.target=self.draw(self.aim)
        self.events.append(dict(source=room,selected=self.active,opening=gap,estimate=pos.tolist(),
                                aim=None if self.aim is None else self.aim.tolist()))
        return True
