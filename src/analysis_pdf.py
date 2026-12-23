"""Generate an illustrated two-page kinematics note. Content tied to the shipped configuration."""
from kin import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as F
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from PIL import Image
import os
from pypdf import PdfReader
from pathlib import Path
import pypdfium2 as pi
M=json.loads((OUT/'metrics.json').read_text());J=json.loads((OUT/'interference.json').read_text());S=json.loads((OUT/'step_check.json').read_text())
for name,file in [('ya','msyh.ttc'),('bold','msyhbd.ttc'),('num','arialbd.ttf')]:F.registerFont(TTFont(name,str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/file),subfontIndex=0))
navy='#081829'; ink='#0e2233';teal='#007b78'; pale='#E6EEF2'; fog='#4d6676';linecol='#cbdade';blue='#197693';mint='#68ebe2';org='#bd551a';white='#FFFFFF';gold='#ffc372'
pgwidth,pgheight=595,842
out=OUT.parent/'pdf';out.mkdir(exist_ok=True);fname=out/'MORPHO_01.pdf';c=Canvas(str(fname),pagesize=(595,842));c.setTitle('MORPHO 01 | 仿生机械蝴蝶运动学分析');c.setAuthor('MORPHO / Codex 辅助创作')
def txt(x,y,t,n=10,col=ink,f='ya',anchor='l'):
    c.setFillColor(color(col));c.setFont(f,n);w=F.stringWidth(t,f,n);x-=w*{'l':0,'c':.5,'r':1}[anchor];assert x+w<=594 and x>=0,(x,w,t);c.drawString(x,842-y,t)
def line(x,y,x2,y2,col=linecol,w=.65):c.setStrokeColor(color(col));c.setLineWidth(w);c.line(x,842-y,x2,842-y2)
def rect0(x,y,w,h,col):c.setFillColor(color(col));c.rect(x,842-y-h,w,h,stroke=0,fill=1)
def disk(x,y,r,col):c.setFillColor(color(col));c.circle(x,842-y,r,stroke=0,fill=1)
def image(name,x,y,w,h,reg):
    im=Image.open(OUT/name).crop(reg).convert('RGB');im.save(TMP/(name+'.jpg'),quality=94);c.drawImage(str(TMP/(name+'.jpg')),x,842-y-h,width=w,height=h)
def foot(no):
    line(37,795,558,795);txt(37,816,'MORPHO  01    /    平面刚体运动学       ·       自主设计，Codex 辅助创作',8,fog);txt(558,816,f'0{no}    /    02',9,teal,'num','r');c.showPage()
def section(num,title,y):
    txt(37,y,num,11,teal,'num');txt(64,y,title,14,navy,'bold')
rect0(0,0,595,243,navy);image('hero.png',281,0,314,243,(0,245,1080,1081))
txt(38,40,'MORPHO  01     /     KINEMATICS',10,mint,'num');txt(37,93,'机械蝴蝶的扑翼机构',23,white,'bold');txt(37,121,'一个曲柄，怎样带动双翼？',13,mint,'bold');txt(38,170,'输入轴匀速旋转，曲柄通过连杆推拉摇杆。',10,white);txt(38,188,'一对齿轮让两根翼轴向相反方向转动，',10,white);txt(38,206,'对称安装的双翼就能一起抬起、落下。',10,white)
for x,t,v in [(37,'输入转速','90 rpm'),(208,'单翼总行程','72.29°'),(387,'一个扑翼周期','0.667 s')]:
    txt(x,273,t,10,fog);txt(x,304,v,23,teal,'num')
line(37,327,558,327);section('01','结构与参数',357)
image('drive.png',37,376,236,203,(0,245,1080,1174))
from geom import view,project
vp,_=view(9,17,75,1080/1440,(0,-17,-11),.5,.09)
state=solve(2.3)
for k,p,depth,dx,dy in [('A',A,-29,13,13),('B',state['B'],-35,-13,-8),('C',state['C'],-35,17,7),('D',D,-29,15,-15)]:
    x,y=project(vp,[[p.real,depth,p.imag]],1080,1440)[0];x=37+x/1080*236;y=376+(y-245)/929*203
    line(x,y,x+dx,y+dy,white,1);disk(x,y,1.7,white);disk(x+dx,y+dy,6.7,navy);txt(x+dx,y+dy+2.9,k,8.3,white,'num','c')
for j,(key,val) in enumerate([('固定铰点 A / D','(−13, −24)  /  (13, 0)'),('曲柄 AB','8.00 mm'),('连杆 BC','31.00 mm'),('摇杆 DC','14.00 mm'),('机架 AD','35.384 mm'),('摇杆至翼轴安装偏角','+100°'),('同步齿轮','26 齿 × 2，模数 1')]):
    y=395+28*j;txt(294,y,key,9.7,fog);txt(557,y,val,9.7,ink,'bold','r');line(294,y+8,557,y+8)
