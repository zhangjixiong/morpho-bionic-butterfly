"""Exhaustive pair screening at 0.5 degree intervals, excluding prescribed touching only.
Y slabs are exact for front pieces. Foils & clamps are checked with conservative
covering XZ boxes, rotated with the part, per Y overlap. No rigid group is skipped.
"""
from parts import *
import shapely as sh
from itertools import combinations

def xf(poly,pose):
    q,ang=pose;c,s=m.cos(ang),m.sin(ang)
    return af.affine_transform(poly,[c,-s,s,c,q.real,q.imag])

def verify(N=720):
    P=design(); n=len(P); k=len(P);pieces=[(s.group,s.poly) for s in P]; tasks=[]; aabb=0
    for i,j in combinations(range(n),2):
        u,v=P[i],P[j]
        if u.plane==v.plane=='front':
            if min(u.hi,v.hi)-max(u.lo,v.lo)>1e-7: tasks.append((i,j,i,j))
        elif u.plane==v.plane=='top':
            if u.group==v.group:
                assert min(u.hi,v.hi)-max(u.lo,v.lo)<1e-7 or u.poly.intersection(v.poly).area<1e-8
            else:
                for w in (u,v):
                    x,_,x2,_=w.poly.bounds
                    pieces.append((w.group,box(x,w.lo,x2,w.hi)))
                tasks.append((i,j,k,k+1));k+=2
        else:
            if u.plane=='top':u,v,i,j=v,u,j,i
            _,y,_,y2=v.poly.bounds
            if min(u.hi,y2)-max(u.lo,y)<1.e-7:continue
            a=v.poly.intersection(box(-500,u.lo,500,u.hi))
            if a.area<=1e-8:continue
            if u.group==v.group:
                bounds=box(a.bounds[0],v.lo,a.bounds[2],v.hi)
                assert u.poly.intersection(bounds).area<1e-8,(u.name,v.name);continue
            if v.group=='right':assert a.bounds[0]>=15.99
            if v.group=='left':assert a.bounds[2]<=-15.99
            # all top items lie within this single larger oriented envelope on each side
            key='R' if v.group=='right' else 'L'
            if key=='R':x1,x2=16,138
            else:x1,x2=-138,-16
            env=box(x1,1.6,x2,3.83);pieces.append((v.group,env));tasks.append((i,j,i,k));k+=1
    # vectorize repeated poses using a transform per rigid body
    groups={g:np.array([k for k,(n,p) in enumerate(pieces) if n==g]) for g,p in pieces}
    polys=np.array([p for g,p in pieces]);world=polys.copy(); problems={}; gpair=tuple(i for i,p in enumerate(P) if p.name.startswith('Gear'))
    checks=0; gap=1000.; gap_at=0.; changed=[j for j in tasks if P[j[0]].group!=P[j[1]].group]
    for l in range(N+1):
        pos=poses(l*m.tau/N)
        for g,ids in groups.items():
            if g=='static':continue
            q,ang=pos[g];c,s=m.cos(ang),m.sin(ang)
            world[ids]=sh.transform(polys[ids],lambda p:p@np.array([[c,s],[-s,c]])+[q.real,q.imag])
        curr=tasks if l==0 else changed
        vv=np.array(curr); a,b=vv[:,2],vv[:,3]; bb=sh.bounds(world)
        test=(np.minimum(bb[a,2:],bb[b,2:])-np.maximum(bb[a,:2],bb[b,:2])>1e-6).all(axis=1)
        vi=vv[test]; uu=world[vi[:,2]];vvv=world[vi[:,3]]; checks+=len(vi)
        for i,j,x,y in vi[sh.intersects(uu,vvv)]:
            over=world[x].intersection(world[y]).area
            if over>1e-6:
                key=P[i].name+' x '+P[j].name
                if key not in problems or problems[key][0]<over: problems[key]=(over,l*360/N)
        z1,z2=gpair;gap0=world[z1].distance(world[z2]);
        if gap0<gap:gap,gap_at=gap0,l*360/N
    ans=dict(parts=n,unfiltered_pairs=n*(n-1)//2,samples=N+1,phase_step_deg=360/N,narrow_phase_pairs=checks,gear_min_gap_mm=gap,gear_min_phase_deg=gap_at,interference_candidates=problems,tol_area_mm2=1e-6)
    print(json.dumps(ans,indent=2));
    if N>=720:(OUT/'interference.json').write_text(json.dumps(ans,indent=2))
    assert not problems
if __name__=='__main__':verify()
