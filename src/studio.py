"""Headless GL studio: softboxes in view space, coloured aluminium, depth AO and thin-film wings."""
from geom import *
from PIL import Image
import moderngl as gl
VS='''#version 330
uniform mat4 vp,model; uniform mat3 basis;
in vec3 at,normal;in float matid;
out vec3 n,world,loc;flat out int id;
void main(){vec4 pt=model*vec4(at,1.);world=pt.xyz;loc=at;n=basis*mat3(model)*normal;id=int(matid+.1);gl_Position=vp*pt;}
'''
FS='''#version 330
in vec3 n,loc,world; flat in int id;
out vec4 col;uniform sampler2D foil;uniform vec2 res;uniform float opacity;
float sq(float a){return a*a;}
float bar(float x,float y,float w){return (1.-smoothstep(w*.35,w,abs(x-y)));}
float wave(float x){return .5+.5*cos(x);}
void main(){
 vec3 N=normalize(n);vec2 xy=gl_FragCoord.xy/res-.5;
 vec3 V=normalize(vec3(-xy*.48,1.));if(dot(N,V)<0.)N=-N;
 vec3 R=reflect(-V,N); float c=clamp(dot(N,V),0.,1.);float edge=1.-c;
 vec3 key=normalize(vec3(-.58,.83,.75));float d=dot(N,key);
 vec3 spec1=normalize(vec3(-.27,.41,.92));
 float sweep=dot(R,normalize(vec3(.73,.37,-.23)))+.00095*world.x;
 if(id==5){
   vec2 uv=vec2(abs(loc.x)/144.,(loc.y+90.)/180.);
   vec3 tex=texture(foil,uv).rgb;float ang=uv.x*.92-uv.y*.33+.32*N.x-.67*N.y;
   float ir=wave(ang*8.+2.2*c);float shine=bar(ang,.28,.27);
   vec3 paint=mix(tex,tex.rbg, .1+.13*ir);
   paint.gb+=vec2(.12,-.025)*(1.-ir)*tex.g;
   paint.r+=tex.b*.12*sq(ir);paint*=.83+.16*abs(d)+.16*ir;
   paint+=vec3(.35,.8,1.)*(.21*shine+.44*edge*edge+.17*pow(max(dot(N,spec1),0.),28.))*(.35+tex.b);
   paint+=vec3(.64,.83,.97)*bar(ang,.275,.07)*.042;
   float g=tex.g+tex.r; col=vec4(paint,opacity*(.84+.12*(1.-smoothstep(.2,.68,g))+.04*edge));return;
 }
 vec3 base=vec3(.52,.625,.71);if(id==1)base=vec3(.17,.24,.31);if(id==2)base=vec3(.90,.935,.965);
 if(id==3)base=vec3(.98,.46,.20);if(id==4)base=vec3(1.,.702,.293);
 float rim=smoothstep(.04,.97,edge);float sky=smoothstep(-.57,.42,R.y);
 float gradient=.12+.28*sky+.12*max(R.z,0.)+.245*max(d,0.)+.08*R.x;
 float spec=.48*bar(sweep,-.48,.235)+.56*bar(sweep,.39,.18)+.32*bar(R.y,-.55,.16);
 float st=bar(R.x,.84,.13)+bar(R.y,.66,.16)*.74+bar(R.y,-.77,.06)+bar(R.x,-.93,.045);
 float hero=pow(max(dot(N,spec1),0.),95.);
 vec3 c1=base*(gradient+spec*.76+.23*rim+.17*hero);
 vec3 ac=vec3(.36,.71,1.)*max(0.,-N.x*.8-N.y*.28)*.23;
 c1+=mix(vec3(.52,.77,1.),vec3(1.,.94,.85),R.x*.5+.5)*(.37*st+.33*hero+.2*rim)+ac;
 c1+=.008*sin((loc.x+loc.z*.12+loc.y*.02)*235.)*base;
 col=vec4(c1,1.);
}
'''
QUAD='''#version 330
out vec2 uv;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,0.,1.);}
'''
POST='''#version 330
uniform sampler2D parts,depth,background;uniform vec2 px;uniform float strength;in vec2 uv;out vec4 final;
void main(){
 vec4 p=texture(parts,uv);vec3 bg=texture(background,uv).rgb;
 if(p.a<.001){final=vec4(bg,1.);return;}
 float z=texture(depth,uv).r,aa=0.;
 vec2 xy=vec2(.868,.496);mat2 r=mat2(-.7374,.6755,-.6755,-.7374);
 for(int i=0;i<13;i++){
  xy=r*xy;float a=1.7+float(i)*1.24;
  float b=z-texture(depth,uv+xy*px*a).r;
  aa+=(smoothstep(.00032,.003,b)*(1.-smoothstep(.012,.045,b)));
 }
 vec3 obj=p.rgb*(1.-min(.52,aa*strength));final=vec4(obj+bg*(1.-p.a),1.);
}
'''

