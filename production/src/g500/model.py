"""Long wheelbase G 500. Body stations in metres. Front is negative z."""
from shape import *
from fittings import roundpart,spokes,ornament
import shape
P='bonnet'
D=(-1,1)
def rect(a,b,c,d,r,k=4):
 return [(x+r*cos(t),y+r*sin(t)) for i,(x,y) in enumerate([(b-r,d-r),(a+r,d-r),(a+r,c+r),(b-r,c+r)]) for t in lin(i*pi/2,(i+1)*pi/2,(1 if shape.far else k)+1)]
def loft(n,rows,aim):
 rows=A(rows);h,w=rows.shape[:2]
 patch(n,range(w+1),range(h),lambda i,j:rows[j,i%w],aim,lambda i,j:(i/w,j/(h-1)))
def cap(n,row,aim,uv=None):
 row=A(row);m=row.mean(0);l=len(row)
 patch(n,range(l+1),S,lambda i,v:m+v*(row[i%l]-m),aim,lambda i,v:uv(*(m+v*(row[i%l]-m))) if uv else (.5+.48*v*cos(i*pi*2/l),.5+.48*v*sin(i*pi*2/l)))
def deck(n,sections,k=4):
 rings=[[(x,y,z) for x,z in rect(-w,w,f,b,r,k)] for y,w,f,b,r in sections]
 m=A(rings).mean((0,1))
 loft(n,rings,lambda q:(q-m)*[1,0,1])
 for row,d in zip([rings[0],rings[-1]],D):cap(n,row,(0,d,0))
def panel(n,x,y,z,w,h,r,dr=-1,depth=.02,k=4):
 # Pressed recess or panel with a radiused rim
 rings=[[(i,j,z+dr*o) for i,j in rect(x-w/2+t,x+w/2-t,y-h/2+t,y+h/2-t,r-t,k)]for t,o in [(0,-depth),(.002,-.004),(.006,0)]]
 loft(n,rings,lambda q:(q-[x,y,z])*[1,1,0]+[0,0,.03*dr])
 cap(n,rings[-1],(0,0,dr),lambda i,j,a:(.5-dr*(i-x)/w,.5-(j-y)/h))
def arch(s,d):
 # Multi-stage swept lip and inner tub
 base=[(-.584,.335),(-.554,.455),(-.468,.682),(-.399,.79),(-.342,.843),(-.269,.872),(-.16,.88),(0,.881),(.16,.88),(.269,.872),(.342,.843),(.399,.79),(.468,.682),(.554,.455),(.584,.335)]
 def at(i,h,x):
  u,y=base[i];v,w=A(base[min(i+1,len(base)-1)])-base[max(0,i-1)];g=sqrt(v*v+w*w)
  return d*x,y+v*h/g,s+u-w*h/g
 def shell(n,profile,aim):
  patch(n,range(len(base)),range(len(profile)),lambda i,j:at(i,*profile[j]),aim,lambda i,j:(i/(len(base)-1),j/(len(profile)-1)))
 shell('well',[(-.035,.54),(-.035,.90),(-.034,.936)],lambda q:([0,.4,s]-q)*[0,1,1])
 profile=[(-.034,.936),(-.029,.944),(-.016,.947),(.009,.944),(.022,.931),(.038,.882),(.044,.851),(.042,.839)]
 shell(P,profile if not shape.far else [profile[0],profile[2],profile[4],profile[-1]],lambda q:[d*.14,0,0]+(q-[0,.4,s])*[0,1,1])
 patch(P,range(len(base)),S,lambda i,v:(d*.85,at(i,.022,.85)[1]*(1-v)+v*1.08,at(i,.022,.85)[2]),(d,0,0),lambda i,v:(i/(len(base)-1),v))
 for i in (0,len(base)-1):
  cap(P,[at(i,*p)for p in profile],(0,-1,0))
