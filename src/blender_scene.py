"""Run in Blender background mode, after to_blend.py. Units: one BU is a millimetre."""
import bpy,sys,mathutils,bmesh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kin import *
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='MORPHO 01 | kinematics 90 rpm';s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001;s.unit_settings.length_unit='MILLIMETERS';s.render.fps=30;s.frame_start=1;s.frame_end=120
s.world=bpy.data.worlds.new('Studio dusk');s.world.use_nodes=True;sky=s.world.node_tree.nodes.get('Background');sky.inputs[0].default_value=(.023,.051,.09,1);sky.inputs[1].default_value=.47
s.render.engine='CYCLES';s.cycles.samples=32;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//renders/wing_'
art=bpy.data.images.load(str(Path(__file__).parent/'foil.png'));art.pack()
mats={}
for name,rgb in dict(steel=(.19,.32,.45),silver=(.64,.77,.87),graphite=(.022,.039,.071),foil=(.016,.55,.78),gold=(.86,.47,.092),copper=(.85,.21,.061)).items():
    ma=bpy.data.materials.new(name);ma.use_nodes=True;ma.diffuse_color=(*rgb,1.);ma.metallic=.68 if name!='foil' else .24;ma.roughness=.28
    t=ma.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=ma.diffuse_color;p.inputs['Metallic'].default_value=ma.metallic;p.inputs['Roughness'].default_value=ma.roughness
    if name=='foil':
        pic=t.nodes.new('ShaderNodeTexImage');pic.image=art;pic.location=(-480,210);t.links.new(pic.outputs[0],p.inputs['Base Color']);p.inputs['Alpha'].default_value=.91
        if 'Emission Color' in p.inputs:t.links.new(pic.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.28
    mats[name]=ma

def new(n,data,coll):
    ob=bpy.data.objects.new(n,data);coll.objects.link(ob);return ob

def coll(n):
    cc=bpy.data.collections.new(n);s.collection.children.link(cc);return cc
parents={};cols={};camcoll=coll('00  |  Studio')
for i,key in enumerate(poses(0)):
    c=cols[key]=coll(f'{i+1:02d}  |  '+key);o=parents[key]=new('Pose / '+key,None,c);o.empty_display_type='PLAIN_AXES';o.empty_display_size=3
for it in json.loads((TMP/'parts.json').read_text()):
    mesh=bpy.data.meshes.new(it['label']);mesh.from_pydata(it['verts'],[],it['faces']);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
    ob=new(it['label'],mesh,cols[it['body']]);ob.parent=parents[it['body']];ma=it['material'];mesh.materials.append(mats[ma]);ob.color=mats[ma].diffuse_color
    if ma=='foil':
        uv=mesh.uv_layers.new(name='Enamel')
        for lp in mesh.loops:
            u,v,_=mesh.vertices[lp.vertex_index].co;uv.data[lp.index].uv=(abs(u)/144.,1.-(v+90.)/180.)
    else:
        edge=ob.modifiers.new(name='Edge highlight',type='BEVEL');edge.width=.052 if 'Gear' in ob.name else .13;edge.segments=2;edge.harden_normals=True
    ob['explode_mm']=it['shift']
for i in range(121):
    t=1.63+i*W/30
    for name,(pos,th) in poses(t).items():
        o=parents[name];o.location=(pos.real,0,pos.imag);o.rotation_euler=(0,-th,0)
        if name!='static':o.keyframe_insert(data_path='location',frame=i+1);o.keyframe_insert(data_path='rotation_euler',frame=i+1)
def look(o,at):o.rotation_euler=(mathutils.Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
for i,(xyz,a,j) in enumerate([((-130,-152,265),1250000,190),((202,110,104),900000,125),((-31,181,-77),470000,76)]):
    data=bpy.data.lights.new('Strip '+str(i),type='AREA');data.energy=a;data.shape='RECTANGLE';data.size=j;data.size_y=j*.34;ob=new(data.name,data,camcoll);ob.location=xyz;look(ob,(0,0,0))
for name,xyz,foc,ortho in [('A / Entire butterfly',(123,293,622),(0,0,22),416),('B / Four bar',(45,-284,48),(0,-22,-10),122)]:
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=ortho;data.clip_start=.01;data.clip_end=3000;o=new(name,data,camcoll);o.location=xyz;look(o,foc)
    if name.startswith('A'):s.camera=o
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active;a.overlay.show_overlays=False;a.shading.type='SOLID';a.shading.color_type='TEXTURE';a.shading.show_cavity=True;a.clip_end=5000;a.region_3d.view_distance=295;a.region_3d.view_location=(0,0,18);a.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion();a.region_3d.view_perspective='ORTHO'
s.frame_set(1);info=bpy.data.texts.new('ABOUT.txt');info.write('MORPHO 01 / 90 rpm. 30 fps, frames 1-120 = 6 cycles. Press Space. A: whole, B: transmission. Rigid poses sampled from src/kin.py. Wing texture packed. Video edit is in src/edit.py, not the Blender timeline.')
path=str(OUT/'MORPHO_01.blend');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=path,compress=True);bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene;assert len([o for o in sc.objects if o.type=='MESH'])==65
errs=[]
for i in range(1,121):
    sc.frame_set(i);sol=solve(1.63+(i-1)*W/30);b=bpy.data.objects['Pose / rod'];r=bpy.data.objects['Pose / right'];end=b.matrix_world@mathutils.Vector((L,0,0))
    errs+=[abs(complex(end.x,end.z)-sol['C']),abs(r.rotation_euler[1]+sol['wing'])]
assert max(errs)<.0001;print('REOPEN_OK 65 parts, 120 checked frames. Max numerical deviation:',max(errs))
