"""Portrait edit with explanatory Chinese type, solver-driven animation and original score.
Movie time is retimed per shot. The gear/wing mechanism always uses kin.poses()."""
from studio import *
from PIL import ImageFont,ImageDraw
import sys,subprocess,time,imageio_ffmpeg,os
from score import score
from bisect import bisect_right
COLD='#64efe9';WARM='#ffbf64';INK='#081627';WHITE='#f2f8fe';DIM='#afc6d9';ORANGE='#ff8a52'
FONT=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
@lru_cache(None)
def ft(n,style='b'):
    return ImageFont.truetype(str(FONT/{'b':'msyhbd.ttc','r':'msyh.ttc','n':'bahnschrift.ttf','N':'ARIALNB.TTF','m':'consola.ttf'}[style]),n)
def text(d,x,y,s,n,col=WHITE,style='b',an='lm',stroke=0):
    d.text((round(x),round(y)),s,font=ft(n,style),fill=col,anchor=an,stroke_width=stroke,stroke_fill=INK)
def line(d,xy,c,w=2):d.line(xy,fill=c,width=w,joint='curve')
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def mix(x,y,u):return x+(y-x)*u
def clip(u):return min(1,max(0,u))
def smooth(u):u=clip(u);return u*u*(3-2*u)
def zbar(d,p,q,cc):
    line(d,[p,q],INK,11);line(d,[p,q],cc,6)
def pt(z):return [z.real,-32.,z.imag]
def pts(vp,p):return [tuple(w) for w in project(vp,[pt(z) for z in p],1080,1920)]
def arrow(d,x,y,r,start,end,col):
    a=list(np.linspace(start,end,52));p=[(x+r*m.cos(q),y-r*m.sin(q)) for q in a]
    line(d,p,INK,12);line(d,p,col,6)
    x0,y0=p[-1];ang=m.atan2(y0-p[-3][1],x0-p[-3][0]);d.polygon([(x0+6*m.cos(ang),y0+6*m.sin(ang))]+[(x0-20*m.cos(ang+h),y0-20*m.sin(ang+h)) for h in [.49,-.49]],fill=col)
M=json.loads((OUT/'metrics.json').read_text());cuts=[0,100,240,440,600,720,920,1040,1200]
CHAPS=['MORPHO   /   01','01    MOTION','02    ASSEMBLY','03    FOUR-BAR','04    GEARS','05    WING ANGLE','06    TIMING','MORPHO   /   01']

def header(d,label,y=115):
    line(d,[(76,y),(120,y)],COLD,5);text(d,142,y+2,label,29,COLD,'n');text(d,997,y,'机械设计  /  运动学仿真',26,DIM,'r','rm')
def hero_title(d,cover=False):
    text(d,66,238 if not cover else 195,'机械蝴蝶',123 if not cover else 130,WHITE)
    text(d,77,375 if not cover else 327,'一个曲柄，怎样带动双翼？',51 if not cover else 51,COLD)

def screen(i):
    k=bisect_right(cuts,i)-1;f=i-cuts[k];u=f/(cuts[k+1]-cuts[k]);v=smooth(u);beat=i/20
    if k==0:
        t=1.59+m.tau*f/40
        kw=dict(az=166+v*36,el=61+v*7,width=345+14*v,focus=(0,0,16),center=.512,persp=.14,roll=1-3*v)
    elif k==1:
        t=2.1+m.tau*f/40
        kw=dict(az=201+u*360,el=56-33*m.sin(u*m.pi)**2,width=373-10*m.cos(u*m.tau),focus=(0,0,21),center=.489,persp=.14,roll=-3)
    elif k==2:
        t=1.63;ex=smooth((u-.078)/.28)*(1-smooth((u-.64)/.29))
        kw=dict(az=-36+u*20,el=24+10*v,width=103+57*ex,center=.493,focus=(0,-14,-8+ex*4),persp=.125,expl=ex,wing=0)
    elif k==3:
        t=1.34+m.tau*f/80
        kw=dict(az=0,el=0,width=75,center=.502,focus=(0,-20,-9),persp=0,wing=0,tail=False)
    elif k==4:
        t=1.34+m.tau*f/60
        kw=dict(az=0,el=0,width=76,center=.463,focus=(0,-20,-4),persp=0,wing=0,tail=False)
    elif k==5:
        t=m.tau*f/100
        kw=dict(az=0,el=0,width=155,center=.473,focus=(0,-18,8),persp=0,wing=0,tail=False)
    elif k==6:
        t=m.radians(M['extremes_input_deg'][0])+m.tau*f/120
        kw=dict(az=3+u*17,el=13+v*12,width=341+16*v,center=.483,focus=(0,-10,24),persp=.135,wing=1)
    elif k==7:
        t=1.59+m.tau*f/40
        kw=dict(az=203-37*v,el=40+21*v,width=355-10*v,focus=(0,0,16),center=.512,persp=.14,roll=1)
    return k,f,u,t,kw

