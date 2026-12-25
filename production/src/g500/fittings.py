from shape import *
import shape
def roundpart(n,center,extent,r,detail=3):
 # Parameterise the six filleted surfaces and retain flat centre faces.
 h=A(extent)/2
 core=h-np.minimum(h*.96,r)
 for i in range(3):
  a,b=[k for k in range(3) if k!=i]
  def ticks(j):
   v=lin(core[j]/h[j],1,2 if shape.far else detail+1)
   return np.r_[-v[::-1],v]
  for s in [-1,1]:
   dr=np.eye(3)[i]*s
   def pt(u,v):
    p=h*dr;p[a]=u*h[a];p[b]=v*h[b]
    g=np.clip(p,-core,core)
    return center+g+unit(p-g)*np.minimum(h*.96,r)
   patch(n,ticks(a),ticks(b),pt,dr,lambda u,v:(.5+.32*u,.49-.32*v))
def spokes(d,s,r,tr,w,isG):
 if shape.far:return
 group('tire3Shape' if s<0 else 'tire1Shape' if d==1 else 'tire2Shape')
 def pt(ang,rr,off):return d*(tr+w*off),r+r*rr*sin(ang),-s+r*rr*cos(ang)
 tube('sill',pt(0,0,.15),pt(0,0,.211),r*.413,36,'sill')
 tube('black',pt(0,0,-.4),pt(0,0,.48),r*.159,24,'black')
 pipe('sill',[pt(t,.39,.217)for t in lin(0,pi*2,37)],.005,(1,0,0),4)
 box('sill',pt(0,.43,.26),(.078,.131,.04))
 for j in range(5):
  for split in ([0] if isG else [-1,1]):
   az=2*pi*j/5+pi/2
   def face(u,v):
    t=az+(.11+.042*v)*split+u*(.383-.219*v if isG else .11-.052*v)
    return pt(t,.166+.441*v,.534+.043*sin(pi*v)-.01*v-.019*u*u)
   patch('silver',[-1,0,1],lin(0,1,5),face,(d,0,0),lambda u,v:(v,.46+.32*u))
   for k in (-1,1):
    patch('chrome',S,lin(0,1,5),lambda u,v:A(face(k,v))-[d*.034*u,0,0],(0,k*cos(az),-k*sin(az)))
   patch('sill',[-1,0,1],lin(0,1,5),lambda u,v:A(face(u,v))-[d*.034,0,0],(-d,0,0),lambda u,v:(v,.46+.32*u))
 for ratio,off,n in [(.61,.483,'chrome'),(.219,.542,'silver')]:
  pipe(n,[pt(t,ratio,off) for t in lin(0,pi*2,42)],.008,(1,0,0),6)
 tube('chrome',pt(0,0,.49),pt(0,0,.556),.196*r,24,'silver')
 patch('star',lin(0,pi*2,27),S,lambda t,u:pt(t,.136*u,.564),(d,0,0),lambda t,u:(.5+.48*u*d*cos(t),.5-.48*u*sin(t)))
 for j in range(5):
  t=2*pi*(j+.5)/5
  tube('black',pt(t,.174,.551),pt(t,.174,.563),.008,8,'black')
 group('body')
def ornament(x,y,z,r):
 pipe('chrome',[(x+r*cos(a),y+r*sin(a),z)for a in lin(0,2*pi,37)],.052*r,(0,0,1),6)
 for j in range(3):
  a=pi/2+j*2*pi/3
  for k in [-1,1]:
   def face(u,v):
    rad=(.062+v*.92)*r;wid=(.125-.118*v)*k*u*r
    return x+rad*cos(a)-wid*sin(a),y+rad*sin(a)+wid*cos(a),z-r*(1-u)*(.12-.089*v)
   patch('silver',S,S,face,(0,0,-1))
