"""Geometry for the illustrated assembly. Same outlines as STEP; micro-bevels are visual only."""
from parts import *
import mapbox_earcut as ear
from shapely.geometry.polygon import orient
from functools import lru_cache
SRC=Path(__file__).parent

def mat(g,pos,explode=0,side=(0,0,0)):
    q,t=pos[g]; c,s=m.cos(t),m.sin(t);dx,dy,dz=side
    return np.array([[c,0,-s,q.real+explode*dx],[0,1,0,explode*dy],[s,0,c,q.imag+explode*dz],[0,0,0,1]],dtype='f4')

def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True).clip(1.e-9)

def rings2model(part):
    po=orient(part.poly,sign=1); profiles=[];ns=[];inner=[];scale=part.bev
    for ring in [po.exterior,*po.interiors]:
        a=np.ascontiguousarray(ring.coords[:-1],float);v=unit(np.roll(a,-1,0)-a)
        n=np.column_stack((v[:,1],-v[:,0]));n1=np.roll(n,1,0);bis=unit(n+n1);cos=(n*bis).sum(-1,keepdims=True)
        inset=a-bis*scale/cos.clip(.56);inner.append(inset);profiles.append(a);ns.append((n,n1,bis,cos))
    tr=[]
    def xyz(xyz2,scalar):
        vec=np.column_stack([xyz2,np.full(len(xyz2),scalar)])
        return vec if part.plane=='top' else vec[:,[0,2,1]]
    def vert(x,h,n,z):return np.column_stack([xyz(x,h),xyz(n,z)])
    def quad(a,b,c,d):tr.extend((np.stack((a,b,c),1),np.stack((a,c,d),1)))
    for a,p,normal in zip(profiles,inner,ns):
        n,n1,bis,cos=normal
        smooth=np.where(cos>.96,bis,n); sm2=np.where(cos>.96,bis,n1)
        def r(x):return np.roll(x,-1,0)
        def side(h):return vert(a,h,smooth,0),r(vert(a,h,sm2,0))
        up,vp=side(part.hi-scale);lo,wo=side(part.lo+scale);quad(lo,wo,vp,up)
        if scale:
            for h,z,u,v in [(part.hi,1,up,vp),(part.lo,-1,lo,wo)]:
                # softly rounded highlights along every machined edge
                w=vert(p,h,smooth*.18,.984*z);y=r(vert(p,h,sm2*.18,.984*z))
                mid=p*.41+a*.59;hh=h-scale*z*.31
                mx=vert(mid,hh,smooth*.707,.707*z);my=r(vert(mid,hh,sm2*.707,.707*z))
                quad(w,y,my,mx);quad(mx,my,v,u)
    aa=np.vstack(inner);cum=np.cumsum([len(p) for p in inner],dtype=np.uint32);idx=ear.triangulate_float64(aa,cum).reshape(-1,3)
    for h,z in [(part.lo,-1),(part.hi,1)]:tr.append(vert(aa,h,aa*0,z)[idx]);
    return np.ascontiguousarray(np.concatenate(tr).reshape(-1,6),'f4')

@lru_cache(None)
def meshes():
    # Merge rigid pieces that also move together in the exploded view.
    blocks={};palette=['steel','graphite','silver','copper','gold','foil']
    for p in design():
        mesh=rings2model(p);k=(p.group,p.shift,p.mat=='foil',p.name.startswith('Tail_'))
        blocks.setdefault(k,[]).append(np.column_stack([mesh,np.full(len(mesh),palette.index(p.mat),'f4')]))
    return [(k,np.vstack(v)) for k,v in blocks.items()]

def view(az,el,width,aspect,focus,center=.5,persp=0.,roll=0.):
    # View/projection in millimetres. W = width at the focus plane.
    a,e,h=map(m.radians,(az,el,roll)); sa,ca=m.sin(a),m.cos(a);se,ce=m.sin(e),m.cos(e)
    f=np.array([sa*ce,-ca*ce,se]); r=np.array([ca,sa,0]);u=np.cross(f,r)
    r,u=r*m.cos(h)+u*m.sin(h),u*m.cos(h)-r*m.sin(h)
    bb=np.stack([r,u,f]);b=np.eye(4);b[:3,:3]=bb;b[:3,3]=-bb@np.array(focus)
    cp=np.diag([2/width,2*aspect/width,-.0025,1]);cp[3,2]=-persp/width;cp[1]+=cp[3]*(1-2*center)
    return (cp@b).astype('f4'),bb.astype('f4')

def project(vp,pts,w,h):
    a=np.array(pts);b=np.column_stack((a,np.ones(len(a))))@vp.T
    return ((b[:,:2]/b[:,3:4])*[.5,-.5]+.5)*[w,h]
if __name__=='__main__':print(len(meshes()),sum(len(v)//3 for k,v in meshes()))
