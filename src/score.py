"""Original procedural soundtrack, 90 BPM. No samples or third-party music."""
from kin import *
import numpy as np,wave

def score():
    fs=48000; n=40*fs;s=np.zeros((n,2));rng=np.random.default_rng(8821);beat=2/3
    def add(start,mix,pan=0):
        ix=round(start*fs); k=max(-ix,0);end=min(n,ix+len(mix));
        if ix+k<end:s[ix+k:end]+=mix[k:end-ix,None]*np.array([m.sqrt(1-pan),m.sqrt(1+pan)])
    def t(d):return np.arange(round(d*fs))/fs
    def note(b,key,vol=.23,dec=.62,pan=0,bell=True):
        x=t(min(5*dec,3.8));a=x*m.tau*440*2**((key-69)/12);y=np.sin(a+.1*np.sin(a*1.999))+.24*np.sin(2.002*a)*np.exp(-x*8)
        if bell:y+=.26*np.sin(a*3.02)*np.exp(-x*7)+.18*np.sin(a*4.25)*np.exp(-x*8)+.12*np.sin(1.002*a)
        add(beat*b,y*vol*np.exp(-x/dec)*(1-np.exp(-x*205)),pan)
    def hit(b,level):
        x=t(.32);a=m.tau*(49*x+1.8*(1-np.exp(-29*x)));add(b*beat,level*np.sin(a)*np.exp(-x*15)*np.minimum(1,x*200),0)
    def click(b,weight,pan):
        x=t(.089);r=rng.normal(size=len(x)); r=r-np.roll(r,1);a=x*m.tau*(1780+pan*400)
        add(b*beat,weight*(.17*r*np.exp(-x*268)+(.31*np.sin(a)+.23*np.sin(a*1.39))*np.exp(-x*75)),pan)
    def wash(b,amp):
        x=t(1.22);rn=rng.normal(size=len(x));v=np.convolve(rn,np.ones(11)/5,'same')-np.convolve(rn,np.ones(53)/24,'same');env=np.exp(-np.abs(x-.72)*np.where(x<.72,5.4,12));add(b*beat-.72,amp*env*v,-.2)
    seq=[(38,[62,65,69,76,81]),(34,[58,65,69,72,77]),(41,[60,65,69,72,79]),(36,[60,64,67,74,76])]
    for j in range(15):
        root,ch=seq[j%4] if j<14 else seq[0];lvl=.8 if j in [2,3,8,9] else 1
        x=t(3.15); env=np.sin(m.pi*x/3.15)**1.2
        for k in (0,1,2):
            a=x*m.tau*440*2**((ch[k]-81)/12);add(4*j*beat, .045*lvl*env*(np.sin(a)+np.sin(1.003*a)),.39*(k-1))
        note(4*j,root,.19*lvl,1.,bell=False)
        for l in range(4):
            b=4*j+l
            if b>56:continue
            if b!=55 and l in (0,2):hit(b,.31*lvl if l==0 else .225*lvl)
            click(b,.19 if l%2 else .13,-.31);click(b+.5,.13,.34)
            if b%4==3:click(b+.75,.075,.48)
        if j==14:note(56,74,.21,1.02,.06);note(56.5,81,.135,.83,.2);continue
        for z,k in enumerate(([0,2,4,3,1,2,3,2],[2,3,1,2,4,3,2,0],[0,1,3,2,4,2,3,1])[j%3]):
            if z in (3,7) and j%2==0:continue
            note(4*j+z/2,ch[k],(.114 if z%2==0 else .055)*lvl,.47 if z%2==0 else .27,.34*m.cos(z*2.3))
    for b in (5,12,22,30,36,46,52,56):wash(b,.115);click(b,.36,0)
    direct=s.copy()
    for sec,gain in [(.183,.13),(.333,.115),(.53,.056),(.688,.052)]:
        k=int(sec*fs);s[k:]+=gain*direct[:-k,::-1]
    s=np.tanh(1.27*s);s[-fs:]*=np.linspace(1,0,fs)[:,None];s*=.88/np.abs(s).max()
    with wave.open(str(TMP/'score.wav'),'wb') as wav:
        wav.setparams((2,2,fs,n,'NONE',''));wav.writeframes((s*32760).astype('<i2').tobytes())
if __name__=='__main__':score()
