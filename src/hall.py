from craft import *
from random import Random
import craft,sys
R=Random(199703)
def B(x,y,z,w,d,h,m,b=0,a=0):box((x,y,z),(w,d,h),m,a,b)
def ink():
 for m,c,tex,rough,metal in [
 ('lime','fff0cf','plaster',.87,0),('shadowgreen','326065','plaster',.51,0),('lowertrim','254441','wood',.48,0),('peach','dca789','plaster',.88,0),('floorMain','b6a995','concrete',.43,0),('floorUp','9c8f78','floor',.58,0),('steps','aba593','concrete',.64,0),('caramel','ad6233','wood',.41,0),('varnish','8a4224','wood',.36,0),('woodedge','d69756','wood',.43,0),('umber','55291b','wood',.55,0),('teak','9a5734','wood',.43,0),('oxblood','962e22','wood',.39,0),('yellow','efc681','wood',.5,0),('velour','a61122','fabric',.69,0),('drape','e19047','fabric',.87,0),('marvel','f2c37c','fabric',.73,0),('metal','45534d','iron',.45,.63),('oldiron','704839','rust',.65,.45),('bar','698986','green',.43,.45),('tin','ced0ca',None,.24,.76),('brass','d1964c',None,.29,.63),('crtcase','5a5856',None,.35,.3),('wire','211d1c',None,.54,.05),('plastic','302d2a',None,.45,.13),('slot','0b100f',None,.37,.15),('tape','282624',None,.58,.11),('ivory','e9dec5',None,.61,.06),('bluecup','dcdad0',None,.34,.25),('bluering','173d62',None,.27,.3),('thermos','a63c27',None,.41,.45),('lampTube','dfefdc',None,.65,0),('orangebulb','ffc789',None,.89,0),('CRTimage','355961',None,.25,0),('CRTsmall','224348',None,.2,.33),('LED','ff7022',None,.44,0),('amber','f8c06e',None,.6,0)]:
  material(m,'#'+c,rough,metal,tex)
 material('smokeglass','#88babc',.26,.24,alpha=.19)
 material('bottle','#316647',.2,.12,alpha=.78)
 for n in ['cinema','falls','pool','spines','notice','paper']+['sign'+str(i) for i in range(11)]:material(n,tex=n+'.png',rough=.65)
def decal(x,y,z,w,h,m,direction=-1,panel=-1,turn=0):
 # +1 faces north, -1 faces south, 2 faces east, -2 faces west
 a,b=(1,0) if direction==-1 else (-1,0) if direction==1 else (0,1) if direction==2 else (0,-1)
 def u(dx,dz):
  t=dx*cos(turn)-dz*sin(turn)
  return x+a*t,y+b*t,z+dx*sin(turn)+dz*cos(turn)
 l,r=(panel/3+.002,(panel+1)/3-.002) if panel!=-1 else (0,1)
 face([u(-w/2,-h/2),u(w/2,-h/2),u(w/2,h/2),u(-w/2,h/2)],m,[(l,0),(r,0),(r,1),(l,1)])
def line(points,r,m,n=8):
 for a,b in zip(points,points[1:]):rod(a,b,r,m,n)
def cable(a,b,drop,r=.007,m='wire'):
 v=[add(add(a,mul(sub(b,a),i/18)),(0,0,-drop*4*(i/18)*(1-i/18))) for i in range(19)]
 line(v,r,m,6)
def wall(x,y,w,d,bottom,top):
 vertical=d>w
 for a,b,m in [(0,.094,'lowertrim'),(.094,1.31,'shadowgreen'),(1.31,1.327,'lowertrim'),(1.327,top-bottom,'lime')]:
  t=.014 if a in (0,1.31) else 0
  B(x,y,bottom+(a+b)/2,w+(t if vertical else 0),d+(0 if vertical else t),b-a,m)
def window(x,y,z,w,h,n):
 B(x,y,z,w,.03,h,'smokeglass')
 for j in range(n+1):
  xx=x-w/2+w*j/n
  B(xx,y,z,.065,.132,h+.14,'yellow',.007)
  B(xx+.018,y+.057,z,.026,.038,h,'woodedge',.003)
 for dz in (-h/2,h*.24,h/2):B(x,y,z+dz,w,.134,.06,'yellow',.006)
 B(x,y+.028,z-h/2-.07,w+.23,.32,.1,'lime',.009)
 for j in range(1,n):
  xx=x-w/2+w*j/n;B(xx,y+.085,z-.19,.028,.035,.14,'oldiron',.006)
