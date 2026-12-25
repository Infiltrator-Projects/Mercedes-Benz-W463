"""Blender 4.3, studio inspection of the game mesh using the separately modelled interior."""
import bpy as b, numpy as np,sys,os,math,json
from pathlib import Path as P
from mathutils import Vector
from math import sin,cos,pi
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
D=P.cwd()/'scene';args=sys.argv[sys.argv.index('--')+1:]
sc.render.engine='CYCLES'
sc.cycles.samples=int(args[1]);sc.cycles.adaptive_threshold=.015;sc.cycles.adaptive_min_samples=12
sc.cycles.use_denoising=False;sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=10
sc.cycles.sample_clamp_indirect=4.
sc.render.resolution_x=int(args[0]);sc.render.resolution_y=int(args[0])*5//8
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.render.filepath=str(D/(args[2]+'.png'))
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
world=b.data.worlds.new('Soft daylight');world.use_nodes=True;sc.world=world
world.node_tree.nodes.get('Background').inputs[0].default_value=(.56,.62,.70,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.70
geo=np.load(D/'geo.npz');tones=json.loads((D/'palette.json').read_text())
atlas=b.data.images.load(str(D/'enamel.png'));atlas.pack()
def color(v):return tuple((x/255)**2.2 for x in bytes.fromhex(v))+(1.,)
materials={}
def mat(n,base,metal=0,rough=.4,coat=0,texture=False,opacity=1):
 if n in materials:return materials[n]
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=color(base);materials[n]=m
 tree=m.node_tree;node=tree.nodes.get('Principled BSDF');s=node.inputs
 s['Base Color'].default_value=color(base);s['Metallic'].default_value=metal
 s['Roughness'].default_value=rough;s['Coat Weight'].default_value=coat
 s['Coat Roughness'].default_value=.135
 if texture:
  im=tree.nodes.new('ShaderNodeTexImage');im.image=atlas;im.location=(-550,280)
  tree.links.new(im.outputs[0],s[0])
 if opacity!=1:
  transp=tree.nodes.new('ShaderNodeBsdfTransparent')
  transp.inputs[0].default_value=(.77,.91,.88,1);transp.location=(-20,-220)
  mix=tree.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=opacity;mix.location=(300,0)
  tree.links.new(transp.outputs[0],mix.inputs[1]);tree.links.new(node.outputs[0],mix.inputs[2]);tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs[0])
 return m
def surface(group,r):
 if group=='cabin':return mat('Interior / '+r,tones[r],.81 if r=='alloy' else .01,.53,.23 if r=='zebrano' else 0)
 if r in ['wind','rear','sideL','sideR']:return mat('Glazing','566f71',.32,.124,.44,False,.36)
 if r in ['left','right','boot','roof','bonnet','nose','tail','frontbar','rearbar']:return mat('Palladium','8e9eab',.49,.246,.46)
 if r in ['chrome','frontbar','rearbar','silver','handle','mirror']:return mat('Polished metal','c8cdd0',.98,.145,.33)
 if r=='black':return mat('Rubber','171a1e',.07,.49)
 if r=='well':return mat('Wheel well','111418',0,.78)
 if r in ['hub','alloy']:return mat('Tyre sidewalls','51565a',.18,.434,.02,True)
 if r=='tread':return mat('Tread','202222',0,.65,0,True)
 if r in ['lamps','lampL','lampR','guard']:return mat('Fluted lenses','828382',.49,.262,.18,True)
 if r=='grille':return mat('Radiator','444848',.52,.327,.11,True)
 return mat('Trim / '+r,'54585a',.21,.52,.045,True)
def mesh(name,t,mat):
 coords,inv=np.unique(t[:,:3],axis=0,return_inverse=True)
 m=b.data.meshes.new(name);m.from_pydata(coords.tolist(),[],inv.reshape(-1,3).tolist());m.update()
 uv=m.uv_layers.new();uv.data.foreach_set('uv',t[:,3:5].ravel())
 m.materials.append(mat)
 for f in m.polygons:f.use_smooth=True
 m.normals_split_custom_set(t[:,5:8].tolist())
 o=b.data.objects.new(name,m);sc.collection.objects.link(o);return o
for name in geo.files:
 group,r=name.split('__')
 mesh(name,geo[name],surface(group,r))
# studio setup
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.003))
floor=b.context.object;floor.name='Studio floor';floor.data.materials.append(mat('Ground','c5c9cd',0,.81))
def softbox(name,loc,p,w,h,c):
 light=b.data.lights.new(name,'AREA');light.shape='RECTANGLE';light.size=w;light.size_y=h;light.energy=p;light.color=c
 ob=b.data.objects.new(name,light);sc.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector((0,0,.65))-ob.location).to_track_quat('-Z','Y').to_euler()
softbox('Long softbox',(4.8,1,5.5),485,6.,1.4,(.9,.96,1))
softbox('Rim',(-3.4,2.2,3.8),510,4.1,1.65,(1,.976,.91))
softbox('Front',(-1.1,-5,3.2),251,3.3,2.1,(1,.982,.941))
softbox('Fill',(2.,-3,5.6),245,4.2,2.2,(1,1,1))
for x,y,w in [(-3.4,-1,7.3),(3.25,1,8.1)]:
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,.66))
 flag=b.context.object;flag.name="Reflection card";flag.scale=(.035,w,1.48);flag.visible_camera=False;flag.visible_diffuse=False;flag.visible_shadow=False;flag.visible_transmission=False;flag.data.materials.append(mat("Flag","192227",0,.8))
cam=b.data.cameras.new('G500');o=b.data.objects.new('Inspection',cam);sc.collection.objects.link(o);sc.camera=o
a=.73;e=.205;dist=6.76
target=Vector((0,0,.96));o.location=target+Vector((cos(e)*cos(a),-cos(e)*sin(a),sin(e)))*dist
o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
b.context.view_layer.update()
pts=np.concatenate([geo[n][:,:3] for n in geo.files])
M=np.array(o.matrix_world.inverted());p=pts@M[:3,:3].T+M[:3,3]
p=p[:,:2]/-p[:,2:3]
lo=p.min(0);hi=p.max(0);scale=min(.875/(hi-lo)[0],.52/(hi-lo)[1]);cam.lens=36*scale
cam.shift_x,cam.shift_y=(hi+lo)*.5*scale
cam.sensor_fit='HORIZONTAL'
sc.render.film_transparent=False
for obj in sc.objects:obj.select_set(False)
if 'save' in args:b.ops.wm.save_as_mainfile(filepath=str(D/'G500.blend'),compress=True)
b.ops.render.render(write_still=True)
