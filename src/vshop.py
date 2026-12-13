"""皇朝录像厅 | counter, rental stock and ledger. Metres, Z-up.
Looking at the counter from east to west, screen right is +Y.
All art uses vshop_art.py. No scene export or collision changes here.
"""
from craft import box,rod,ball,face,group,material,unit,add,sub,mul
from math import pi,sin,cos
from random import Random
T=pi*2
rng=Random(971018)
counter_z=.977
def M(name):return 'vshop_'+name
def declare():
    for name,c,rough,metal,alpha,tex in [
        ('elm','f2cf9d',.52,0,1,'wood'),('honey','d3a474',.45,0,1,'wood'),('oak','a37f65',.55,0,1,'wood'),
        ('teal','507469',.48,.07,1,None),('oxidized','344e49',.65,.2,1,None),
        ('ink','222525',.48,0,1,None),('shell','343837',.41,0,1,None),
        ('maroon','892a20',.38,.07,1,None),('tin','afa899',.35,.59,1,None),('brass','cba160',.35,.58,1,None),
        ('cream','e9d7ae',.53,0,1,None),('edge','ccb388',.84,0,1,None),
        ('blue','264760',.36,.04,1,None),('peach','ca6030',.48,0,1,None),
        ('green','617343',.52,.04,1,None),('yellow','dba13f',.47,0,1,None),
        ('glass','a7c9c1',.18,.14,.11,None),('thick','a8bfaf',.15,.12,.26,None),
        ('orange','d67822',.2,.1,1,None),('pear','597d38',.16,.08,1,None),('plum','722d1f',.18,.1,1,None)]:
        material(M(name),'#'+c,rough=rough,metal=metal,tex=tex,alpha=alpha)
    for name in ['cover','spine','snack','ledger','marks']:
        material(M(name),'#ffffff',rough=.79 if name=='ledger' else .49,tex=M(name)+'.png')
def B(x,y,z,w,d,h,c,b=0,a=0):box((x,y,z),(w,d,h),M(c),rot=a,bevel=b)
def R(a,b,r,c,n=10,r2=None):rod(a,b,r,M(c),n=n,r2=r2)
def Z(x,y,z,h,r,c,n=12,r2=None):R((x,y,z),(x,y,z+h),r,c,n,r2)
def S(x,y,z,rx,ry,rz,c,n=10,k=5):ball((x,y,z),(rx,ry,rz),M(c),n=n,rings=k)
def disc(x,y,z,r,c):
    R((x-.002,y,z),(x+.002,y,z),r,c,10)
    B(x+.0025,y,z,.001,r*1.45,r*.25,'ink',a=(.73,0,0))
