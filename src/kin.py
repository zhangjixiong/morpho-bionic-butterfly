"""MORPHO / 01. mm, seconds, radians; XZ is the transmission plane; front = -Y.
The four-bar is defined only here. No wing angle keyframes or sinusoidal fit.
"""
from pathlib import Path
import math as m, json,csv
from cmath import phase, rect
OUT=Path(__file__).resolve().parent.parent
TMP=OUT.parent.parent/'tmp'/'morpho'; TMP.mkdir(exist_ok=True,parents=True)
A=-13-24j; D=13+0j; E=-13+0j; R,L,H=8.,31.,14.
OFF=m.radians(100); RPM=90.; W=m.tau*RPM/60; PERIOD=60/RPM
Z=26; MOD=1.; PA=m.radians(20); THIN=.075
RAD=180/m.pi

def dot(a,b):return (a*b.conjugate()).real

def solve(t):
    # input t = crank phase, not elapsed time
    b=A+rect(R,t); w=b-D; d=abs(w); a=(H**2+d**2-L**2)/(2*d)
    c=D+(a+1j*m.sqrt(H*H-a*a))*w/d
    q=c-D; p=c-b; ph=phase(q); alpha=ph+OFF
    bp=1j*(b-A); den=dot(p,1j*q); ratio=dot(p,bp)/den
    vp=1j*q*ratio-bp
    acc=(dot(p,q*ratio**2-(b-A))-dot(vp,vp))/den
    mu=m.acos(min(1,abs(dot(p,q)/(H*L))))
    return dict(B=b,C=c,crank=t,rod=phase(p),rocker=ph,wing=alpha,rate=ratio*W,acc=acc*W*W,mu=mu,err=max(abs(abs(p)-L),abs(abs(q)-H),abs(abs(b-A)-R)))

def poses(t):
    s=solve(t); a=s['wing']
    return {'static':(0j,0.),'crank':(A,t),'rod':(s['B'],s['rod']),'rocker':(D,s['rocker']),
      'right':(D,a),'left':(E,-a),'pinB':(s['B'],t),'pinC':(s['C'],s['rocker'])}

def report():
    g=abs(D-A);delta=phase(A-D)
    ends=[delta+m.acos((g*g+H*H-r*r)/(2*g*H))+OFF for r in (L-R,L+R)]
    inputs=[phase(D+rect(H,v-OFF)-A)+(m.pi if i==0 else 0) for i,v in enumerate(ends)]
    inputs=[x%m.tau for x in inputs]; up=(inputs[1]-inputs[0])%m.tau/W; down=PERIOD-up
    path=[solve(m.radians(i/2)) for i in range(721)]
    assert min(abs(s['B']-D) for s in path)>abs(H-L) and g+R<H+L
    assert abs(path[-1]['wing']-path[0]['wing'])<1e-12
    assert max(abs(s['wing']-solve(m.radians(i/2)+m.tau)['wing']) for i,s in enumerate(path))<1e-12
    vcheck=max(abs((solve(i+1e-5)['wing']-solve(i-1e-5)['wing'])*W/2e-5-solve(i)['rate']) for i in range(7))
    assert vcheck<1e-6
    with (OUT/'cycle.csv').open('w',newline='',encoding='utf-8-sig') as f:
        cw=csv.writer(f);cw.writerow('time_s theta_deg Bx_mm Bz_mm Cx_mm Cz_mm rocker_deg R_elevation_deg L_elevation_deg R_angular_speed_deg_s R_angular_accel_deg_s2 transmission_angle_deg closure_error_mm'.split())
        for i,s in enumerate(path):
            cw.writerow([f'{v:.10g}' for v in (i*PERIOD/720,i/2,s['B'].real,s['B'].imag,s['C'].real,s['C'].imag,s['rocker']*RAD,s['wing']*RAD,s['wing']*RAD,s['rate']*RAD,s['acc']*RAD,s['mu']*RAD,s['err'])])
    q=dict(crank_mm=R,rod_mm=L,rocker_mm=H,ground_mm=g,offset_deg=OFF*RAD,rpm=RPM,n=721,period=PERIOD,
           extremes_input_deg=[x*RAD for x in inputs],lo=ends[0]*RAD,hi=ends[1]*RAD,stroke=(ends[1]-ends[0])*RAD,
           up_s=up,down_s=down,ratio=max(up,down)/min(up,down),maxerr=max(s['err'] for s in path),
           min_transmission_deg=min(s['mu'] for s in path)*RAD,rate_max=max(s['rate'] for s in path)*RAD,rate_min=min(s['rate'] for s in path)*RAD,
           min_DB_mm=g-R,max_DB_mm=g+R,margin_mm=L+H-R-g,rate_check_rad_s=vcheck)
    (OUT/'metrics.json').write_text(json.dumps(q,indent=2));print(json.dumps(q,indent=1));return q
if __name__=='__main__': report()