def structure():
 group('Foundation')
 B(4,7.25,-.12,8,14.5,.24,'floorMain')
 group('Paint_and_lime')
 wall(-.113,7.25,.226,14.5,0,4.62);wall(8.113,7.25,.226,14.5,0,4.62)
 wall(4,14.61,8,.22,0,4.62)
 for x,w in [(1.48,2.96),(5.34,1.52)]:wall(x,5.42,w,.20,0,3.2)
 wall(7.05,5.42,1.90,.20,0,2.828)
 B(3.77,5.42,2.955,1.62,.2,.49,'lime')
 for x in [2.99,4.55]:
  B(x,5.42,1.36,.08,.26,2.72,'yellow',.007)
  B(x,5.55,1.11,.03,.01,2.18,'umber')
 for h in [2.21,2.71]:B(3.77,5.42,h,1.61,.26,.075,'yellow',.005)
 for x in [3.32,4.22]:B(x,5.42,2.47,.065,.172,.45,'yellow')
 B(3.77,5.42,2.46,1.52,.03,.415,'smokeglass')
 decal(3.77,5.297,2.945,.82,.27,'sign5')
 for k in range(2):
  group('Door'+str(k));s=1-2*k;x=3.77-.369*s
  B(x,5.42,1.11,.737,.047,2.136,'yellow',.007)
  for dz in [.133,.485,2.064]:B(x,5.42,dz,.683,.077,.083,'woodedge',.008)
  for sx in [-1,1]:B(x+sx*.335,5.42,1.099,.064,.073,2.125,'woodedge',.006)
  for p in [-1,1]:
   hx=x+.291*s;hy=5.42+p*.115
   rod((hx,hy,.75),(hx,hy,1.34),.016,'tin',16)
   for z in [.74,1.34]:
    ball((hx,hy,z),(.028,.028,.028),'tin')
    rod((hx,hy,z),(hx,5.42,z),.014,'tin')
   decal(x,5.42+p*.026,1.48,.52,.79,'cinema',p,[1,0][k] if p>0 else 2-k,R.uniform(-.04,.03))
   decal(x,5.42+p*.027,.895,.447,.31,'sign9' if k else 'notice',p,turn=.028)
  for z in [.26,1.05,1.87]:rod((x-.369*s,5.46,z),(x-.369*s,5.46,z+.13),.015,'oldiron')
 group('Swimming_pool_structure')
 B(4,11.075,4.73,8,6.85,.22,'lime')
 B(4,7.74,3.96,8,.18,1.32,'lime')
 for y in (7.85,10.95,13.95):
  B(4,y,4.07,8,.24,.29,'lime',.012)
  for x in (.18,1.39,3.25,5.92,7.82):B(x,y,4.4,.17,.215,.46,'lime')
 for x in (.34,7.66):
  for y in [8.12,11.04,13.99]:
   B(x,y,2,.19,.22,4,'lime',.01)
 for x in [.37,7.63]:
  rod((x,5.65,3.86),(x,14.36,3.86),.018,'metal')
 for y in [7.02,10.34,13.26]:
  z=2.79 if y<7.6 else 3.27
  for x in [2.02,5.69]:
   for d in (-.465,.465):rod((x+d,y,z),(x+d,y,3.18 if z<3 else 4.58),.005,'wire')
   B(x,y,z+.017,1.31,.156,.069,'bar',.009)
   B(x,y,z-.018,1.36,.226,.02,'ivory',.006)
   for dx in [-.605,.605]:B(x+dx,y,z-.057,.048,.094,.063,'yellow',.005)
   rod((x-.59,y,z-.075),(x+.59,y,z-.075),.018,'lampTube',12)
  cable((.03,y,z+.18),(7.97,y,z+.15),.063)
 for i,y in enumerate([5.95,9.01,12.88]):
  for x in [.044,7.956]:
   rod((x,y,.15),(x,y,4.1),.026,'lime')
   for j in range(5):rod((x,y,.27+.83*j),(x,y,.31+.83*j),.034,'bar')
 group('Front_Entrance')
 for x,w in [(.84,1.68),(6.9,2.20)]:wall(x,-.105,w,.21,0,3.22)
 B(3.74,-.08,2.98,4.12,.16,.46,'lime')
 for x in [1.70,2.50,2.92,4.56,4.98,5.78]:B(x,-.025,1.071 if x in (2.5,4.98) else 1.38,.067,.133,2.142 if x in (2.5,4.98) else 2.76,'yellow',.006)
 for h in [2.16,2.735]:B(3.74,-.035,h,4.13,.138,.076,'yellow',.006)
 for x in (2.31,5.17):
  for h in (.095,.58):B(x,-.035,h,1.26,.138,.076,'yellow',.006)
 for x,w,m in [(2.31,1.18,'sign0'),(3.74,1.56,'sign1'),(5.17,1.18,'sign2')]:
  for s in [-1,1]:decal(x,-.038+.025*s,2.445,w,.474,m,s)
 for x in [2.7,4.78]:
  for s in [-1,1]:decal(x,-.03+s*.012,1.355,.377,1.486,'sign3' if x<3 else 'sign4',s)
 for j,x in enumerate([2.1,3.33,4.15,5.38]):
  group(('DoorFront'+str(j-1)) if j in (1,2) else 'Front_Entrance')
  for xx in [x-.371,x+.371]:B(xx,-.046,1.066,.054,.097,2.088,'yellow',.005)
  for h in [.073,.551,2.061]:B(x,-.036,h,.77,.098,.092,'yellow',.005)
  B(x,-.035,1.14,.746,.018,2.1,'smokeglass')
  B(x,-.049,.323,.715,.056,.451,'woodedge',.006)
  if j!=2:
   for s in [-1,1]:
    for h in [.922,1.584]:decal(x,-.037+s*.026,h,.64,.65,'paper' if (h<1 or j==3) else 'notice',s,turn=.016*(-1)**j)
  for h in [.19,.386,.57,.78,.98,1.18]:
   for s in [-1,1]:rod((x-.35,-.03+s*.085,h-.145*(j==1)),(x+.35,-.03+s*.085,h-.145*(j==2)),.008,'metal')
 for k,x in enumerate([3.65,3.83]):
  group("DoorFront"+str(k))
  for s in [-1,1]:
   rod((x,-.035+s*.157,.77),(x,-.035+s*.157,1.38),.018,'oldiron')
   for z in [.77,1.38]:rod((x,-.035,z),(x,-.035+s*.16,z),.017,'oldiron')
 # Matching raised housing over the street side only
 group('Loft_shell')
 B(3.034,3.825,3.292,6.068,7.65,.216,'floorUp')
 B(7.034,.849,3.292,1.932,1.698,.216,'floorUp')
 B(7.034,6.845,3.292,1.932,1.61,.216,'floorUp')
 B(4,3.825,6.58,8,7.65,.2,'lime')
 for x in [-.11,8.11]:B(x,3.82,5.55,.22,7.66,1.86,'lime')
 B(4,-.11,3.728,8,.22,1.045,'lime')
 B(4,-.11,6.205,8,.22,.55,'lime')
 B(.5,-.11,5.09,1,.22,1.69,'lime')
 B(6.4,-.11,5.09,3.2,.22,1.69,'lime')
 window(2.9,-.035,5.09,3.8,1.68,4)
 wall(6.07,2.799,.14,5.598,3.4,6.48)
 wall(2.25,5.5,4.5,.15,3.4,6.48);wall(5.829,5.5,.358,.15,3.4,6.48)
 for x in [4.51,5.64]:B(x,5.5,4.502,.08,.197,2.204,'teak',.007)
 B(5.075,5.5,5.596,1.17,.194,.093,'teak',.005);B(5.075,5.5,6.055,1.14,.15,.85,'lime')
 wall(4,7.724,8,.148,3.4,6.48)
 # old painted timber hatch doors
 for x in [1.35,3.66,6.34]:
  B(x,7.624,4.79,1.55,.046,1.94,'teak',.005)
  B(x,7.592,4.79,1.44,.035,1.78,'lowertrim',.005)
  for i in range(9):B(x,7.559,4.15+i*.151,1.33,.045,.112,'bar',.003,(.28,0,0))
  B(x,7.535,4.79,.095,.055,1.857,'teak',.004)
 # steps: 19 risers, 27.5 cm run. top y=6.04
 group('Balustrade')
 for i in range(19):
  y=.815+i*.275;z=(i+1)*3.4/19
  B(7.028,y+.1375,z-.106,1.75,.275,.212,'steps',.005)
  B(7.028,y-.002,z-.024,1.79,.034,.05,'lowertrim',.004)
  for x in [6.257,7.856]:
   if i%2==0:rod((x,y+.056,z),(x,y+.056,z+.893),.023,'metal')
   rod((x,y+.192,z),(x,y+.192,z+.952),.011,'bar',8)
 for x in [6.257,7.856]:
  for h,r,m in [(.909,.042,'varnish'),(.292,.014,'metal')]:
   rod((x,.871,h+.17895),(x,6.055,h+3.55),r,m,14)
  ball((x,.871,1.09),(.078,.078,.078),'teak')
 B(7.034,3.34,1.49,1.744,6.35,.163,'lime',.004,(.577,0,0))
 # End the stair partition inside the foyer wall, clear of the VHS cabinet.
 wall(6.104,4.14,.086,2.56,0,3.185)
 decal(6.053,3.44,1.69,.76,1.142,'cinema',-2,2)
 decal(6.053,4.549,1.67,.768,1.133,'cinema',-2,0)
 decal(6.053,3.58,2.589,.73,.288,'sign6',-2)
 # under stair partition shortened below steps at the start, side is kept solid
 for x,y,z in [(3.72,2.64,2.737),(5.027,6.603,5.911),(2.52,2.64,5.84),(7.06,4.4,5.14)]:
  rod((x,y,z),(x,y,3.19 if z<3.2 else 6.48),.008,'wire')
  rod((x,y,z-.117),(x,y,z),.189,'bar',32,.048)
  rod((x,y,z-.118),(x,y,z-.116),.18,'ivory',24)
  ball((x,y,z-.134),(.049,.049,.072),'orangebulb',20,10)
