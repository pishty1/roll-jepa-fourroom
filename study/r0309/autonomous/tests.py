"""Synthetic pixel fixtures, no model, simulator, archived trajectory or scoring input."""
from navigator import *
def paint(pos,shut=None,scale=1.):
    n=224
    y,x=np.indices((n,n))
    v=abs(x-112)<=5;h=abs(y-112)<=5
    for c in (56,168):
        if shut!=(112,c):v&=abs(y-c)>16
        if shut!=(c,112):h&=abs(x-c)>16
    base=np.repeat((255*(~(v|h)))[:,:,None],3,axis=2)
    a=np.exp(-((x-pos[0])**2+(y-pos[1])**2)/(2*3.5**2));a/=a.max()
    return (base*(1-a[:,:,None])+np.array([255,0,0])*a[:,:,None]).astype('uint8')
def test():
    corners=[(56,56),(168,56),(168,168),(56,168)]
    doors=[(112,56),(168,112),(112,168),(56,112)]
    n=0
    for cut in range(5):
        f=lambda pt:paint(pt,doors[cut] if cut<4 else None)
        for a in range(4):
            for b in range(4):
                m=Navigator(f(corners[a]),f(corners[b]))
                assert m.radius==3.5
                used=[]
                while m.active is not None:
                    assert len(used)<3
                    k=doors.index(tuple(m.events[-1]['opening']))
                    assert k!=cut and k not in used
                    used.append(k)
                    pt=np.array(doors[k])
                    direct=(m.aim-pt)/24
                    assert not m.observe(f(pt+8*direct))
                    assert not m.observe(f(pt-8*direct))
                    assert m.observe(f(pt+9*direct))
                assert np.array_equal(m.target,f(corners[b]))
                order=[(cut+j+1)%4 for j in range(4)]
                want=abs(order.index(a)-order.index(b)) if cut<4 else min(abs(a-b),4-abs(a-b))
                assert len(used)==want
                n+=1
    print(n,'synthetic start / target / wall cases passed')
if __name__=='__main__':test()
