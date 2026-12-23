"""Manufacturing-independent, faceted solid concept. Shared 2D outlines for STEP and rendering.
Every record is a rigid extrusion: front = xz plane, thickness along Y; top = xy along Z.
"""
from kin import *
from shapely.geometry import Point,Polygon,LineString,box
from shapely import affinity as af
from dataclasses import dataclass
import numpy as np

def circ(x,z,r,n=12):return Point(x,z).buffer(r,quad_segs=n)
def seg(a,b,r):return LineString([a,b]).buffer(r,quad_segs=10)
def roundbox(x,z,w,h,r):return box(x+r,z+r,w-r,h-r).buffer(r,quad_segs=5)
def gear(off):
    rp=Z*MOD/2; rb=rp*m.cos(PA); root=rp-1.25*MOD; add=rp+MOD
    def half(r):
        a=m.acos(rb/r); return (m.pi*.5*MOD-THIN)/(2*rp)+m.tan(PA)-PA-m.tan(a)+a
    pp=[]
    for j in range(Z):
        phi=off+j*m.tau/Z
        def xy(r,a):return (r*m.cos(phi+a),r*m.sin(phi+a))
        pp.extend([xy(root,-m.pi/Z),xy(root,-half(rb))]); pp.extend(xy(r,-half(r)) for r in np.linspace(rb,add,7))
        pp.append(xy(add,0)); pp.extend(xy(r,half(r)) for r in np.linspace(add,rb,7)); pp.append(xy(root,half(rb)))
    poly=Polygon(pp).difference(circ(0,0,2.4))
    for i in range(6):
        ang=off+m.pi*i/3; slot=roundbox(5.3,-2.45,10.45,2.45,1.8)
        poly=poly.difference(af.rotate(slot,ang,origin=(0,0),use_radians=True))
    return poly

# Chained cubic Bezier outline of the fore- and hind-lobes; not traced from source photos.
EDGE=[(16,-4), (32,-24),(71,-77),(118,-86), (128,-88),(137,-87),(137,-77),
 (137,-61),(132,-43),(125,-37),(125,-30),(119,-22),(112,-20),
 (113,-14),(106,-7),(99,-6),(97,1),(88,4),(77,7),
 (93,11),(99,18),(98,30),(97,41),(91,49),(84,53),
 (84,61),(79,68),(70,69),(68,75),(61,80),(54,78),
 (50,75),(47,85),(44,87),(38,90),(41,77),(39,74),
 (27,73),(20,42),(16,8),(16,4),(16,1),(16,-4)]
def bez(p,n=10):
    a=np.array(p,float);t=np.linspace(0,1,n,endpoint=False)[:,None];s=1-t
    return np.vstack([s**3*a[i]+3*t*s*s*a[i+1]+3*t*t*s*a[i+2]+t**3*a[i+3] for i in range(0,len(p)-3,3)]+[a[-1:]])
@dataclass
class Part:
    name:str; group:str; plane:str; poly:object; lo:float; hi:float; mat:str; bev:float; shift:tuple