def curtain(x,start,end,side):
 w=end-start;n=int(w*44)
 def v(i,t):
  f=i/n;h=3.81
  a=f*w*29+(1-t)*.74*sin(13*f)+.29*sin(24*f+4*t)
  return (x+side*(.064*cos(a)+.023*cos(2*a+.9)+.017*sin(a*.5+9*t)+(.08+.035*sin(a))*(1-t)**4),start+f*w+.052*sin(f*8+3*t)*(1-t),.069+.042*sin(f*15+.3)*(1-t)**3+t*h)
 for j in range(12):
  u=j/12;q=(j+1)/12
  for i in range(n):
   V=[v(i,u),v(i+1,u),v(i+1,q),v(i,q)]
   if side<0:V.reverse()
   face(V,'drape',[(p[1]/.74,p[2]/.74) for p in V])
 for t in [.025,.975]:
  line([add(v(i,t),(.003*side,0,0)) for i in range(n+1)],.004,'marvel',4)
 for i in range(0,n,7):rod((x,start+i/n*w,3.9),(x,start+i/n*w,3.845),.01,'brass')
def seating():
 group('Fluted_side_drapes')
 for x,s in [(.354,1),(7.646,-1)]:
  for a,b in [(7.54,9.98),(10.065,11.843),(11.91,13.93)]:curtain(x,a,b,s)
 group('Curtain_wings')
 for x in [.52,7.48]:
  for i in range(5):
   xx=x+i*.099*(1 if x<2 else -1)
   rod((xx,7.496,.049),(xx,7.496,3.82),.073,'drape',10,.056)
 group('Slatted_benches')
 for row in range(4):
  for side in range(2):
   a=R.uniform(-.035,.033);x=[1.964,5.824][side]+R.uniform(-.046,.046);y=7.728+row*1.023+R.uniform(-.083,.084)
   m=R.choice(['umber','oxblood','varnish','umber','teak'])
   def P(u,v,z):return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z)
   def board(u,v,z,w,d,h,t,b=.004):box(P(u,v,z),(w,d,h),t,a,b)
   for j in range(5):
    board(0,.171-j*.081,.431,1.974,.077,.037,m)
    for u in [-.828,.828]:
     p=P(u,.171-j*.081,.449)
     rod(p,add(p,(0,0,.002)),.005,'metal',7)
   for u in [-.828,.828]:
    for v in [-1,1]:
     rod(P(u,v*.222,.04),P(u,v*.131,.42),.023,'metal',8)
     board(u,v*.222,.023,.079,.086,.045,'wire')
    board(u,0,.382,.055,.449,.058,'metal')
    rod(P(u,-.15,.4),P(u,-.246,.907),.019,'metal',10)
   rod(P(-.85,0,.262),P(.85,0,.262),.018,'metal',8)
   for j in range(3):
    z=.568+.121*j;v=-.165-.024*j
    box(P(0,v,z),(1.977,.031,.094),m,(.18,0,a),.006)
    for u in [-.828,.828]:
     rod(P(u,v-.025,z),P(u,v+.02,z),.008,'tin',9)
    for k in range(6):
     board(R.uniform(-.97,.96),v-.008,z+.048,R.uniform(.014,.078),.006,.002,'woodedge',0)
   block(x,y-.006,2,.525)
 for n,(x,y,a) in enumerate([(1.16,11.84,-.35),(1.81,11.932,-.183),(2.477,11.833,-.119),(4.699,11.83,.069),(5.347,11.91,.162),(6.178,11.76,.47)]):
  def P(u,v,z):return add((x,y,0),rotator(a)((u,v,z)))
  for s in [-1,1]:
   for v in [-1,1]:
    p=P(.221*s,.23*v,.029);rod(p,P(.221*s,-.155*v,.411),.012,'tin',10);ball(p,(.018,.019,.024),'wire',8,4)
   rod(P(.221*s,-.14,.352),P(.221*s,-.279,.812),.013,'tin',10)
   rod(P(.221*s,-.274,.789),P(.221*s,-.267,.744),.019,'tin',10)
  for v in [-1,1]:rod(P(-.221,v*.147,.37),P(.221,v*.147,.37),.012,'tin',10)
  box(P(0,0,.416),(.426,.408,.068),'velour',a,.031)
  box(P(0,-.249,.736),(.41,.059,.165),'velour',(.28,0,a),.026)
  line([P(xd,-.275,zh) for xd,zh in [(-.221,.782),(-.21,.818),(-.185,.831),(.181,.831),(.206,.818),(.221,.782)]],.013,'tin',10)
  for u in [-.157,0,.157]:ball(P(u,-.278,.744),(.008,.006,.008),'brass',8,4)
  block(x,y-.02,.515,.571)
 group('Concessions_left_behind')
 for i in range(65):
  x=R.uniform(.77,7.27);y=R.uniform(7.05,12.288)
  if (i%11)==0:B(x,y,.004,.075,.041,.002,'ivory',a=R.random()*tau)
  else:ball((x,y,.006),(.005,.012,.004),'woodedge' if i%3 else 'umber',6,3,(0,.13,R.random()*tau))