def greenhouse():
 # Tapered upper pillars, with the windshield and door rebates built into the frame
 group('glass')
 def side(d,u,y,t):return d*(.85-(y-1.19)*.089+t),y,u
 def front(d,u,y,t):return u,y,(-1.127+.469*(y-1.19)-t if d<0 else 2.002-.085*(y-1.19)+t)
 def pane(fn,n,a,b,A0,B0,aim,sl=0):
  # Outer frame boundaries, rolled skin, gasket and inset pane
  def ring(l,r,lo,hi,rad,t):
   return [fn(u+sl*(y-1.19),y,t) for u,y in rect(l,r,lo,hi,rad,5)]
  def inner(e,t):return ring(a-e,b+e,1.269-e,1.809+e,.054+e,t)
  glass=inner(-.012,-.014)
  outer=ring(A0,B0,1.19,1.875,.0002,0)
  loft(P,[outer,inner(.018,0),inner(.011,.003)],aim)
  loft('black',[inner(.011,.003),inner(.004,.007),inner(-.006,.004),glass],aim)
  def tex(x,y,z):
   u=(z+1.13)/3.134 if n.startswith('side') else .5+x/1.56
   return (1-u if n in ('sideR','rear') else u,1-(y-1.254)/.57)
  cap(n,glass,aim,tex)
 for d in D:
  f=lambda u,y,t:side(d,u,y,t)
  n='sideL' if d>0 else 'sideR'
  # Fixed A-pillar rake on the forward edge, vertical B-pillar.
  def rake(u,y,t):return f(u+(y-1.19)*.469*max(0,min(1,(-u-.65)/.408)),y,t)
  pane(rake,n,-.997,-.095,-1.058,-.04,(d,0,0))
  pane(f,n,.021,.873,-.04,.942,(d,0,0))
  def tail(u,y,t):return f(u-(y-1.19)*.085*max(0,min(1,(u-1.64)/.293)),y,t)
  pane(tail,n,1.047,1.823,.942,1.933,(d,0,0))
  def end(u,y,t):return front(d,u*(1-.089*(y-1.19)/.781),y,t)
  pane(end,'wind' if d<0 else 'rear',-.746 if d<0 else -.623,.746 if d<0 else .623,-.781,.781,(0,0,d))
  for e in D:
   def corner(a,v):
    y=1.19+.685*v
    return d*(.781-.089*(y-1.19)+.069*cos(a)),y,front(e,0,y,0)[2]-e*.069*(1-sin(a))
   patch(P,seq(7,3,0,pi/2),S,corner,(d,0,e),lambda a,v:(a*2/pi,v))
 group('body')
 deck('black',[(1.867,.797,-.817,1.948,.077),(1.882,.816,-.835,1.964,.08)])
 deck('roof',[(1.879,.816,-.835,1.965,.083),(1.895,.812,-.832,1.959,.085),(1.92,.795,-.816,1.942,.103),(1.944,.755,-.773,1.897,.126),(1.958,.681,-.702,1.828,.142),(1.966,.565,-.581,1.71,.16)])
 if not shape.far:
  for x in [-.51,-.306,-.102,.102,.306,.51]:
   path=[(x,1.951,-.67),(x,1.967,-.574),(x,1.971,-.468),(x,1.971,1.592),(x,1.967,1.701),(x,1.952,1.795)]
   pipe('roof',path,.008,k=8,w=.019)