def design():
    parts=[]
    def add(name,group,p,y0,y1,mat,bev=.10,shift=(0,0,0),plane='front'):
        assert p.is_valid and p.geom_type=='Polygon' and y0<y1, name
        parts.append(Part(name,group,plane,p,y0,y1,mat,bev,shift))
    def ring(name,group,x,z,r,bore,y0,y1,mat,shift=(0,0,0),bev=.10):
        p=circ(x,z,r)
        if bore:p=p-circ(x,z,bore)
        add(name,group,p,y0,y1,mat,bev,shift)
    def link(l,r0,r1,shank,b0,b1):
        return (circ(0,0,r0)|circ(l,0,r1)|seg((0,0),(l,0),shank))-circ(0,0,b0)-circ(l,0,b1)
    # Fixed bearings in two planes, front towards -Y. Clearances are schematic.
    cross=seg((-13,0),(13,0),5.5)-circ(-13,0,2.55)-circ(13,0,2.55)
    tri=(seg((-13,0),(13,0),5.5) | seg((-13,-24),(-13,-4.2),4.3) | seg((-12,-23),(10,-4.9),3.1) | circ(-13,-24,5.15))-circ(-13,-24,1.97)-circ(-13,0,2.55)-circ(13,0,2.55)
    add('01_Bridge','static',tri,-16.8,-13.3,'steel',.32,(0,-8,-10))
    add('02_Aft_bridge','static',cross,13.3,16.8,'steel',.32,(0,24,0))
    add('03_Core','static',roundbox(-5,-4.8,5,5.2,2.2),-13.3,13.3,'graphite',.42)
    add('04_Dorsal','static',roundbox(-3.65,5.2,3.65,6.4,.5),-10,11,'silver',.16)
    add('05_Ridge','static',roundbox(-.85,6.4,.85,6.85,.2),-9,10,'gold',.06)
    ring('06_Thorax','static',0,0,4.9,0,16.8,21,'graphite')
    for i,r in enumerate([4.65,4.5,4.22,3.85,3.47,2.98,2.48,1.91,1.25]):
        ring(f'Tail_{i:02}_a','static',0,0,r,0,21+i*5,25+i*5,'steel' if i%2==0 else 'graphite',bev=.35)
        ring(f'Tail_{i:02}_b','static',0,0,r-.35,0,25+i*5,26+i*5,'gold')
    ring('07_Input_axis','crank',0,0,1.8,0,-29.6,-12,'steel',(-12,-24,-11))
    ring('08_Input_collar','crank',0,0,3.5,1.84,-25.6,-17.1,'gold',(-12,-17,-11))
    add('09_Crank','crank',link(R,3.75,3.05,2.25,1.83,1.55),-29,-26.1,'gold',.26,(-12,-28,-11))
    add('10_Rocker','rocker',link(H,4,3,2.35,2.4,1.55),-29,-26.1,'copper',.24,(12,-28,-7))
    rod=link(L,3.65,3.65,2.44,1.55,1.55)-seg((6,0),(L-6,0),.89)
    add('11_Link','rod',rod,-34,-31,'silver',.22,(0,-48,-14))
    for i,g in enumerate(('pinB','pinC')):
        shift=((i*2-1)*6,-57,-17)
        ring(g+'_axle',g,0,0,1.49,0,-34.2,-26.1,'steel',shift)
        ring(g+'_cap',g,0,0,2.58,0,-35,-34.2,'gold',shift,.16)
        ring(g+'_socket',g,0,0,1.5,0,-35.4,-35,'graphite',shift)
        ring(g+'_washer',g,0,0,2.75,1.55,-30.85,-29.15,'gold',shift)
    for side,g in [(1,'right'),(-1,'left')]:
        s=(side*8,0,12); k=(side*14,-18,6);w=(side*40,6,24)
        ring(g+'_shaft',g,0,0,2.35,0,-29.45 if side==1 else -25.1,19,'steel',s)
        ring(g+'_end',g,0,0,3.7,2.4,17.05,18.95,'gold',s)
        ring(g+'_hub',g,0,0,4.42 if side==1 else 3.95,2.39,-24.95,-23.2,'steel',k)
        ring(g+'_boss',g,0,0,3.6,2.39,-18.8,-17.05,'steel',k)
        add('Gear_26T_'+g,g,gear(0 if side==1 else m.pi/Z),-23,-19,'gold',.057,k)
        for j,(lo,hi) in enumerate([(-13,-5.2),(5.2,13)]):
            ring(g+f'_sleeve{j}',g,0,0,3.5,2.39,lo,hi,'graphite',s,.24)
            ring(g+f'_band{j}',g,0,0,3.96,3.55,lo+.7,lo+1.95,'gold',s)
        clamp=(circ(0,0,4.5)|box(0,-1.6,22,1.6))-circ(0,0,2.4)
        if side==-1:clamp=af.scale(clamp,-1,1,origin=(0,0))
        add('Yoke_'+g,g,clamp,-5,5,'silver',.19,s)
        poly=Polygon(bez(EDGE,10)*[side,1]).simplify(.018,preserve_topology=True)
        add('Foil_'+g,g,poly,1.60,2.05,'foil',0,w,'top')
        add('Retainer_'+g,g,roundbox(min(16.25*side,21.8*side),-3.55,max(16.25*side,21.8*side),4.55,.78),2.05,3.25,'gold',.20,(side*33,0,31),'top')
        for j,y in enumerate([-1.35,2.4]):
            add(g+f'_stud{j}',g,circ(19*side,y,1.12,6),3.25,3.83,'graphite',.085,(side*33,0,36),'top')
    return parts

if __name__=='__main__':
    p=design();print(len(p),'solids',sum(len(s.poly.exterior.coords) for s in p),'edge segments');print([v.name for v in p if v.poly.minimum_clearance<1.e-5])