def mug(x,y,z,s=1):
 def p(dx,dy,dz):return x+s*dx,y+s*dy,z+s*dz
 rod(p(0,0,0),p(0,0,.113),.043*s,'bluecup',24,.049*s)
 rod(p(0,0,.112),p(0,0,.117),.05*s,'bluering',24)
 rod(p(0,0,.117),p(0,0,.118),.044*s,'umber',24)
 line([p(.044+.031*sin(j*pi/11),0,.057+.034*cos(j*pi/11)) for j in range(12)],.005*s,'bluecup')
def thermos(x,y,z):
 for h1,h2,r1,r2,m in [(0,.037,.085,.085,'brass'),(.037,.341,.085,.081,'thermos'),(.341,.389,.081,.05,'thermos'),(.389,.415,.054,.054,'ivory'),(.415,.44,.036,.034,'woodedge')]:
  rod((x,y,z+h1),(x,y,z+h2),r1,m,24,r2)
 line([(x+.078,y,z+.307),(x+.117,y,z+.299),(x+.126,y,z+.125),(x+.076,y,z+.095)],.012,'thermos')
from tapelib import cases
def smalltv(x,y,z):
 B(x,y,z+.175,.53,.32,.35,'plastic',.028)
 B(x+.048,y+.168,z+.174,.388,.032,.303,'crtcase',.016)
 B(x+.048,y+.183,z+.174,.349,.025,.267,'CRTsmall',.012)
 for dz in [.154,.259]:rod((x-.193,y+.159,z+dz),(x-.193,y+.193,z+dz),.04,'metal',20)
 for i in range(7):B(x-.19,y+.161,z+.035+i*.009,.055,.005,.003,'tin')
 for d in [-1,1]:rod((x,y,z+.312),(x+d*.168,y-.07,z+.546),.004,'tin')
