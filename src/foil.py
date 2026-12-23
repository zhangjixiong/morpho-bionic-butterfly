"""Generated enamel foil artwork. +Y points to tail. No third-party textures."""
from parts import *
from PIL import Image,ImageDraw,ImageFilter
import random
random.seed(41)
S=12; W=144*S; Ht=180*S
src=Path(__file__).parent

def paint():
    ink='#081b32'; bron='#c58539'; warm='#ffe6a2'; blue='#b4faff'; navy='#0a233e'
    def pt(p):return (int(p[0]*S+.5),int((p[1]+90)*S+.5))
    def line(d,a,c,width):d.line([pt(q) for q in a],fill=c,width=max(1,round(width*S)),joint='curve')
    def curve(d,a,c,w):line(d,bez(a,48),c,w)
    def dot(d,a,r,c):
        x,y=pt(a);r*=S;d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    def ellipse(d,p,rx,ry,c):x,y=pt(p);d.ellipse((x-S*rx,y-S*ry,x+S*rx,y+S*ry),fill=c)
    v,u=np.mgrid[-90:90:1j*Ht,0:144:1j*W].astype('f4');r=np.hypot(v+1,u-13);phi=np.arctan2(v+1,u-13)
    rng=np.random.default_rng(898)
    a=np.clip(.5+.33*np.sin(.073*r-.13*v)+.11*np.cos(.12*u+.55*phi)+.085*np.sin(27*phi)+rng.normal(0,.036,r.shape).astype('f4'),0,1)
    hf=(.019*np.sin(r*4.2+.07*v)+.013*np.sin(v*8+u*2.7)+.08*np.sin(255*phi)*np.cos(.059*r))
    def layer(k):return np.clip(k+hf*100,0,255)
    rgb=np.stack([layer(5+28*a+35*np.maximum(0,(v-20)/60)),layer(78+140*a+.28*v),layer(165+70*a-.48*v)],-1)
    sw=(.75+.25*np.cos(.12*r+1.9*phi))*(.68+.32*np.sin(5+2*phi+.06*r)**2)
    rgb=rgb*(.83+.37*sw[:,:,None]);im=Image.fromarray(np.clip(rgb,0,255).astype('u1')).convert('RGBA');d=ImageDraw.Draw(im,'RGBA')
    outer=bez(EDGE,32);outline=LineString(outer);outer_poly=Polygon(outer)
    for dist,wid,clr in [(0,13.4,ink),(0,2.6,bron),(0,.95,warm),(6.7,.38,bron),(7.15,.14,warm),(10,.25,navy)]:
        p=outer_poly.buffer(-dist);regions=p.geoms if hasattr(p,'geoms') else [p]
        for reg in regions:line(d,reg.exterior.coords,clr,wid)
    # A fan of curved primary spars, with shorter secondary veins.
    spars=[[(17,1),(36,-24),(87,-70),(131,-83)],[(17,0),(47,-18),(93,-52),(135,-58)],
      [(17,1),(50,-14),(96,-36),(126,-38)],[(17,1),(61,-9),(93,-22),(112,-20)],
      [(17,1),(45,-5),(86,-4),(99,-6)],[(17,1),(41,-1),(62,4),(80,7)],
      [(17,2),(43,9),(76,10),(97,25)],[(17,2),(50,11),(71,18),(94,43)],
      [(17,2),(37,18),(64,25),(83,55)],[(17,2),(37,23),(50,29),(70,69)],
      [(17,2),(29,21),(47,60),(53,78)],[(17,2),(21,28),(38,54),(39,74)]]
    bars=[[(79,-61),(80,-49),(83,-42),(88,-38),(83,-34),(76,-31),(76,-25),(72,-21),(66,-17),(67,-14),(63,-11),(60,-7),(59,-3),(56,0),(53,0),(52,3)],
          [(52,3),(53,7),(54,10),(54,11),(50,14),(47,14),(45,18),(41,21),(41,23),(40,26),(36,28),(34,32),(31,33),(30,37),(28,39),(25,40)],
          [(120,-85),(106,-66),(96,-59),(79,-50)],[(100,-46),(113,-47),(116,-45),(123,-43)],
          [(89,-2),(83,0),(69,-2),(59,-3)],[(79,15),(88,21),(87,30),(91,36)],[(70,55),(63,57),(57,52),(49,49)]]
    for p in bars:
        for c,w in [(navy,.9),('#8cf1ee',.18)]:curve(d,p,c,w)
    for k,p in enumerate(spars):
        wide=k in [0,5,10];
        for c,w in [(ink,1.72 if wide else .95),(bron if wide else '#519db9',.74 if wide else .24),(warm if wide else '#abe3ff',.22 if wide else .095)]:curve(d,p,c,w)
    # Narrow pinstripes on each vane
    for index in range(len(spars)-1):
        a,b=map(lambda p:bez(p,100),(spars[index],spars[index+1]))
        for j in range(1,7):
            p=(a*(1-j/28)+b*j/28);line(d,p[20:65+j*3], '#52bed6' if j%2 else '#286590', .068)
    for i in range(120):
        o=outline.interpolate((i+.5)/120,normalized=True);inner=outer_poly.buffer(-3.45)
        x=inner.exterior.interpolate(inner.exterior.project(o));
        if x.x<26:continue
        dot(d,(x.x,x.y),.90 if i%4==0 else .48,warm if i%4==0 else '#88cedc')
    for x,y,a1,b1 in [(59,47,9.0,10.5),(108,-55,6,7)]:
        for f,c in [(1.02,ink),(.95,bron),(.91,warm),(.86,ink),(.7,'#3677ab'),(.60,'#1adde6'),(.52,navy),(.33,bron),(.28,ink)]:ellipse(d,(x,y),a1*f,b1*f,c)
        dot(d,(x+1.8,y-2),.87,blue)
        for k in range(12):
            arg=k*m.pi/6;dot(d,(x+.785*a1*m.cos(arg),y+.785*b1*m.sin(arg)),.25,warm)
    for x,y,rr in [(90,-16,1.9),(99,-30,2.6),(114,-69,2.8),(81,29,2.0),(72,42,1.05),(42,60,1.6),(94,-11,.81),(80,-12,.86)]:
        dot(d,(x,y),rr+.55,ink);dot(d,(x,y),rr,'#ffcf73');dot(d,(x,y),rr*.54,ink)
    # Darkened riveted root and metallic leading edge.
    for w,c in [(4.5,ink),(2.3,bron),(.66,warm)]:curve(d,EDGE[:4],c,w)
    im.convert('RGB').save(src/'foil.png',compress_level=3)
    out=Image.new('RGB',(W,Ht),'#101623');ma=Image.new('L',(W,Ht));ImageDraw.Draw(ma).polygon([pt(q) for q in outer],255);out.paste(im,(0,0),ma);out.resize((476,595)).save(TMP/'foil_check.png')
if __name__=='__main__':paint()