def hood():
 # Integral wing shoulders with a raised, tapered bonnet
 for d in D:
  profile=[(.487,1.144),(.513,1.128),(.535,1.117),(.552,1.114),(.568,1.123),(.586,1.13),(.783,1.129),(.82,1.124),(.841,1.111),(.849,1.097),(.852,1.087),(.852,1.064),(.852,1.046)]
  def wing(i,t):
   x,y=profile[i]
   slope=min(1.,max(0.,(y-1.056)/.036))
   return d*x,y+.064*t*slope,-2.268+1.183*t
  patch(P,range(len(profile)),seq(10,4),wing,(d,1,0),lambda i,t:(i/(len(profile)-1),t))
  cap(P,[wing(i,1) for i in range(len(profile))]+[(d*.50,1.046,-1.085)],(0,0,1))
  cap(P,[wing(i,0) for i in range(len(profile))]+[(d*.50,1.046,-2.268)],(0,0,-1))
 profile=[(0,1.211),(.30,1.205),(.439,1.193),(.483,1.183),(.497,1.173),(.505,1.154),(.513,1.138),(.524,1.13),(.535,1.128)]
 curve=[(-2.307,-.069),(-2.302,-.04),(-2.289,-.022),(-2.269,-.011),(-2.235,-.004),(-2.13,0),(-1.65,.019),(-1.26,.043),(-1.125,.045)]
 def top(i,j):
  x,y=profile[abs(i)];z,h=curve[j]
  return np.sign(i)*x*(1+.038*(z+2.3)),y+h,z+.036*x*x
 patch(P,range(-8,9),range(len(curve)),top,lambda q:q*[.25,0,0]+[0,.55,-.52],lambda i,j:(.5+i/16,j/8))
 for d in D:
  if not shape.far:
   pipe('black',[top(d*8,i) for i in range(3,9)],.0035,(1,0,0))
   roundpart('black',(d*.686,1.149,-2.10),(.146,.038,.216),.018,1)
   roundpart('guard',(d*.686,1.194,-2.1),(.132,.083,.199),.035,2)
  else:box('guard',(d*.686,1.178,-2.10),(.139,.116,.207))
 deck(P,[(1.073,.8505,-1.226,2.002,.068),(1.19,.85,-1.18,2.002,.069),(1.233,.832,-1.119,1.975,.069)])
def face():
 far=shape.far
 deck(P,[(.609,.851,-2.26,-2.123,.054),(1.076,.851,-2.282,-2.136,.054),(1.13,.804,-2.254,-2.148,.034)])
 panel(P,0,.914,-2.319,.978,.452,.054,depth=.057)
 panel('well',0,.918,-2.322,.935,.408,.044,depth=.012)
 if not far:
  for i in range(-9,10):box('black',(i*.046,.918,-2.326),(.009,.378,.01))
 for y in (.806,.918,1.030):
  def bar(u,v):
   return (.45*u,y+v*.028,-2.345+.01*u*u+.009*v*v+.006*v)
  patch(P,seq(11,3,-1,1),seq(5,2,-1,1),bar,(0,0,-1),lambda u,v:(.5+.49*u,.5-.48*v))
  for d in D:
   patch(P,seq(11,3,-1,1),S,lambda u,v:A(bar(u,d))+[0,0,.025*v],(0,d,0),lambda u,v:(.5+.49*u,v))
 if not far:
  tube('chrome',(0,1.184,-2.227),(0,1.214,-2.227),.044,24,'star')
 tube('black',(0,.918,-2.32),(0,.918,-2.352),.137,18 if far else 48,'black')
 if not far:ornament(0,.918,-2.36,.12)
 else:panel('star',0,.918,-2.356,.25,.25,.124)
 for d in D:
  x,y=d*.646,.923
  panel(P,x,y,-2.299,.352,.413,.043,depth=.08)
  tube('black',(x,y,-2.277),(x,y,-2.31),.145,16 if far else 40,'black')
  if not far:
   for n,r,z,w in [('chrome',.126,-2.313,.009),('sill',.112,-2.316,.005)]:
    pipe(n,[(x+r*cos(t),y+r*sin(t),z)for t in lin(0,2*pi,41)],w,(0,0,1),6)
  patch('lamps',seq(41,17,0,2*pi),seq(6,2),lambda t,v:(x+.112*v*cos(t),y+.112*v*sin(t),-2.332+.02*v*v),(0,0,-1),lambda t,v:(.5+.48*v*cos(t),.5-.48*v*sin(t)))
 # Wraparound bumper with a raised centre and inset fog lamps.
 deck(P,[(.342,.837,-2.383,-2.105,.119),(.378,.889,-2.425,-2.108,.124),(.434,.909,-2.455,-2.108,.132),(.585,.918,-2.46,-2.11,.147),(.632,.903,-2.446,-2.111,.133),(.671,.858,-2.393,-2.114,.1),(.679,.833,-2.359,-2.118,.08)])
 panel('black',0,.447,-2.468,.913,.144,.035,depth=.051)
 if not far:
  for y in (.414,.454,.494):box('sill',(0,y,-2.471),(.87,.008,.012))
  for x in [-.31,-.15,.15,.31]:box('black',(x,.449,-2.473),(.015,.135,.015))
 panel('black',0,.596,-2.479,.561,.143,.018,depth=.08)
 panel('plate',0,.596,-2.484,.513,.115,.012,depth=.013)
 for d in D:
  if not far:
   # Outer bumper joint and return
   pipe('black',[(d*.79,.59,-2.46),(d*.843,.59,-2.443),(d*.884,.59,-2.407),(d*.907,.59,-2.37),(d*.918,.59,-2.31),(d*.918,.59,-2.12)],.007)
  panel('black',d*.666,.522,-2.467,.259,.118,.025,depth=.031)
  panel('square',d*.666,.522,-2.474,.193,.077,.02,depth=.017)