def archives():
 group('Tape_libraries')
 for x,w,h in [(1.98,1.43,1.948),(5.674,1.218,2.09),(6.97,1.128,1.366)]:
  y=5.80
  for s in [-1,1]:
   for t in [-1,1]:B(x+s*(w/2-.11),y+t*.183,.085,.068,.067,.17,'umber',.006)
  B(x,y,.485,w,.493,.687,'teak',.006)
  for s in [-1,1]:
   B(x+s*w*.246,y+.248,.489,w*.483,.039,.61,'caramel',.007)
   rod((x+s*.047,y+.277,.529),(x+s*.047,y+.298,.529),.018,'brass')
   B(x+s*(w/2-.026),y-.034,(h+.819)/2,.052,.372,h-.819,'caramel',.006)
  B(x,y-.217,(h+.819)/2,w,.04,h-.819,'umber')
  levels=4 if h>1.6 else 2
  for j in range(levels+1):
   q=.85+j*(h-.85)/levels
   B(x,y-.033,q,w+.043,.576 if j==0 else .421,.034,'caramel',.004)
   if j<levels:
    cases(x+.011,y+.031,q+.019,w-.172,int((w-.16)/.037))
  for k in range(4):
   B(x+.312,y+.18,.883+k*.032,.194,.118,.031,'tape',.003,a=R.uniform(-.3,.3))
  block(x,5.839,w+.023,.594)
 smalltv(5.863,5.793,2.109)
 thermos(7.05,5.803,1.385);mug(6.714,5.903,1.387);mug(7.284,5.883,1.387)
 B(6.78,5.549,1.833,.58,.025,.77,'umber')
 decal(6.78,5.569,1.833,.552,.742,'cinema',1,1)
 B(6.186,5.547,2.707,2.013,.039,.8,'umber')
 decal(6.186,5.571,2.708,1.95,.757,'pool',1)
 decal(4.812,5.527,1.694,.369,.596,'notice',1)
 # tape deck
 B(1.919,5.806,2.145,.748,.23,.354,'plastic',.027)
 for dx in [-.234,.234]:
  rod((1.919+dx,5.909,2.131),(1.919+dx,5.941,2.131),.115,'tin',24)
  rod((1.919+dx,5.939,2.131),(1.919+dx,5.946,2.131),.109,'slot',24)
  for j in range(-7,8):B(1.919+dx,5.947,2.131+j*.012,.186-abs(j)*.009,.005,.003,'metal')
 B(1.919,5.941,2.136,.209,.026,.132,'crtcase',.008)
 B(1.919,5.959,2.148,.155,.018,.046,'wire')
 for i in range(7):B(1.819+i*.031,5.821,2.334,.027,.059,.023,'tin',.003)
 line([(1.741,5.807,2.326),(1.741,5.807,2.398),(2.087,5.807,2.398),(2.087,5.807,2.325)],.01,'wire')
 decal(.658,5.527,1.869,.74,1.105,'cinema',1,0,-.026)
 cable((1.929,5.668,2.163),(1.059,5.608,.54),.374)