txt(37,598,'局部渲染：隐藏翼膜后从输入轴一侧观察。',8.8,fog);txt(294,598,'固定铰点以 (X, Z) 表示，单位为 mm。',8.8,fog)
section('02','为什么曲柄能转完一圈？',639)
for y,t in [(665,'输入角为 θ。先由曲柄位置求 B，再分别以 B、D 为圆心，用连杆、摇杆的长度作半径。'),(683,'两圆在同一装配分支上的交点就是 C。翼角为向量 DC 相对水平的角度再加 100°。'),(710,'两圆相交需要 17 < BD < 45 mm。曲柄旋转一周时，BD 的范围是 27.384 至 43.384 mm，'),(728,'因此不会在某个输入角失去交点。最接近外切时仍有 1.616 mm 的几何余量。')]:txt(37,y,t,10.6,ink)
line(37,747,558,747);txt(37,767,'灵感来源：华中农业大学工学院《振翼摘金！华农学子获2026年全国大学生机械创新设计大赛一等奖》',8.6,teal);txt(37,781,'2026-07-26  /  点击上方标题查看报道。本模型的尺寸、齿轮传动与翼面为自行设计，并非原作复原。',8.3,fog);c.linkURL('https://cet.hzau.edu.cn/info/1041/12025.htm',(36,72,560,89),relative=0,thickness=0)
foot(1)
txt(37,44,'MORPHO   01     /     MOTION ANALYSIS',10,teal,'num');txt(37,90,'上扑比下扑少用 29 毫秒',24,navy,'bold');txt(37,117,'曲柄匀速旋转，翼角却不是匀速变化。两次换向点将一圈分成了长短不同的两段。',10.5,fog)
rows=list(csv.DictReader((OUT/'cycle.csv').open(encoding='utf-8-sig')))
def plot(y,h,name,key,mi,ma,labels,col):
    txt(37,y,name,10.5,ink,'bold');x=82;w=472;y+=12
    def pos(t,z):return x+w*t/360,y+h*(1-(z-mi)/(ma-mi))
    for val in labels:
        l,v=pos(0,val);line(l,v,l+w,v,'#9eb2bc' if val==0 else '#dce5ea');txt(l-10,v+3,str(val),8,fog,'ya','r')
    c.setDash(2,2)
    for t in M['extremes_input_deg']:
        a=pos(t,0)[0];line(a,y,a,y+h,'#CA9567',.9)
    c.setDash(); arr=[pos(float(z['theta_deg']),float(z[key])) for z in rows];q=c.beginPath();q.moveTo(arr[0][0],842-arr[0][1]);
    for a,v in arr[1:]:q.lineTo(a,842-v)
    c.setStrokeColor(color(col));c.setLineWidth(1.95);c.drawPath(q)
    for j,t in enumerate(M['extremes_input_deg']):
        b=pos(t,[M['lo'],M['hi']][j] if key.startswith('R_elev') else 0);disk(*b,3.3,org)
    if key.startswith('R_elev'):
        txt(117,y+27,'56.93°',9,org,'num');txt(332,y+h-24,'−15.35°',9,org,'bold')
    else:
        for t in range(0,361,60):txt(pos(t,0)[0],y+h+15,f'{t}°',8.6,fog,'ya','c')
        txt(316,y+h+33,'输入轴转角 θ',9,fog,'ya','c')
plot(151,108,'单翼仰角（°）','R_elevation_deg',-20,60,[-20,0,20,40,60],teal)
plot(299,97,'单翼角速度（°/s）','R_angular_speed_deg_s',-400,400,[-400,-200,0,200,400],blue)
rect0(37,460,521,63,'#e7f4f4');txt(51,484,'上扑  0.319 s',14,teal,'bold');txt(222,484,'下扑  0.348 s',14,ink,'bold');txt(397,484,'行程速比  1.091',14,org,'bold');txt(51,508,'橙色虚线标出换向点：输入轴转到 21.73° 时翼面最高，转到 209.56° 时最低。',9.6,ink)
section('03','校核与适用范围',556)
for j,(k,v) in enumerate([('运动闭合','每隔 0.5° 求解，含起止点共 721 个姿态。最大杆长残差小于 10⁻¹² mm。'),('传动角','采样最小值 33.34°。该处传力条件较弱，未计算实际驱动扭矩。'),('干涉筛查','65 个实体按厚度层和轮廓筛查，翼面用保守包络。采样点未检出穿透。'),('同步约束','齿轮按理想反向等速约束求解。模型留有侧隙，不计算接触力或空回。'),('文件复核','STEP 回读得到 65 个有效实体。CSV 含各铰点、翼角、角速度与角加速度。')]):
    y=585+29*j;txt(37,y,k,9.6,teal,'bold');txt(105,y,v.replace('10⁻¹²','1e-12'),9.55);line(37,y+9,558,y+9)
txt(37,741,'本次仅验证刚体运动。离散采样不能保证两帧之间绝无干涉，也未考虑材料变形、制造误差或气流。',9.4,ink);txt(37,762,'片中爆炸视图只用于说明层次，不代表实际拆装路径。动画不证明模型能飞行。',9.4,ink)
foot(2);c.save();doc=PdfReader(fname);assert len(doc.pages)==2 and '机械蝴蝶' in doc.pages[0].extract_text();d=pi.PdfDocument(str(fname))
for j in range(2):d[j].render(scale=1.4).to_pil().save(TMP/f'page{j}.png')
print(fname,fname.stat().st_size)

