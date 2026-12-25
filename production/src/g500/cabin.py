"""Sculpted cabin. Four projections supply the game window panels."""
import shape as g
from shape import box,pipe,tube,patch,S,pi,cos,sin,lin,A
import numpy as np, io,subprocess as sp,base64
from PIL import Image
from pathlib import Path
from functools import lru_cache
tones={'mbtex':'726c66','pleat':'847c73','stitch':'8e8068','piping':'a79889','bakelite':'171819','rim':'202225','zebrano':'57382c','alloy':'bdc2bf','dash':'282727','carpet':'584c3e','pane':'bacbc5','tint':'8c9c99','pad':'413834','vinyl':'7c6854'}
def build(long):
 g.init(None,False)
 g.R.update({k:(250,230,120,70) for k in tones if k not in g.R})
 # Coordinates are transverse, height and distance from the front bumper.
 def roll(n,x,y,z,w,h,b,tilt=0):
  def spow(x):return np.sign(x)*abs(x)**.46
  def xyz(u,v):
   dy=spow(sin(v))*h/2
   return x+w/2*spow(cos(v)*cos(u)),y+dy,z+tilt*dy+b/2*spow(cos(v)*sin(u))
  patch(n,lin(-pi,pi,25),lin(-pi/2,pi/2,13),xyz,lambda q:q-[x,y,z],lambda u,v:(.5+u/(2*pi),.5+v/pi))
 def seat(x,z,wide=False):
  w=.614 if wide else .537
  roll('mbtex',x,.516,z-.208,w,.147,.592)
  roll('mbtex',x,.809,z,w,.565,.146,.286)
  for j in range(-2,3):
   xx=x+j*w*.151
   roll('pleat',xx,.812,z-.072,w*.15,.485,.046,.286)
   roll('pleat',xx,.584,z-.258,w*.15,.037,.45)
  for d in [-1,1]:
   roll('mbtex',x+d*w*.428,.81,z-.036,w*.149,.544,.154,.286)
   pipe('piping',[(x+d*w*.471,y,z-.092+.286*(y-.81))for y in [.59,.68,.96,1.04]],.003,(1,0,0))
   tube('alloy',(x+d*.086,1.046,z+.071),(x+d*.086,1.152,z+.109),.009)
  roll('mbtex',x,1.168,z+.083,.292,.177,.145,-.122)
  for i in (-1,1):
   roll('pleat',x+i*.119,1.168,z+.064,.072,.157,.127,-.063)
  for v in [.0,.072]:
   pipe('stitch',[(x+t,1.141+v*.13-.009*cos(t*20),z+.008+.011*(t/.14)**4)for t in lin(-.14,.14,12)],.002)
 box('carpet',(0,.36,2.705+long/2),(1.61,.115,2.31+long))
 for d in [-1,1]:
  seat(d*.385,2.346)
  seat(d*.426,3.411+long,True)
  box('vinyl',(d*.79,.67,2.73+long/2),(.091,.515,2.333+long))
  box('dash',(d*.79,.907,2.73+long/2),(.106,.078,2.358+long))
  box('zebrano',(d*.731,.824,2.73+long/2),(.011,.047,2.339+long))
  for s in [2.11,3.066+long]:
   roll('mbtex',d*.705,.674,s,.132,.092,.475)
   box('alloy',(d*.72,.779,s-.128),(.033,.019,.122))
  for s,w,drift in []:
   for q in [-1,1]:
    patch('pad',S,S,lambda u,v:(d*(.804-.11*v+q*.011),.92+.449*v,s+(u-.5)*w+drift*v),(d*q,0,0))
  # open window surrounds
  roll('pad',d*.698,1.346,2.65+long/2,.055,.045,1.51+long)
 box('mbtex',(0,.801,3.454+long),(.39,.478,.171))
 roll('pad',0,.873,3.73+long,1.5,.094,.421)
 roll('dash',0,.829,1.673,1.567,.196,.389)
 roll('dash',.379,.928,1.77,.516,.159,.224)
 box('zebrano',(0,.828,1.867),(1.451,.087,.04))
 roll('pad',0,.556,2.21,.21,.169,1.044)
 tube('alloy',(0,.614,2.057),(.025,.771,2.072),.011)
 roll('bakelite',.025,.771,2.072,.071,.08,.077)
 # steering wheel, four spokes, horn pad and rim
 x=.379;y=.89;z=1.998
 tube('rim',(x,.761,1.765),(x,y,z),.048)
 for a in [.0,.92*pi,1.18*pi,1.82*pi]:
  tube('rim',(x,y,z),(x+.187*cos(a),y+.149*sin(a),z-.105*sin(a)),.021)
 pipe('bakelite',[(x+.19*cos(a),y+.155*sin(a),z-.109*sin(a))for a in lin(0,pi*2,57)],.015,(0,.56,1),10)
 roll('rim',x,y,z,.223,.101,.061,-.59)
 tube('bakelite',(0,1.347,1.984),(0,1.247,2.046),.013)
 roll('bakelite',0,1.236,2.029,.232,.072,.055)
 for d in [-1,1]:roll('vinyl',d*.38,1.303,2.038,.426,.039,.117)
 roll('dash',0,.95,1.804,.241,.11,.074)
 box('alloy',(0,.948,1.844),(.199,.088,.011))
 box('rim',(0,.947,1.852),(.188,.078,.011))
 for i in [-1,0,1]:tube('alloy',(i*.059,.789,1.884),(i*.059,.789,1.908),.021,14,'rim')
 for q,t,n,r in g.blocks['body']:
  q[:,:,1]=q[:,:,1]*1.32+.006
  q[:,:,2]=q[:,:,2]-.087
 return g.blocks['body']
def obj(path,long):
 data=build(long)
 with open(path/'Interior.mtl','w') as f:
  for n,value in tones.items():
   f.write('newmtl '+n+'\nKd '+' '.join('%.4f'%((x/255)**2.2)for x in bytes.fromhex(value))+'\n')
 with open(path/'Interior.obj','w') as f:
  f.write('mtllib Interior.mtl\n');j=1
  for pts,_,nor,n in data:
   f.write('usemtl '+n+'\n')
   for tri in pts:
    for x,y,z in tri[::-1]:f.write('v %.6f %.6f %.6f\n'%(x,y,2.36+long*.5-z))
    f.write('f %i %i %i\n'%(j,j+1,j+2));j+=3
def generate(exe,long):
 data=build(long)
 mesh=np.concatenate([np.concatenate([q,nor,np.broadcast_to(list(bytes.fromhex(n and tones[n])),q.shape)],axis=-1)for q,uv,nor,n in data]).astype('<f')
 for idx,key in enumerate(['wind','rear','sideL','sideR']):
  w,h=(1296,404 if idx<2 else 296)
  raw=sp.check_output([str(exe),str(idx),str(w),str(h),str(long)],input=mesh.tobytes())
  b=io.BytesIO();Image.frombytes('RGB',(w,h),raw).save(b,format='PNG')
  yield key,base64.b64encode(b.getvalue()).decode()