def television():
 group('Falls_wall')
 B(3.874,14.449,2.615,5.252,.07,2.681,'umber',.006)
 decal(3.874,14.412,2.615,5.187,2.614,'falls')
 for i in range(1,4):B(1.281+i*1.297,14.409,2.615,.006,.002,2.609,'woodedge')
 group('Playback_station')
 x=3.83
 B(x,13.91,.071,3.22,.694,.142,'umber',.012)
 B(x,13.916,.139,3.39,.804,.044,'teak',.006)
 B(x,13.91,.752,3.47,.89,.069,'caramel',.01)
 B(x,14.242,.425,3.33,.045,.581,'umber')
 for dx in [-1.643,-.492,.492,1.643]:B(x+dx,13.92,.428,.061,.775,.579,'varnish',.005)
 for s in [-1,1]:
  for j in range(2):
   xx=x+s*(.789+j*.55)
   B(xx,13.549,.436,.542,.057,.547,'caramel',.008)
   B(xx,13.511,.436,.435,.033,.428,'teak',.005)
   B(x+s*(1.014+j*.11),13.481,.492,.022,.046,.108,'brass',.005)
 B(x,13.924,.404,.936,.713,.035,'teak')
 for j in range(2):
  z=.194+j*.246
  B(x,13.787,z+.064,.698,.408,.129,'plastic',.009)
  B(x,13.576,z+.063,.696,.034,.121,'slot',.004)
  B(x-.097,13.549,z+.089,.319,.021,.035,'crtcase',.002)
  B(x-.097,13.537,z+.089,.299,.005,.013,'slot')
  for i in range(6):B(x+.11+i*.037,13.549,z+.036,.031,.021,.021,'tin',.003)
  for i in range(4):B(x+.117+i*.023,13.553,z+.088,.011,.012,.009,'LED')
  rod((x-.294,13.527,z+.061),(x-.294,13.561,z+.061),.029,'metal',16)

 mug(x-.794,13.742,.794);thermos(x-1.189,13.912,.79)
 # tapered body and convex CRT glass
 for z in [.798]:B(x,13.939,z,.834,.567,.038,'wire',.01)
 B(x,14.073,1.191,.802,.425,.623,'plastic',.059)
 B(x,13.847,1.191,1.047,.334,.773,'crtcase',.035)
 B(x,13.693,1.206,1.011,.089,.682,'slot',.026)
 B(x,13.631,.866,.989,.05,.073,'crtcase',.008)
 for u in [-.462,.462]:
  for j in range(32):B(x+u,13.643,.99+j*.015,.046,.012,.004,'plastic')
 for j in range(5):B(x+.2+j*.034,13.595,.86,.027,.019,.014,'wire',.002)
 B(x,13.591,.86,.024,.014,.008,'LED')
 group('Phosphor')
 def crt(i,j):
  u=i/40;v=j/30;a=u*2-1;b=v*2-1
  return x+a*.411*(1-.026*b*b),13.637-.039*(1-a*a)*(1-b*b),1.212+b*.299*(1-.037*a*a)
 for j in range(30):
  for i in range(40):
   I=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
   face([crt(*k) for k in I],'CRTimage',[(u/40,v/30) for u,v in I],normals=[unit(((u-20)*.007,-1,(v-15)*.011)) for u,v in I])
 group('Power_cords')
 cable((x+.36,14.101,1.176),(5.86,14.405,.472),.781)
 B(5.862,14.44,.483,.14,.126,.116,'ivory',.006)
 for dx in [-1.913,1.913]:
  xx=x+dx
  B(xx,13.972,.495,.442,.46,.99,'umber',.013)
  B(xx,13.732,.495,.414,.031,.945,'slot',.008)
  for z,r in [(.328,.161),(.728,.084)]:
   rod((xx,13.728,z),(xx,13.688,z),r,'metal',28)
   rod((xx,13.691,z),(xx,13.683,z),r*.88,'wire',28,r*.72)
   ball((xx,13.68,z),(r*.37,.024,r*.37),'plastic',20,9)
 block(3.83,13.958,4.318,.973)