def draw(i,studio):
    k,f,u,t,kw=screen(i);im=studio.render(t,**kw);d=ImageDraw.Draw(im);vp=studio.vp;st=solve(t);a=st['wing']*RAD;header(d,CHAPS[k]);
    def h1(s,sub):
        text(d,71,254,s,76,WHITE);text(d,76,357,sub,39,DIM,'r')
    def narr(a,b,clr=COLD):
        text(d,76,1478,a,53,clr);text(d,78,1574,b,39,WHITE,'r')
    if k==0:
        hero_title(d)
        text(d,74,1490,'72.3°',104,WARM,'n');text(d,383,1492,'单翼摆幅',43,WHITE)
        text(d,79,1603,'四连杆驱动   /   等齿数齿轮同步',39,DIM,'r')
    if k==1:
        h1('先看完整动作','输入轴匀速转，翅膀往复摆。')
        narr('一圈，就是一次完整扑翼','设定每秒 1.5 次，画面以半速播放。')
    if k==2:
        h1('拆开翼根，看传动','暂时隐藏翼膜，展开传动机构。')
        if f<105:narr('前层：曲柄、连杆和摇杆','曲柄带动连杆，连杆推着摇杆来回摆。',WARM)
        else:narr('后层：一对同步齿轮','右侧摇杆和右侧齿轮固定在同一根轴上。')
    if k==3:
        h1('看左下角的短曲柄','它转一圈，右侧的摇杆摆一个来回。')
        p,q,r,s=pts(vp,[A,st['B'],st['C'],D]);rad=8*1080/kw['width']
        for h in range(0,360,12):d.arc((p[0]-rad,p[1]-rad,p[0]+rad,p[1]+rad),h,h+6,fill=WARM,width=3)
        path=pts(vp,[D+rect(H,m.radians(ang)-OFF) for ang in np.linspace(M['lo'],M['hi'],60)]);line(d,path,ORANGE,4)
        for b,c,col in [(p,q,WARM),(q,r,COLD),(r,s,ORANGE)]:zbar(d,b,c,col)
        for dotxy,col in zip([p,q,r,s],[WARM,WARM,ORANGE,ORANGE]):
            x,y=dotxy;dot(d,x,y,17,INK);dot(d,x,y,10,col);dot(d,x,y,4,WHITE)
        for x,label,num,col in [(86,'曲柄','8 mm',WARM),(409,'连杆','31 mm',COLD),(742,'摇杆','14 mm',ORANGE)]:
            line(d,[(x,1479),(x+48,1479)],col,7);text(d,x+67,1478,label,40,col);text(d,x,1569,num,62,WHITE,'n')
    if k==4:
        h1('为什么双翼能同步？','两只齿轮各有 26 齿，传动比为 1∶1。')
        l,r=pts(vp,[E,D]);w=st['rate'];
        for (x,y),sgn in [(l,-1),(r,1)]:
            d0=1 if w*sgn>0 else -1; arcl=abs(w)/5.8*.43+.26
            arrow(d,x,y,225,m.pi/2-d0*arcl,m.pi/2+d0*arcl,WARM if sgn==1 else COLD)
        narr('两根翼轴，等速反转','翼面左右镜像，所以能一起抬起、一起落下。')
    if k==5:
        h1('一圈里，翼角怎么变？','以水平为 0°，向上抬起为正。')
        text(d,76,492,'当前翼角',36,DIM,'r');text(d,302,495,f'{a:+.1f}°',70,WARM,'n')
        ll,rr=pts(vp,[E,D]);x,y=rr
        reach=59
        for sg,center0,hinge in [(-1,ll,E),(1,rr,D)]:
            tip=rect(reach,st['wing']);end=pts(vp,[hinge+complex(sg*tip.real,tip.imag)])[0]
            zbar(d,center0,end,COLD if sg<0 else WARM);dot(d,*end,9,COLD if sg<0 else WARM)
        for j in range(int(x),995,20):line(d,[(j,y),(j+8,y)],DIM,2)
        arc=pts(vp,[D+rect(32,m.radians(z)) for z in np.linspace(0,a,36)]);line(d,arc,WARM,5)
        line(d,[rr,pts(vp,[D+rect(57,st['wing'])])[0]],WARM,4)
        x0,x1=178,971;y0,y1=1318,1540
        curve=lambda x,y:(x0+x*(x1-x0),y1-(y+20)/80*(y1-y0))
        for yy in [60,20,-20]:
            _,y=curve(0,yy);line(d,[(x0,y),(x1,y)],'#375066');text(d,150,y,f'{yy}°',33,DIM,'n','rm')
        pp=[curve(k/180,solve(m.tau*k/180)['wing']*RAD) for k in range(181)];line(d,pp,'#7b909f',4)
        progress=(f%100)/100;x,y=curve(progress,a);line(d,pp[:1+int(progress*180)]+[(x,y)],COLD,7);line(d,[(x,y0),(x,y1)],WARM,2);dot(d,x,y,14,WARM);dot(d,x,y,7,INK)
        for pos,title in [(0,'0°'),(.5,'180°'),(1,'360°')]:text(d,mix(x0,x1,pos),1586,title,32,WHITE,'n','mm')
        text(d,572,1651,'输入轴转角',31,DIM,'r','mm')
    if k==6:
        h1('上扑比下扑快多少？','匀速输入 90 转 / 分，计算一个周期。')
        m0=M['up_s']/PERIOD
        for x,lab,nm,col in [(78,'上扑','0.319 s',COLD),(555,'下扑','0.348 s',WARM)]:
            text(d,x,1306,lab,38,col);text(d,x,1396,nm,77,WHITE,'n')
        j=80+914*m0; line(d,[(80,1497),(j-5,1497)],COLD,13);line(d,[(j+5,1497),(994,1497)],WARM,13);dot(d,80+u*914,1497,17,WHITE)
        text(d,78,1590,'上扑少用约 29 毫秒',51,WHITE)
    if k==7:
        h1('再看一次完整扑翼','从曲柄到双翼，所有姿态由机构方程求解。')
        text(d,78,1460,'机械蝴蝶  /  01',59,COLD)
        text(d,78,1558,'自主建模 · Codex 辅助创作',39,WHITE,'r')
        text(d,78,1635,'仅验证运动学，未验证升力或飞行能力。',34,DIM,'r')
    # Time ruler stays out of the social app caption area.
    speed=['0.5×','0.5×','分解演示','0.25×','1/3×','0.2×','1/6×','0.5×'][k]
    line(d,[(78,1742),(996,1742)],'#33475a',3);line(d,[(78,1742),(78+918*(i+1)/1200,1742)],COLD,4)
    for cut in cuts[1:-1]:
        x=78+918*cut/1200;line(d,[(x,1735),(x,1749)],'#7391a4',2)
    text(d,78,1797,'数字样机   /   '+speed,28,DIM,'r');text(d,996,1799,'CODEX   +   MOTION LAB',25,DIM,'n','rm')
    return im

