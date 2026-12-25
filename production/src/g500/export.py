from pathlib import Path as P
import sys,numpy as np
sys.path.insert(0,str(P(__file__).resolve().parent))
import codec,shape,cabin
d=P('.');k='w463_g500_2008';output=P('scene');output.mkdir(exist_ok=True)
w=d/k/'main.nmf'
faces={}
for label,vs,u,i,m,n in codec.nmf(w.read_bytes()):
 coord=vs[0,i];uv=u[i];normal=vs[1,i]
 a=uv.mean(1)*1024;found=np.zeros(len(a),dtype=bool)
 for region,(x,y,dx,dy) in shape.R.items():
  mask=(a[:,0]>=x-.01)&(a[:,0]<=x+dx+.01)&(a[:,1]>=y-.01)&(a[:,1]<=y+dy+.01)
  if not mask.any():continue
  assert not found[mask].any()
  found|=mask
  faces.setdefault(label+'__'+region,[]).append(np.concatenate([coord[mask],uv[mask],normal[mask]],axis=2))
 assert np.all(found)
for q,uv,nor,n in cabin.build(0):
 # The long upper supports are projection occluders. The physical shell already has its own A, B and C pillars.
 if n=="pad" and q[:,:,1].max()>1.64:continue
 q=q[:,::-1].copy();q[:,:,2]=2.36-q[:,:,2]
 q[:,:,0]*=.932
 nor=nor[:,::-1].copy();nor[:,:,2]*=-1
 faces.setdefault('cabin__'+n,[]).append(np.concatenate([q,uv,nor],axis=-1))
out={}
for name,mesh in faces.items():
 t=np.concatenate(mesh).astype('<f').reshape(-1,8)
 t[:,[1,2]]=t[:,[2,1]];t[:,1]*=-1
 t[:,[6,7]]=t[:,[7,6]];t[:,6]*=-1
 t[:,4]=1-t[:,4]
 out[name]=t
import json
(output/'palette.json').write_text(json.dumps(cabin.tones))
np.savez_compressed(output/'geo.npz',**out)
with codec.Image.open(d/'textures/finish_6.dds') as im:im.save(output/'enamel.png')