def porch():
 import bikes
 material("autumn",tex="flora_autumn.png")
 group('Porch')
 B(4,-1.696,-.113,10,3.4,.22,'steps')
 for s in [-1,1]:
  x=4+s*3.44
  B(x,-3.09,1.642,.446,.448,3.28,'lime',.013)
  B(x,-3.09,.181,.534,.526,.366,'steps',.011)
  B(4+s*4.97,-1.59,1.376,.25,3.17,2.75,'peach')
  B(4+s*4.66,-.02,1.55,1.32,.27,3.1,'peach')
  for j in range(11):
   B(4+s*4.82,-1.68,.26+j*.243,.15,3.19,.073,'lime',.004)
   for i in range(10):B(4+s*4.82,-.21-.305*i,.373+j*.243,.15,.055,.248,'lime',.004,(.39,0,0))
 B(4,-1.75,3.245,10.1,3.55,.226,'lime',.01)
 B(4,-3.423,3.11,10,.155,.219,'peach')
 B(4,-1.75,3.012,.067,.066,.27,'wire')
 ball((4,-1.75,2.871),(.068,.068,.093),'orangebulb',12,9)
 for i in range(3):B(4,-3.4,.38+i*.31,9,.045,.03,'metal')
 for i in range(4):B(.02+2.65*i,-3.4,.52,.053,.06,1.04,'metal')
 bikes.bicycle(6.716,-.605,.19,2)
 group('Distant_streets')
 B(3,-11,-.34,61,40,.32,'lane')
 for x in [-9,3,15]:
  B(x,-15,4.79,11.5,5.9,9.9,'brick')
  for j in range(3):
   B(x,-12.015,2.97+j*3,11.52,.2,.129,'lime')
   for k in range(5):
    xx=x-4.524+2.27*k;z=1.48+3*j
    B(xx,-12,z,1.37,.19,1.59,'lowertrim');B(xx,-11.881,z,1.207,.053,1.44,R.choice(['CRTsmall','CRTsmall','CRTsmall','amber']))
    B(xx,-11.84,z,.043,.09,1.46,'yellow');B(xx,-11.84,z+.38,1.2,.09,.047,'yellow')
 for x in [-4,6.81,13]:
  rod((x,-6.7,0),(x,-6.7,8.4),.098,'concrete',10,.056)
  B(x,-6.7,7.834,.112,1.13,.092,'metal')
 for y in [-6.4,-6.86,-7.12]:
  for i,j in [(-20,-4),(-4,6.81),(6.81,13),(13,25)]:cable((i,y,7.858),(j,y,7.858),.73)
 for i in range(4):
  x=[-8,-1,7.85,14.53][i]
  rod((x,-8.5,-.22),(x+.16,-8.5,6.12),.219,'woodbark',13,.083)
  for j in range(10):
   a=j*.628;t=(x+1.448*cos(a),-8.5+1.41*sin(a),R.uniform(3.29,7.9))
   rod((x,-8.5,t[2]*.47),t,.082,'woodbark',7,.02)
   for _ in range(8):
    v=add(t,(R.uniform(-.95,.95),R.uniform(-.79,.79),R.uniform(-.84,.84)))
    for j in range(3):
     a=j*pi/3+.2
     u=(cos(a)*1.23,sin(a)*1.23,0);z=(0,0,1.093)
     face([sub(sub(v,u),z),add(sub(v,z),u),add(add(v,u),z),add(sub(v,u),z)],'autumn',[(0,0),(.5,0),(.5,.5),(0,.5)])