atlas={'cover':(4,2),'spine':(12,2),'marks':(3,4),'snack':(3,2),'ledger':(1,1)}
def printface(points,c,k,uv=((0,0),(1,0),(1,1),(0,1))):
    a,b=atlas[c];s=.007 if c!='spine' else .019
    coords=[((k%a+s+u*(1-2*s))/a,1-(k//a+1-s-v*(1-2*s))/b) for u,v in uv]
    face(points,M(c),uv=coords)
sq=[(-1,-1),(1,-1),(1,1),(-1,1)]
def label(x,y,z,w,h,k,c='marks',angle=0):
    printface([(x,y+u*w*cos(angle)*.5-v*h*sin(angle)*.5,z+v*h*cos(angle)*.5+u*w*sin(angle)*.5) for u,v in sq],c,k)
def point(x,y,z,u,v,theta=0):
    return x-v*cos(theta)-u*sin(theta),y+u*cos(theta)-v*sin(theta),z
def flat(x,y,z,w,d,k,c='marks',angle=0):
    printface([point(x,y,z,u*w*.5,v*d*.5,angle) for u,v in sq],c,k)
def wrap(x,y,z,r,h,k,a=0):
    for i in range(10):
        def p(u,v):
            q=2.66*(u-.5)+a
            return x+r*cos(q),y+r*sin(q),z+h*v
        uv=[(i/10,0),((i+1)/10,0),((i+1)/10,1),(i/10,1)]
        printface([p(u,v) for u,v in uv],'marks',k,uv)
def turn(x,y,z,profile,colors,n=14):
    rings=[[(x+r*cos(i*T/n),y+r*sin(i*T/n),z+h) for i in range(n)] for h,r in profile]
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        h=profile[j+1][0]-profile[j][0]
        dr=profile[j+1][1]-profile[j][1]
        N=[unit((h*cos(i*T/n),h*sin(i*T/n),-dr)) for i in range(n)]
        for i in range(n):
            face([a[i-1],a[i],b[i],b[i-1]],M(colors[j]),normals=[N[i-1],N[i],N[i],N[i-1]])
    face(rings[0][::-1],M(colors[0]));face(rings[-1],M(colors[-1]))

def carpentry():
    group('vshop_counter')
    # Recessed kick board, panelled wood end and heavy wooden writing rail.
    B(1.499,2.425,.064,.561,2.951,.128,'oak',.005)
    B(1.5,2.425,.146,.644,3.045,.048,'honey',.006)
    B(1.5,2.425,.94,.66,3.05,.074,'elm',.009)
    B(1.5,2.425,.897,.648,3.046,.026,'oak',.003)
    B(1.827,2.425,.934,.004,3.026,.009,'brass',.001)
    for y in [.938,1.87,2.88,3.912]:
        B(1.498,y,.536,.616,.053,.738,'honey',.005)
        B(1.805,y,.53,.038,.067,.757,'teal',.004)
        for z in [.262,.832]:
            disc(1.824,y,z,.006,'brass')
    for y in [.915,3.935]:
        B(1.497,y,.532,.514,.02,.578,'oak',.004)
        B(1.497,y+(.01 if y>2 else -.01),.532,.463,.01,.532,'honey',.002)
    # Cashier side, cabinet doors and cash drawer.
    B(1.77,1.408,.531,.063,.876,.725,'honey',.003)
    B(1.804,1.408,.532,.025,.793,.612,'oak',.005)
    B(1.816,1.408,.532,.011,.736,.579,'teal',.006)
    B(1.823,1.405,.563,.012,.562,.275,'brass',.003)
    label(1.8296,1.405,.563,.544,.258,8)
    for y in [1.191,1.626]:
        B(1.225,y,.42,.036,.428,.492,'teal',.005)
        B(1.203,y,.42,.013,.371,.433,'oxidized',.003)
        R((1.19,y,.55),(1.155+.017,y,.55),.015,'brass')
    B(1.221,1.408,.784,.044,.875,.206,'honey',.004)
    B(1.19,1.408,.784,.024,.826,.162,'oak',.004)
    R((1.18,1.317,.784),(1.18,1.499,.784),.01,'brass')
    for i,(y,w) in enumerate([(2.375,.938),(3.396,.964)]):
        B(1.235,y,.525,.028,w,.706,'oak')
        B(1.491,y,.523,.524,w,.024,'elm',.002)
        for z in [.194,.523,.867]:
            B(1.8,y,z,.05,w,.039,'teal',.003)
            B(1.825,y,z,.004,w,.006,'brass')
        for z in [.355,.693]:B(1.783,y,z,.004,w,.301,'glass')
        for j in range(6):
            Y=y+(j-2.5)*.149
            if i==0:
                packet(1.635+rng.uniform(-.02,.02),Y,.535,j%6,.122,.206)
                packet(1.417,Y,.535,(j+2)%6,.113,.224)
                packet(1.579,Y,.17,(j+1)%6,.128,.215)
            else:
                bottle(1.646,Y,.535,j%3,False)
                bottle(1.451,Y-.019,.535,(j+1)%3,False)
                packet(1.626,Y,.17,(j+4)%6,.125,.212)
    # Along the leading edge: short exposed chips in the brass strip.
    for i in range(27):
        B(1.8294,rng.uniform(.94,3.91),.934,.0007,rng.uniform(.005,.028),rng.uniform(.001,.006),'oak')

def packet(x,y,z,k,w=.109,h=.159):
    # Pinched, folded packaging. Brighter highlights at the sealed crimp.
    col=['maroon','blue','teal','maroon','peach','yellow'][k]
    tilt=rng.uniform(-.13,.13)
    left=[];right=[]
    for side in [-1,1]:
        prev=None
        for v,d,f in [(0,.004,.88),(.05,.02,.9),(.25,.039,.92),(.57,.034,.98),(.84,.018,1),(.95,.003,1),(1,.002,1)]:
            row=[]
            for j in range(7):
                u=j/3-1
                X=x+side*(d*(1-.65*abs(u)**2)+.0011*cos(18*v+j*3))+tilt*v*h
                row.append((X,y+u*f*w*.5+.003*sin(v*6+k),z+h*v+.001*(j%2)))
            if prev:
                for j in range(6):
                    P=[prev[j],prev[j+1],row[j+1],row[j]]
                    if side>0:printface(P,'snack',k,[(j/6,V),((j+1)/6,V),((j+1)/6,v),(j/6,v)])
                    else:face(P[::-1],M(col))
            if side>0:right.append(row)
            else:left.append(row)
            prev=row;V=v
    for j in [0,-1]:
        for i in range(6):
            face([left[i][j],right[i][j],right[i+1][j],left[i+1][j]],M(col))
            face([left[j][i],right[j][i],right[j][i+1],left[j][i+1]],M(col))

def bottle(x,y,z,k,hero=True):
    c=['orange','pear','plum'][k]
    profile=[(0,.027),(.009,.032),(.146,.032),(.156,.034),(.182,.03),(.212,.015),(.259,.012),(.269,.016)]
    turn(x,y,z,profile,[c]*7,20 if hero else 10)
    wrap(x,y,z+.052,.0329,.062,k,rng.uniform(-.65,.6))
    if hero:
        turn(x,y,z+.004,[(0,.0322),(.013,.0338),(.147,.0347),(.175,.0314),(.204,.016),(.259,.0128)],['thick']*5,20)
        Z(x,y,z+.264,.012,.0164,'tin',22)
        for i in range(18):
            a=i*T/18
            Z(x+.016*cos(a),y+.016*sin(a),z+.264,.01,.001,'cream',5)
        Z(x,y,z+.276,.001,.013,'maroon',20)
    else:Z(x,y,z+.262,.013,.016,'tin',10)

def projection(y,z,w,h,k):
    B(.071,y,z,.026,w+.033,h+.033,'oak',.003)
    B(.088,y,z,.008,w+.011,h+.011,'cream',.001)
    label(.093,y,z,w,h,k,'cover')
    for i in [-1,1]:
        for j in [-1,1]:disc(.094,y+i*(w-.01)/2,z+j*(h-.01)/2,.006,'brass')
def shelves():
    group('vshop_rental_shelves')
    B(.156,2.565,.238,.312,4.301,.476,'oak',.006)
    B(.031,2.565,1.394,.043,4.338,1.833,'oak')
    for j in range(5):
        y=.42+1.0725*j
        B(.207,y,1.169,.395,.045,2.338,'honey',.003)
        B(.41,y,1.185,.015,.05,2.318,'elm',.003)
        for h in [.269,1.027,1.891]:disc(.417,y,h,.004,'brass')
    for j in range(4):
        Y=.95625+j*1.0725
        for s in [-1,1]:
            B(.337,Y+s*.254,.254,.043,.491,.401,'teal',.005)
            B(.365,Y+s*.254,.254,.016,.425,.344,'oxidized',.003)
            B(.382,Y+s*.071,.354,.025,.081,.021,'brass',.004)
        for i in range(7):
            z=.478+i*.305
            if i in [2,3] and j in [0,2]:continue
            B(.224,Y,z,.353,1.042,.032,'honey',.002)
            B(.402,Y,z,.028,1.034,.043,'elm',.002)
            if i==6:continue
            if i==1 and j in [0,2]:
                projection(Y,1.237,.536,.804,0 if j==0 else 7)
                for s in [-1,1]:
                    for a in range(5):
                        spine(.295,Y+s*(.308+.04*a),z+.016,(a+9*j)%24)
                continue
            if j==3 and i in (0,1):
                for u in range(8):
                    packet(.28,Y+(u-3.5)*.12,z+.016,(u+3*i)%6,.112,.195+rng.uniform(-.025,.025))
                continue
            # Vary stock type between the bays: packs, spines, sleeves facing outward.
            if (i+j)%4==1:
                for u in range(6):
                    sleeve(.314,Y+(u-2.5)*.158,z+.016,(i*3+u)%8)
            elif (i+j)%5==2:
                for u in range(4):
                    cassette_stack(.292,Y+(u-1.5)*.24,z+.016,rng.randint(3,6))
            else:
                for u in range(24):
                    if rng.random()<.072:continue
                    spine(.279+rng.uniform(-.019,.014),Y+(u-11.5)*.041,z+.016,(u+j*6+i*3)%24)
    B(.214,2.564,2.331,.404,4.35,.038,'elm',.005)
    for y,k in [(.957,9),(3.1,7),(4.17,10)]:
        # Printed slips pinned across shelf fascia at different positions.
        z=1.886 if k!=9 else 1.901
        B(.412,y,z,.008,.433,.206,'edge',.002)
        label(.417,y,z,.429,.201,k)
        for s in [-1,1]:disc(.417,y+s*.189,z+.076,.006,'brass')
def spine(x,y,z,k):
    h=.214+.009*sin(k*.72)
    B(x,y,z+h*.5,.133,.038,h,'ink')
    label(x+.0672,y,z+h*.5,.0374,h-.004,k,'spine')
def sleeve(x,y,z,k):
    B(x,y,z+.107,.036,.142,.214,'ink',.003)
    label(x+.0185,y,z+.107,.14,.211,k,'cover')
def cassette_stack(x,y,z,n):
    for i in range(n):
        Y=y+rng.uniform(-.005,.005)
        Z=z+.035*i
        B(x,Y,Z+.0175,.131,.212,.035,'shell' if i%2 else 'ink')
        label(x+.0661,Y,Z+.0175,.033,.208,rng.randint(0,23),'spine',pi/2)
    flat(x,Y,z+n*.035+.0005,.127,.204,rng.randrange(8),'cover',pi/2)

def notebook(x,y,z):
    # Each page curls into the gutter. The printing follows the actual curvature.
    a=-.057
    B(x,y,z+.004,.267,.408,.008,'teal',.002,a)
    for j in range(4):
        B(x,y,z+.009+.003*j,.254,.399,.003,'edge' if j%2 else 'cream',0,a)
    for i in range(32):
        def p(q,b):
            v=(b-.5)*.251
            h=abs(q-.5)*2
            rise=.002+.006*cos(h*2)+.007*sin(pi*h)-.006*max(0,1-h*9)
            return point(x,y,z+.022+rise,(q-.5)*.396,v,a)
        u,v=i/32,(i+1)/32
        printface([p(u,0),p(v,0),p(v,1),p(u,1)],'ledger',0,[(u,0),(v,0),(v,1),(u,1)])
        for j in [0,1]:
            c,d=p(u,j),p(v,j)
            face([c,d,(*d[:2],z+.019),(*c[:2],z+.019)],M('edge'))
    # Short bookmark, wire clip and ballpoint with cap.
    B(x+.066,y-.006,z+.007,.206,.014,.0013,'maroon',0,-.07)
    for i in [-1,1]:
        R((x-.133,y-.138+.012*i,z+.032),(x-.079,y-.138+.012*i,z+.032),.0012,'tin',6)
    R((x-.133,y-.15,z+.032),(x-.133,y-.126,z+.032),.0012,'tin',6)
    P=(x+.046,y+.051,z+.035);Q=(x-.085,y+.122,z+.035)
    R(P,Q,.005,'cream',10)
    R(P,(x+.058,y+.044,z+.034),.005,'tin',8,.0008)
    R((x-.036,y+.095,z+.035),Q,.0061,'blue',10)
    R((x-.043,y+.092,z+.04),(x-.083,y+.114,z+.04),.0013,'brass',6)
def tickets(x,y,z):
    # Guillotine-cut ticket stack and narrow individually perforated stub edge.
    for j in range(11):
        B(x,y,z+.0015+.003*j,.068,.136,.003,'edge' if j%3==0 else 'cream',.0004,.074)
    flat(x,y,z+.0334,.135,.067,6,'marks',.074)
    for j in range(2):
        X=x+.104+.016*j; Y=y+.009*j;a=-.26+.28*j
        B(X,Y,z+.0015+.003*j,.069,.137,.003,'edge',.001,a)
        flat(X,Y,z+.0033+.003*j,.135,.067,6,'marks',a)
    # Pad, lid, and lacquered stamp grip.
    B(x-.124,y,z+.011,.092,.125,.022,'tin',.005,-.125)
    B(x-.124,y,z+.023,.082,.116,.003,'maroon',.001,-.125)
    B(x-.145,y+.084,z+.009,.092,.125,.015,'tin',.002,-.23)
    B(x-.137,y+.228,z+.009,.059,.059,.018,'oak',.003)
    turn(x-.137,y+.228,z+.018,[(0,.023),(.014,.024),(.04,.014),(.061,.017),(.074,.026),(.089,.022),(.093,.014)],['honey','oak','oak','honey','honey','elm'],20)
    # Brass bell with a slim push-button stem.
    X=x+.029;Y=y+.239
    turn(X,Y,z,[(0,.069),(.011,.071),(.02,.067),(.024,.059),(.043,.055),(.06,.039),(.067,.016),(.07,.011)],
         ['ink','ink','brass','brass','brass','brass','brass'],28)
    Z(X,Y,z+.068,.014,.0042,'tin',10)
    Z(X,Y,z+.081,.005,.023,'brass',20)
def vhs(x,y,z,a):
    def p(u,v,h):return point(x,y,z+h,u,v,a)
    def b(u,v,h,w,d,t,c,bev=0):B(*p(u,v,h),d,w,t,c,bev,a)
    b(0,0,.0125,.187,.103,.025,'ink',.003)
    b(0,.043,.022,.187,.017,.008,'shell',.001)
    b(0,0,.025,.061,.053,.001,'shell',.0003)
    flat(x,y,z+.0257,.058,.039,11,'marks',a)
    for j in range(7):b(0,-.035-.0017*j,.0252,.177,.0008,.001,'shell')
    for i in [-1,1]:
        b(i*.059,0,.0254,.055,.047,.001,'shell')
        b(i*.059,0,.0262,.05,.041,.001,'ink')
        for radius,h,col in [(.019,.0268,'shell'),(.014,.0272,'cream'),(.011,.0275,'edge'),(.0075,.0278,'ink')]:
            X,Y,H=p(i*.059,0,h);Z(X,Y,H,.00042,radius,col,22)
        for j in range(8):
            theta=j*pi/4
            X,Y,H=p(i*.059+.0101*sin(theta),.0101*cos(theta),.0281)
            Z(X,Y,H,.00065,.0013,'cream',6)
        b(i*.059,0,.029,.052,.044,.001,'thick',.00035)
        for j in [-1,1]:
            X,Y,H=p(i*.088,j*.033,.0251)
            Z(X,Y,H,.001,.0018,'shell',6)
def sweets(x,y,z,k):
    # Slightly flared heavy glass, red lid. Wrapped sweets have individual twists.
    turn(x,y,z,[(0,.073),(.012,.083),(.026,.085),(.192,.085),(.218,.065),(.232,.067),(.245,.071)],
         ['thick','thick','glass','glass','thick','maroon'],24)
    Z(x,y,z+.244,.007,.071,'maroon',24)
    Z(x,y,z+.251,.002,.05,'maroon',24)
    wrap(x,y,z+.103,.0858,.063,3+k,-.055)
    for layer in range([6,4,5][k]):
        for j in range(6):
            a=T*j/6+layer*.53
            X=x+.052*cos(a);Y=y+.052*sin(a)
            Z0=z+.029*layer+.03+rng.uniform(-.003,.003)
            c=rng.choice([['teal','blue','cream'],['yellow','maroon','peach'],['maroon','peach','cream']][k])
            B(X,Y,Z0,.028,.031,.022,c,.005,(.12,.06,a))
            for s in [-1,1]:
                R((X-.014*s*sin(a),Y+.014*s*cos(a),Z0),(X-.021*s*sin(a),Y+.021*s*cos(a),Z0+.002),.002,c,5,.008)
        B(x,y,z+.03+.029*layer,.044,.031,.022,'cream',.003,layer*.49)
def top_goods():
    group('vshop_counter')
    z=counter_z
    X,Y=1.521,1.164
    tickets(X,Y,z)
    notebook(1.609,1.746,z)
    # Folded price card faces arriving customers.
    for x,y,k in [(1.721,2.14,7),(1.711,3.708,10)]:
        B(x,y,z+.013,.112,.232,.026,'honey',.004)
        B(x,y,z+.087,.007,.235,.124,'edge',.002)
        label(x+.0042,y,z+.087,.23,.118,k)
        for i in [-1,1]:disc(x+.005,y+.104*i,z+.137,.003,'brass')
    # Two returns with their sleeves and an exposed cassette.
    for j in range(3):
        a=-.084+j*.036
        B(1.463,2.405,z+.017+.036*j,.148,.214,.035,'ink',.003,a)
        flat(1.463,2.405,z+.0351+.036*j,.141,.211,(j+1)%8,'cover',pi/2+a)
        label(1.539,2.405,z+.017+.036*j,.031,.207,j+1,'spine',pi/2)
    vhs(1.671,2.396,z,-.135)
    vhs(1.376,2.142,z,.205)
    # Enamel mug and pens on the attendant side, inverted rebate stamp.
    x,y=1.301,1.681
    turn(x,y,z,[(0,.035),(.007,.04),(.093,.042),(.096,.046),(.099,.044),(.098,.04),(.012,.036)],
         ['cream','cream','blue','blue','blue','edge'],22)
    for j in range(12):
        def h(k):return x,y+.039+.029*sin(pi*k/12),z+.054+.029*cos(pi*k/12)
        R(h(j),h(j+1),.004,'cream',6)
    for j in range(5):
        q=j*2.4
        R((x,y,z+.023),(x+.045*cos(q),y+.045*sin(q),z+.178+.027*sin(q)),.004,['blue','maroon','yellow','ink','oak'][j],7)
    for j in range(3):sweets(1.678+[0,-.043,.01][j],2.695+.206*j,z,j)
    for j in range(4):
        packet(1.327,2.695+.157*j,z,(j+1)%6,.145,.207+.03*sin(j*2.01))
    for j in range(5):
        bottle(1.317+.109*(j%2),3.353+.111*j,z,j%3,True)
    for j in range(3):bottle(1.624+.042*(j%2),3.309+.095*j,z,(j+2)%3,True)
def build():
    rng.seed(971018)
    declare();carpentry();shelves();top_goods()