def cover(s):
    im=s.render(1.63,az=161,el=63,width=322,focus=(14,-4,17),center=.493,persp=.17,roll=1);d=ImageDraw.Draw(im);header(d,'MORPHO   /   01',66);hero_title(d,True)
    text(d,71,1190,'72.3°',103,WARM,'n');text(d,380,1190,'单翼摆幅',44,WHITE)
    line(d,[(78,1281),(995,1281)],'#587787');text(d,77,1343,'四连杆驱动   ×   齿轮同步',37,DIM,'r');text(d,997,1345,'CODEX   /   01',30,COLD,'n','rm');im.convert('RGB').save(OUT/'cover.png')

def stills():
    s=Studio(1080,1440);cover(s);s.render(1.52,az=163,el=62,width=310,focus=(0,0,18),center=.5,roll=-1).convert('RGB').save(OUT/'hero.png')
    s.render(1.45,az=-30,el=33,width=145,focus=(0,-16,-5),center=.49,expl=1,wing=0,persp=.12).convert('RGB').save(OUT/'exploded.png')
    s.render(2.3,az=9,el=17,width=75,focus=(0,-17,-11),wing=0,persp=.09).convert('RGB').save(OUT/'drive.png')
    s=Studio(); grid=Image.new('RGB',(270*4,480*4));
    for j,i in enumerate([0,18,113,170,278,344,459,511,609,665,742,798,938,998,1067,1145]):
        im=draw(i,s);grid.paste(im.resize((270,480),Image.Resampling.LANCZOS),(j%4*270,j//4*480));
    grid.save(TMP/'sheet.jpg',quality=94)

def encode(w,h,fps,n,file,frame,audio=False):
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgba','-r',str(fps),'-i','pipe:0']
    if audio:
        if not (TMP/'score.wav').exists():score()
        cmd+=['-i',str(TMP/'score.wav'),'-c:a','aac','-b:a','192k']
    cmd+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','16','-preset','veryfast','-threads','5','-g',str(2*fps),'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(OUT/file)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);t0=time.time()
    try:
        for i in range(n):
            im=frame(i);assert im.size==(w,h) and im.mode=='RGBA';proc.stdin.write(im.tobytes())
            if i%100==0:print(file,i,'/',n,round(time.time()-t0,1),'s')
    finally:proc.stdin.close();rc=proc.wait()
    if rc:raise RuntimeError(rc)
    print('DONE',file,round(time.time()-t0,1))

def movie():
    s=Studio();encode(1080,1920,30,1200,'MORPHO_01_XHS.mp4',lambda i:draw(i,s),True)

def clean():
    s=Studio(1920,1080)
    def frame(i):
        if i<120:return s.render(i/30*W+1.6,az=166+26*i/120,el=46,width=428,focus=(0,0,32),persp=.12)
        if i<240:return s.render((i-120)*W/90+1.6,az=12-20*(i-120)/120,el=11,width=111,focus=(0,-18,-9),wing=0,persp=.12)
        return s.render((i-240)*W/60+1.6,az=5+22*(i-240)/120,el=18,width=384,focus=(0,-7,32),persp=.1)
    encode(1920,1080,30,360,'MORPHO_01_clean.mp4',frame)
if __name__=='__main__':
    for arg in sys.argv[1:] or ['stills']: {'stills':stills,'movie':movie,'clean':clean}[arg]()