def backdrop(w,h,light=False):
    rng=np.random.default_rng(333);u,v=np.meshgrid(np.linspace(-1,1,w,dtype='f4'),np.linspace(1,-1,h,dtype='f4'))
    top=np.exp(-((u+.57)**2/.97+(v-.5)**2/.51));spot=np.exp(-((u-.23)**2/.7+(v-.06)**2/.51));lo=np.exp(-((u-.97)**2/.35+(v+.5)**2/.56));
    bg=np.stack([4+7*top+6*spot+5*lo,9+18*top+16*spot+5*lo,18+26*top+28*spot+8*lo],axis=2)
    bg+=rng.normal(0,1.72,(h,w,1)).astype('f4')
    return np.array(np.clip(bg,0,255)[::-1],dtype='u1').tobytes()

class Studio:
    def __init__(self,w=1080,h=1920,samples=4):
        self.w=w;self.h=h;self.aspect=w/h;c=self.c=gl.create_standalone_context(require=330);self.samples=samples;print('Studio',w,h,c.info['GL_RENDERER'])
        self.tex=c.texture((w,h),4);self.dep=c.depth_texture((w,h));self.dep.compare_func='';self.dep.repeat_x=self.dep.repeat_y=False;self.dep.filter=(gl.NEAREST,gl.NEAREST)
        self.main=c.framebuffer([self.tex],self.dep)
        self.fb=c.framebuffer([c.renderbuffer((w,h),4,samples=samples)],c.depth_renderbuffer((w,h),samples=samples)) if samples else self.main
        self.out=c.simple_framebuffer((w,h),components=4)
        im=Image.open(SRC/'foil.png').convert('RGB');self.wing=c.texture(im.size,3,im.tobytes()); self.wing.build_mipmaps();self.wing.anisotropy=4
        self.bg=c.texture((w,h),3,backdrop(w,h));self.pg=p=c.program(vertex_shader=VS,fragment_shader=FS);p['foil'].value=0;p['res'].value=(w,h)
        self.buff=[]
        for (g,vec,fl,tail),arr in meshes():
            va=c.vertex_array(p,[(c.buffer(arr.tobytes()),'3f 3f 1f','at','normal','matid')]);self.buff.append((fl,g,vec,tail,va))
        self.post=pp=c.program(vertex_shader=QUAD,fragment_shader=POST);pp['parts'].value=1;pp['depth'].value=2;pp['background'].value=3;pp['px'].value=(1/w,1/h)
        self.quad=c.vertex_array(pp,[]); self.c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
    def render(self,t,az=161,el=60,width=324,focus=(0,0,20),center=.5,persp=.22,roll=0,expl=0,wing=1,tail=True):
        vp,basis=view(az,el,width,self.aspect,focus,center,persp,roll);self.vp=vp
        c=self.c;self.fb.use();self.fb.clear(0,0,0,0,depth=1.);c.enable_only(gl.DEPTH_TEST);self.wing.use(0)
        pos=poses(t);p=self.pg;p['basis'].write(basis.T.copy());p['vp'].write(vp.T.copy());p['opacity'].value=wing
        for fl,g,vec,tl,v in sorted(self.buff,key=lambda u:u[0]):
            if (fl and wing<.002) or (tl and not tail):continue
            if fl:c.enable(gl.BLEND)
            p['model'].write(mat(g,pos,expl,vec).T.copy());v.render(gl.TRIANGLES)
        c.disable(gl.BLEND);c.disable(gl.DEPTH_TEST)
        if self.samples:c.copy_framebuffer(self.main,self.fb)
        self.out.use();self.tex.use(1);self.dep.use(2);self.bg.use(3);self.post['strength'].value=.056 if width<125 else .036
        self.quad.render(gl.TRIANGLES,vertices=3)
        b=self.out.read(components=4,alignment=1);return Image.frombytes('RGBA',(self.w,self.h),b,'raw','RGBA',0,-1)
if __name__=='__main__':
    import time
    s=Studio(810,1440);t=time.time()
    for i,kw in enumerate([dict(),dict(az=9,el=18,width=69,focus=(0,-19,-11),persp=.16,wing=0),dict(az=-26,el=25,expl=1,width=185,focus=(0,-15,-3),wing=0),dict(az=191,el=53,roll=-20,width=292),dict(az=25,el=46,width=317)]):
        im=s.render(1.29,**kw);im.convert('RGB').save(TMP/f'studio{i}.jpg',quality=95)
    print('per frame:',(time.time()-t)/5)