def back():
 far=shape.far
 deck(P,[(.349,.84,1.79,2.002,.049),(1.078,.85,1.815,2.002,.069)])
 deck(P,[(.321,.826,1.807,2.131,.11),(.342,.893,1.804,2.17,.13),(.453,.91,1.805,2.178,.132),(.498,.878,1.806,2.142,.114)])
 panel('black',0,.471,2.188,.557,.144,.021,1,.195)
 panel('plate',0,.474,2.196,.508,.111,.011,1,.013)
 for d in D:
  panel('black',d*.658,.589,2.048,.335,.166,.034,1,.081)
  panel('lampL' if d>0 else 'lampR',d*.658,.589,2.081,.313,.133,.025,1,.045)
  if not far:
   pipe('black',[(d*.583,.676,2.006),(d*.581,1.201,2.005),(d*.58,1.839,1.95)],.005,(1,0,0))
   for y in (.926,.979,1.032):box('black',(d*.716,y,2.004),(.167,.017,.015))
 if not far:
  for d in D:
   for y in [.795,1.718]:
    box(P,(.587,y,2.018-(y-.795)*.05),(.078,.053,.054)) if d==1 else None
   pipe('black',[(d*.589,.669,2.006),(d*.51,.655,2.006),(0,.655,2.006)],.004,(0,0,1))
   pipe('black',[(d*.581,1.84,1.951),(d*.55,1.852,1.95),(0,1.852,1.95)],.004,(0,0,1))
  pipe('black',[(.04,1.292,2.015),(.23,1.387,2.02),(.458,1.432,2.022)],.012,(0,0,1))
  pipe('black',[(.116,1.414,2.025),(.532,1.432,2.025)],.008,(0,0,1))
  box('handle',(-.481,.982,2.026),(.154,.039,.064))
  panel('lampL',0,1.853,1.98,.31,.045,.012,1,.06)
 # Pressed spare wheel cover with a rolled band
 x=.088;y=1.048
 for n,profile in [('black',[(.319,1.983),(.386,2.029),(.397,2.062)]),('chrome',[(.397,2.062),(.401,2.077),(.401,2.251),(.399,2.267),(.389,2.281),(.368,2.293)]),(P,[(.368,2.293),(.345,2.305),(.269,2.32),(.235,2.322),(.217,2.32),(.205,2.316),(.19,2.315),(0,2.318)])]:
  patch(n,seq(53,21,0,2*pi),range(len(profile)),lambda t,i:(x+cos(t)*profile[i][0],y+sin(t)*profile[i][0],profile[i][1]),lambda q:q-[x,y,2.177],lambda t,i:(t/(2*pi),i/(len(profile)-1)))
 tube('chrome',(x,y,2.314),(x,y,2.327),.11,16 if far else 44,'star')
