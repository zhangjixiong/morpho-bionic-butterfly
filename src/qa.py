from kin import *
import imageio_ffmpeg as io,subprocess as sp,hashlib,sys
from PIL import Image
import numpy as np

def check():
    res={}
    for n,w,h,count,frames in [('XHS',1080,1920,1200,[5,113,293,385,446,550,691,728,786,924,968,1111]),('clean',1920,1080,360,[3,18,66,156,177,200,242,285,351])]:
        f=OUT/('MORPHO_01_'+n+'.mp4');r=io.read_frames(str(f),pix_fmt='rgb24',output_params=['-vf','scale=360:640' if n=='XHS' else 'scale=480:270']);mx=next(r);print(mx)
        assert mx['fps']==30 and tuple(mx['source_size'])==(w,h) and mx['codec']=='h264'
        if n=='XHS':assert mx['audio_codec']=='aac'
        wx,hx=mx['size'];print('wx,hx',wx,hx);anim=[]
        ncol=4 if n=='XHS' else 3;grid=Image.new('RGB',(wx*ncol,hx*3));mom=0;z=0
        for i,buf in enumerate(r):
            im=Image.frombytes('RGB',(wx,hx),buf)
            if i in frames:
                k=frames.index(i);grid.paste(im,(k%ncol*wx,k//ncol*hx))
            if n=='XHS' and (i<60 or 470<=i<530 or 765<=i<825) and i%3==0:anim.append(im.resize((252,448),Image.Resampling.LANCZOS))
            z+=1
        assert z==count,z
        grid.resize((grid.width*3//4,grid.height*3//4),Image.Resampling.LANCZOS).save(TMP/(n+'_decoded.jpg'),quality=94)
        if anim:anim[0].save(OUT/'preview.webp',save_all=True,append_images=anim[1:],quality=88,method=4,loop=0,duration=100)
        res[n]=dict(frames=z,dimensions=[w,h],seconds=mx['duration'],video=mx['codec'],audio=mx.get('audio_codec'),file_bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        if n=='XHS':
            audio=sp.run([io.get_ffmpeg_exe(),'-loglevel','error','-xerror','-i',str(f),'-vn','-ac','2','-f','f32le','pipe:1'],capture_output=True,check=True)
            ar=np.frombuffer(audio.stdout,dtype='<f4');res[n].update(audio_seconds=len(ar)/2/48000,peak=float(np.abs(ar).max()),rms=float(np.mean(ar**2)**.5)); assert .025<res[n]['rms']<.38 and res[n]['peak']<1
    (OUT/'media_check.json').write_text(json.dumps(res,indent=2));print(res)
if __name__=='__main__':check()