def details():
 group('Tea')
 for x,y,w in [(5.665,4.057,.656)]:
  B(x,y,.825,w,1.624,.069,'teak',.008)
  B(x,y,.375,.543,1.45,.713,'caramel',.007)
  for j in range(3):B(x-.29,y-.462+j*.462,.408,.038,.448,.635,'varnish',.006)
  for k in range(3):
   mug(5.52,3.56+.21*k,.865)
   thermos(5.78,3.61+.252*k,.861)
  B(x,y+.522,.9,.521,.354,.092,'ivory',.012);mug(x,y+.51,.952)
  block(x,y,w,1.624)
 decal(6.041,4.05,1.191,.55,.176,'sign10',-2)
 group('Fan')
 for y in [8.83,11.893]:
  x=3.771;rod((x,y,4.62),(x,y,3.25),.017,'metal')
  rod((x,y,3.17),(x,y,3.34),.139,'lowertrim',24,.087)
  group('Blades'+str(round(y)))
  for i in range(3):
   a=tau*i/3
   B(x+.414*cos(a),y+.414*sin(a),3.2,.678,.142,.016,'bar',.003,(.103,0,a))
  group('Fan')
def bounds():
 for a in [(1.5,5.42,3.057,.239),(6.283,5.42,3.54,.234),(.222,2.533,.444,4.64),(1.51,2.42,.704,3.103),(.4,10.79,.8,6.919),(7.6,10.79,.8,6.919),(.738,7.496,.619,.178),(7.264,7.496,.622,.178),(.56,-3.1,.55,.55),(7.44,-3.1,.55,.55),(6.731,-.616,1.982,.808),(1.46,0,2.999,.223),(6.28,0,3.015,.223)]:block(*a)
def main():
 ink();structure();curtain_group=seating();archives();television();details();porch();bounds()
 import vshop,loft,groundlight
 vshop.build()
 import patina,used
 patina.build();used.build()
 lower=blocks[:];blocks.clear()
 loft.build()
 for a in [(2.255,5.5,4.59,.171),(5.83,5.5,.469,.17),(6.064,2.81,.156,5.637)]:block(*a)
 upper=blocks[:];blocks.clear();blocks.extend(lower)
 print('Collision rectangles',len(lower),len(upper),flush=True)
 (ROOT/'game/upper.json').write_text(json.dumps(upper))
 groundlight.build(groups)
 for n in ('groundshade','uppershade'):shutil.copyfile(ROOT/'assets/signs'/(n+'.png'),OUT/(n+'.png'))
 export('hall')
if __name__=='__main__':main()