def base_shape(k,v,level):
 far=level!='main';init(None,far)
 deck(P,[(.339,.812,-1.011,.705,.037),(.382,.849,-1.032,.726,.039),(1.079,.849,-1.028,.722,.032)])
 deck(P,[(.986,.847,-2.26,2.002,.062),(1.076,.847,-2.26,2.002,.066)])
 box('well',(0,.637,-.141),(1.192,.704,4.13))
 # Sills, chassis rails, axle casings and inner arch returns
 for d in D:
  box('well',(d*.477,.36,-.166),(.104,.152,4.066))
  for z in (-1.578,1.272):
   box('well',(d*.619,.614,z),(.048,.591,1.1))
  box('black',(d*.723,.523,-2.117),(.257,.318,.104))
  box('black',(d*.723,.506,1.803),(.249,.318,.114))
  if not far:
   tube('sill',(d*.54,.275,.311),(d*.85,.268,.38),.037,14,'black')
   pipe('silver',[(d*.853,.268+.037*cos(t),.38+.037*sin(t))for t in lin(0,2*pi,21)],.003,(1,0,0))
 for a in [-1.578,1.272]:
  tube('well',(-.115,.391,a),(.115,.391,a),.127,12,'well')
  tube('sill',(-.71,.405,a),(.71,.405,a),.064,10)
  for d in D:
   arch(a,d)
   wheel(d,a,.398,.788,.253,'alloy',axle=a>0)
   spokes(d,-a,.398,.788,.253,True)
 greenhouse();hood();face();back()
 for d in D:
  roundpart('sill',(d*.844,.329,-.15),(.204,.066,1.718),.024,1)
  box('silver',(d*.947,.33,-.15),(.008,.037,1.66))
  for a,b in [(-2.205,-1.079),(-1.069,-.061),(-.049,.953),(.965,1.93)]:
   box('black',(d*.856,.991,(a+b)/2),(.029,.071,b-a))
   if not far:box('chrome',(d*.872,.993,(a+b)/2),(.005,.016,b-a-.019))
  # Mirror footing and arm
  tube('black',(d*.82,1.294,-.986),(d*.998,1.355,-.948),.028,9)
  roundpart(P,(d*.988,1.41,-.95),(.219,.156,.116),.047,2)
  panel('mirror',d*.988,1.41,-.887,.199,.138,.036,1,.042)
  if far:continue
  for i in range(4):box('black',(d*(.867+i*.018),.363,-.15),(.009,.006,1.63))
  # Segmented gills in the front quarters
  for y in lin(.873,.943,4):
   box('black',(d*.855,y,-1.186),(.013,.009,.104))
  # Leading edge stone guards below the doors
  box(P,(d*.849,.399,-.15),(.016,.053,1.67))
  for z in [-.207,.785]:
   roundpart('black',(d*.866,1.109,z),(.047,.037,.193),.016,1)
   box('handle',(d*.89,1.111,z),(.005,.016,.147))
  for z in (-1.063,-.055):
   for y in (.653,1.096):
    box(P,(d*.863,y,z),(.032,.059,.065))
    tube('sill',(d*.877,y-.032,z),(d*.877,y+.032,z),.01,7,'sill')
  for path in [[(-1.07,1.19),(-1.07,.85),(-.981,.692),(-.982,.547),(-.982,.445),(-.944,.421),(-.056,.421),(.582,.421),(.622,.478),(.727,.745),(.805,.861),(.96,.953),(.96,1.19)],[(-.056,.421),(-.056,1.19)]]:
   pipe('black',[(d*.851,y,z)for z,y in path],.004,(1,0,0))
  for z,sl in [(-1.07,.469),(-.055,0),(.96,0)]:
   pipe('black',[(d*(.852-.089*h),1.19+h,z+sl*h) for h in [0,.674]],.004,(1,0,0))
  def wiper(x,y):return (x,y,-1.151+.469*(y-1.19))
  x=.363*d
  pipe('black',[wiper(x-.205,1.236),wiper(x-.17,1.275),wiper(x+.063,1.335)],.01,(0,0,1))
  pipe('black',[wiper(x-.155,1.305),wiper(x+.28,1.358)],.008,(0,0,1))
 return export(None,None,0)
def fittings_ini(k,v):return []

def construct(k, v, level):
    from pathlib import Path
    import sys
    parent = str(Path(__file__).resolve().parent.parent)
    if parent not in sys.path:
        sys.path.append(parent)
    from refit import refit
    return refit(k, level, base_shape(k, v, level))
