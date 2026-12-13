from craft import *
from random import Random
R=Random(671018)
def build():
 from hall import B,decal,line,cable,thermos,mug
 group('old_sockets')
 # Old feed, ceramic nail clips and an enamel wall switch next to the archive.
 for x,y,z,sign in [(4.817,5.56,1.223,1),(2.871,5.284,1.279,-1),(4.23,5.605,4.715,1)]:
  top=3.18 if z<3 else 6.46
  B(x,y,z,.102,.054,.137,'ivory',.005)
  for side in [-1,1]:
   B(x+side*.019,y+.032*sign,z,.026,.024,.059,'yellow',.004,(.25*sign,0,0))
   rod((x+side*.031,y,z+.043),(x+side*.031,y+.033*sign,z+.043),.004,'metal',8)
  # Power switch rail terminates below the paper notices.
  rod((x,y,z+.062),(x,y,z+.123),.009,'ivory')
  if sign<0 or z>3:
   rod((x,y,z+.112),(x,y,top),.011,'ivory')
   for i in range(4):B(x,y,z+.202+i*.366,.04,.026,.021,'metal',.001)
  else:
   line([(x,y,z+.126),(x-.19,y,z+.126),(x-.192,y,top)],.009,'ivory')
 B(5.992,4.834,2.387,.139,.396,.512,'bar',.01)
 B(5.915,4.834,2.387,.047,.352,.46,'lowertrim',.007)
 for j in range(6):B(5.881,4.834,2.348-j*.031,.035,.257,.008,'metal')
 for j in range(3):rod((5.894,4.732+.091*j,2.492),(5.863,4.732+.091*j,2.492),.024,'tin' if j<2 else 'brass',12)
 for j in [-.07,.07]:
  line([(5.99,4.834+j,2.6),(5.99,4.834+j,3.11),(2.26,4.834+j,3.134)],.013,'bar')
 # paper exercise posters on the stair, and a handrail fixed to the concrete
 group('Stairwell')
 for i in range(3):
  y=1.951+i*1.344
  z=2.41+.851*i
  B(7.975,y,z,.032,.848,1.164,'umber',.005)
  B(7.951,y,z,.017,.816,1.134,'ivory',.005)
  decal(7.936,y,z,.745,1.052,'cinema',-2,[0,2,1][i])
  for dz in [-.525,.525]:
   for dy in [-.354,.354]:
    rod((7.936,y+dy,z+dz),(7.927,y+dy,z+dz),.007,'metal',6)
 for i in range(16):
  z=3.4/19*(i+1)
  for j in range(13):
   B(R.uniform(6.41,7.68),.819+i*.275,z-.022,R.uniform(.025,.084),.003,.009,'woodedge')
 for j in range(6):B(7.99,.89+j*.851,2.121+j*.56,.021,.22,.033,'oldiron')
 line([(7.979,.031,1.57),(7.979,1.116,1.57),(7.979,5.832,4.708),(7.979,7.62,4.708)],.024,'lowertrim')
 # Continuing pool building hallway, enamel utility door
 for y in [6.569]:
  B(.067,y,4.46,.092,1.226,2.126,'teak',.008)
  B(.117,y,4.46,.045,1.142,2.05,'lowertrim',.007)
  for i in range(4):B(.147,y,4.094+i*.35,.028,1.019,.288,'bar',.006)
  rod((.112,y-.424,4.411),(.227,y-.424,4.411),.029,'brass',14)
 for x in [1.669,2.292,2.917,3.548]:
  decal(x,5.585,4.93,.581,.813,'paper',1,turn=R.uniform(-.025,.025))
 B(2.181,5.588,4.954,1.103,.032,.704,'teak',.006)
 decal(2.18,5.609,4.951,1.077,.667,'pool',1)
 for x in [1.11,2.44,3.32,5.067,6.779]:
  rod((x,7.442,5.92),(x,7.442,6.41),.014,'metal')
 cable((.026,7.451,6.19),(7.991,7.451,6.148),.229,.009)
 # shadow gap, bolt heads, side moulding, plaster damage and scars
 group('Wear')
 for i in range(105):
  x=R.uniform(.24,7.81)
  if abs(x-3.72)<1.052:continue
  y=5.525
  B(x,y,1.31-R.uniform(.006,.079),R.uniform(.004,.043),.002,R.uniform(.002,.019),'lime')
 for i in range(64):
  x=R.uniform(.226,7.821)
  B(x,14.496,1.303-R.uniform(.015,.091),R.uniform(.01,.045),.003,R.uniform(.002,.022),'lime')
 for axis in [1,-1]:
  x=4+axis*3.964
  for y in [5.746,7.587,9.776,12.176,14.346]:
   B(x,y,1.296,.048,.109,.031,'metal',.002)
 # small brass ticket plate and a hand-set stool behind the till
 for z in [.091,.415]:
  B(.764,1.861,z,.356,.319,.031,'teak',.004)
 for dx in [-1,1]:
  for dy in [-1,1]:
   rod((.764+.151*dx,1.861+.131*dy,0),(.764+.141*dx,1.861+.132*dy,.406),.022,'teak')
 block(.77,1.862,.339,.319)
 group('Bench_life')
 # Folded newspaper, two tickets and a crumpled woven shopping bag.
 def sheet(x,y,z,w,d,m,a=0):
  rot=rotator(a)
  face([add((x,y,z),rot((dx*w/2,dy*d/2,0))) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]],m,[(0,0),(1,0),(1,1),(0,1)])
 for x,y in [(1.27,8.72),(6.49,10.79),(2.636,9.799)]:
  for j in range(4):
   a=.136+j*.041;B(x,y,.45+j*.002,.208,.288,.002,'ivory',0,a)
   sheet(x,y,.4517+j*.002,.203,.274,'paper',a)
 for X,Y in [(5.916,7.83),(1.117,10.799)]:
  M='marvel'
  for i in range(24):
   a=i*tau/24;b=a+tau/24
   def p(a,t):return X+(.161+sin(5*a)*.017+t*.025)*cos(a),Y+.1*sin(a),.449+t*(.214+.034*cos(5*a))
   face([p(a,0),p(b,0),p(b,1),p(a,1)],M)
  for i in [-1,1]:line([(X-.115*cos(j*pi/15),Y+.067*i,.637+.161*sin(j*pi/15)) for j in range(16)],.008,M)
 for j in range(2):
  x=4.676+j*.094
  sheet(x,11.799,.455+j*.002,.13,.078,'sign5',.35*j-.18)
