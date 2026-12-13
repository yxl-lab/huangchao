"""A rented room above the hall, 1997. Original non-narrative domestic set.
All modelling dimensions below are local metres above the upstairs floor.
Prints and hand-drawn textile repeats are generated in loft_art.py.
"""
from craft import *
import math
from random import Random
FLOOR=3.40
def P(p):return (p[0],p[1],FLOOR+p[2])
def M_(m):return 'loft_'+m
def B(x,y,z,w,d,h,m,b=0,a=0):box(P((x,y,z)),(w,d,h),M_(m),a,b)
def L(a,b,r,m,n=8,end=None):rod(P(a),P(b),r,M_(m),n,end)
def S(x,y,z,w,d,h,m,n=12,k=6,a=0):ball(P((x,y,z)),(w,d,h),M_(m),n,k,a)
def G(name):
    # Join related static meshes while keeping the radio independently editable.
    tag=int(name[:2])
    merger={2:'01_curtains',4:'03_bedframe',5:'03_bedframe',6:'03_bedframe',
            11:'10_washstand',13:'12_hooks',15:'14_wardrobe',16:'14_wardrobe'}
    group('Loft_'+merger.get(tag,name))
def palette():
    for name,col,t,r,mt in [
        ('elm','f8dcac','wood',.48,.01),('teak','b28e75','wood',.46,0),
        ('walnut','826253','wood',.42,.03),('pine','ffd6a5','wood',.62,0),
        ('lacquer','b26042','wood',.41,.02),('paper','e6ddc0',None,.87,0),
        ('starch','f2e8cd',None,.73,0),('clay','ab5132',None,.75,0),
        ('jade','486650',None,.58,.02),('mint','66917b',None,.43,.13),
        ('padded','adac9b','fabric',.88,0),('indigo','678198','fabric',.9,0),
        ('ochre','e4a673','fabric',.78,0),('olive','887f63',None,.8,0),
        ('stone','aeaa91',None,.54,.04),('ebony','262626',None,.44,.13),
        ('red','a94031',None,.32,.17),('cobalt','204670',None,.31,.12),
        ('enamel','efe9d7',None,.26,.12),('porcelain','e4e3d6',None,.18,.04),
        ('steel','7e847e',None,.39,.69),('shine','c1c4bf',None,.22,.77),
        ('bronze','ab8456',None,.39,.52),('iron','493f34',None,.69,.55),
        ('leather','6a3e2c',None,.54,0),('vinyl','2f3432',None,.57,.03),
        ('pickle','b8a46d',None,.52,0),('persimmon','ce6327',None,.46,0),
        ('tea','855133',None,.17,.09),('glass','91b1b1',None,.19,.48),
        ('heater','c8bda2',None,.49,.33),('wine','7a3836',None,.82,0),
        ('silver','a7b1a8',None,.24,.48),('strap','9b8752',None,.64,0)]:
        material(M_(name),'#'+col,r,mt,tex=t)
    for n in ['bloom','window','linen','print','calendar']:
        material(M_(n),rough=.91 if n not in ('print','calendar') else .63,tex='loft_'+n+'.png')

def label(c,right,up,k):
    xy=[(0,0),(1,0),(1,1),(0,1)]
    ps=[P(add(c,add(mul(right,u-.5),mul(up,v-.5)))) for u,v in xy]
    if isinstance(k,int):
        mat='print'
        xy=[((k%3+.007+.986*u)/3,1-(k//3+.993-.986*v)/4) for u,v in xy]
    else:mat=k
    face(ps,M_(mat),xy)
def pipe(path,r,m,n=5):
    side=(0,0,1)
    for i,p in enumerate(path):
        t=unit(sub(path[min(i+1,len(path)-1)],path[max(0,i-1)]))
        if abs(sum(t[k]*side[k] for k in range(3)))>.949:side=(1,0,0)
        b=unit(cross(t,side));side=cross(b,t)
        ns=[add(mul(side,cos(j*tau/n)),mul(b,sin(j*tau/n))) for j in range(n)]
        ring=[add(P(p),mul(nor,r)) for nor in ns]
        if i:
            for j in range(n):
                face([old[j-1],old[j],ring[j],ring[j-1]],M_(m),normals=[prev[j-1],prev[j],ns[j],ns[j-1]])
        old,prev=ring,ns
def lathe(x,y,z,rows,m,n=24):
    for i,(r,h) in enumerate(rows):
        ring=[P((x+r*cos(j*tau/n),y+r*sin(j*tau/n),z+h)) for j in range(n)]
        if i:
            dr,dh=r-rows[i-1][0],h-rows[i-1][1]
            ns=[unit((dh*cos(j*tau/n),dh*sin(j*tau/n),-dr)) for j in range(n)]
            mat=M_(m if type(m)==str else m[i-1])
            for j in range(n):
                face([old[j-1],old[j],ring[j],ring[j-1]],mat,normals=[ns[j-1],ns[j],ns[j],ns[j-1]])
        else:face(ring[::-1],M_(m if type(m)==str else m[0]))
        old=ring
    face(old,M_(m if type(m)==str else m[-1]))
def grid(fn,nx,ny,m,u=1,v=1,flip=False):
    pts=[[P(fn(i/nx,j/ny)) for i in range(nx+1)] for j in range(ny+1)]
    normals=[]
    for j in range(ny+1):
        row=[]
        for i in range(nx+1):
            a=sub(pts[j][min(i+1,nx)],pts[j][max(0,i-1)])
            b=sub(pts[min(j+1,ny)][i],pts[max(0,j-1)][i])
            row.append(unit(cross(b,a) if flip else cross(a,b)))
        normals.append(row)
    for j in range(ny):
        for i in range(nx):
            corners=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if flip:corners.reverse()
            face([pts[r][c] for r,c in corners],M_(m),[(u*c/nx,v*r/ny) for r,c in corners],
                normals=[normals[r][c] for r,c in corners])

def curtains():
    G('01_curtains')
    L((.53,.195,2.72),(5.27,.195,2.72),.018,'teak',14)
    for x in (.535,5.265):
        S(x,.195,2.72,.047,.043,.043,'walnut')
    for x in (.66,2.88,5.14):
        L((x,.006,2.655),(x,.198,2.723),.013,'bronze')
        B(x,.014,2.655,.083,.018,.12,'teak',.005)
    for s,anchor in [(1,.58),(-1,5.22)]:
        # Gather pleats toward the sash and let them relax toward the hem.
        def pt(u,v):
            knot=math.exp(-((v-.405)/.237)**2)
            phase=tau*(u*9+.025*sin(12*u+5*v)+.054*(1-v)*sin(5*v+14*u))
            span=1.24-(.76*knot+.052*sin(5*v))*(1 if s==1 else .85)
            x=anchor+s*(u*span+.18*knot+.012*sin(phase*.5)*sin(pi*v))
            y=.194+.023*(1-v)+(.066-.022*knot)*sin(phase)+.014*sin(phase*2)+.014*cos(22*u-4*v)
            z=.393+2.291*v+(.023*sin(57*u)+.015*cos(29*u))*(1-v)
            return x,y,z
        grid(pt,104,19,'window',2.87,4.88,flip=s==1)
        for j in range(11):
            p=pt(j/10,1)
            X=p[0]
            L(p,(X,.195,2.687),.008,'heater',5)
            pipe([(X,.195+.034*cos(tau*i/12),2.72+.034*sin(tau*i/12)) for i in range(13)],.0037,'bronze')
        for v in (.012,.975):
            pipe([pt(i/88,v) for i in range(89)],.0024,'strap',4)
        x0=pt(0,.405)[0];x1=pt(1,.405)[0]
        for z in (1.294,1.316):
            pipe([(x0+(x1-x0)*j/24,.226+.042*sin(pi*j/24),z-.045*sin(pi*j/24)) for j in range(25)],.012,'strap')
        block(anchor+s*.607,.167,1.36,.333)
    # Close two unwalkable pockets behind the bed and washstand.
    block(.95,.336,1.9,.672)
    block(5.674,.334,.65,.668)
    G('02_radiator')
    for i in range(18):
        x=2.075+.098*i
        B(x,.107,.402,.056,.15,.582,'heater',.021)
        B(x,.178,.395,.027,.046,.431,'heater',.011)
        for z in (.165,.632):B(x,.115,z,.077,.156,.096,'heater',.017)
    for z in (.165,.632):
        L((1.989,.112,z),(3.858,.112,z),.033,'heater',10)
        L((3.812,.112,z),(4.096,.112,z),.016,'heater',8)
    L((4.098,.109,.021),(4.098,.109,2.997),.019,'heater',10)
    L((3.954,.105,.627),(3.954,.177,.681),.012,'bronze')
    S(3.954,.173,.679,.042,.013,.036,'red')
    block(2.992,.112,2.29,.223)

def bed():
    G('03_bedframe')
    block(.885,2.082,1.606,2.27)
    for x in (.194,1.533):
        for y in (1.094,3.104):
            h=.894 if y>2 else .465
            B(x,y,h/2,.071,.071,h,'teak',.007)
            if h>.8:S(x,y,h,.046,.046,.046,'walnut')
        B(x,2.095,.292,.051,2.047,.134,'teak',.005)
    for y in (1.096,3.106):B(.863,y,.295,1.37,.052,.142,'teak',.004)
    for z in (.536,.84):B(.863,3.106,z,1.356,.064,.081,'teak',.006)
    for i in range(14):
        x=.275+i*.09
        L((x,3.107,.516),(x,3.107,.846),.014,'walnut',8)
        S(x,3.107,.702,.018,.018,.058,'elm',8,4)
    B(.863,2.085,.368,1.378,2.024,.064,'walnut',.007)
    B(.863,2.064,.445,1.374,2.028,.131,'linen',.038)
    for x in (.178,1.55):
        for z in (.414,.482):L((x,1.082,z),(x,3.049,z),.004,'paper',5)
    # Linen case with plump middle and compressed stitched edges.
    G('04_pillowcases')
    for x,y,a in [(.531,2.793,.058),(1.184,2.838,-.092)]:
        def pillow(u,v,t=1):
            X,Y=(u-.5)*.608,(v-.5)*.412
            h=(max(0,sin(pi*u)*sin(pi*v)))**.42
            fold=.006*sin(44*u+7*v)*cos(12*v)*h+.009*sin(6*u-12*v)*h
            return (x+X*cos(a)-Y*sin(a),y+Y*cos(a)+X*sin(a),
                .551+.008*sin(3*u+v*7)+h*(.097 if t==1 else -.039)+fold)
        grid(pillow,24,16,'linen',1.23,.87)
        grid(lambda u,v:pillow(u,v,-1),14,9,'linen',1.23,.87,True)
        for s in (0,1):
            pipe([pillow(i/20,s) for i in range(21)],.0032,'stone',4)
            pipe([pillow(s,i/20) for i in range(21)],.0032,'stone',4)
    G('05_eiderdown')
    def blanket(u,v):
        # The cover drops over both bed rails and bunches at the foot.
        side=max(0,abs(u-.5)-.379)/.121
        foot=max(0,.134-v)/.134
        X=.863+(u-.5)*1.787-(.137 if u>.5 else -.137)*side**1.45
        X+=.017*sin(12*v+5*u)+.012*side*sin(23*v)
        Y=.966+v*1.586-.019*foot**1.29+.019*sin(11*u+3*v)+.012*cos(22*u)
        Z=.584+.012*cos(12*u+9*v)+.016*sin(14*v-8*u)+.013*sin(49*u+12*v)*sin(pi*v)
        Z+=.011*sin(43*v+5*sin(13*u))+.012*sin(21*u-7*v)*cos(10*v)
        Z+=.013*(sin(8*pi*v)*sin(8*pi*u))**2
        Z-=.248*side**1.43+.203*foot**1.32-.08*side*foot
        Z+=.054*math.exp(-((v-.965)/.061)**2)
        return X,Y,Z
    grid(blanket,62,69,'bloom',2.82,2.45)
    grid(lambda u,v:add(blanket(u,v),(0,0,-.038)),62,69,'linen',2.92,2.63,True)
    def reveal(u,v):
        X,Y,Z=blanket(u,.86+.14*v)
        return X,Y,Z+.013+.026*sin(pi*v)
    grid(reveal,62,9,'linen',3.2,.43)
    for i in (0,1):
        for swap in (0,1):
            def rim(t,l):
                p=blanket(i,t) if not swap else blanket(t,i)
                return add(p,(0,0,-.038*l))
            grid(rim,45,1,'wine',2.2,.1)
            pipe([rim(j/61,0) for j in range(62)],.0036,'paper',4)
    # A pair of worn house shoes, exposed under the footboard.
    for i,(x,y,a) in enumerate([(1.831,1.276,-.41),(1.895,1.568,-.07)]):
        S(x,y,.019,.144,.056,.018,'vinyl',15,5,a)
        S(x-.045*cos(a),y-.045*sin(a),.045,.083,.054,.043,'ochre',14,6,a)
    block(1.853,1.426,.35,.46)
    G('06_bedside')
    x,y=1.953,2.921
    for dx in (-.19,.19):
        for dy in (-.187,.187):
            B(x+dx,y+dy,.038,.057,.057,.076,'walnut',.005)
    B(x,y,.282,.501,.487,.499,'walnut',.009)
    B(x,y,.562,.545,.52,.062,'elm',.008)
    for i in range(2):
        B(x,y-.25,.177+i*.229,.458,.037,.216,'teak',.004)
        L((x-.071,y-.269,.194+i*.229),(x+.071,y-.269,.194+i*.229),.013,'bronze',9)
    block(x,y,.55,.53)
    # Goose-neck desk light.
    lathe(x+.082,y+.066,.594,[(.101,0),(.104,.009),(.096,.026),(.057,.04),(.027,.043)],'mint')
    pipe([(x+.082+.127*sin(t*pi)*.55-.19*t*t,y+.066,.635+.64*t-.26*t**3) for t in [i/22 for i in range(23)]],.011,'steel',7)
    lathe(x-.108,y+.066,.849,[(.125,0),(.124,.009),(.054,.112),(.045,.139),(.032,.165)],'mint')
    L((x-.108,y+.066,.84),(x-.108,y+.066,.852),.113,'paper',24)
    S(x-.108,y+.066,.852,.038,.038,.048,'enamel')
    book(1.891,2.799,.593,.168,.228,.024,.13,3,'wine')
    for x in (1.823,1.909):
        pipe([(x+.038*cos(i*tau/18),2.799+.027*sin(i*tau/18),.625) for i in range(19)],.002,'bronze',4)
    L((1.86,2.799,.625),(1.873,2.799,.625),.002,'bronze',5)
    L((1.786,2.799,.625),(1.903,2.85,.637),.002,'bronze',5)
    L((1.946,2.799,.625),(1.833,2.85,.637),.002,'bronze',5)

def book(x,y,z,w,d,h,a,index,cover='teak',side=1):
    B(x,y,z+h/2,w,d,h,'paper',.001,a)
    for t in (0,h):B(x,y,z+t,w+.004,d+.006,.0022,cover,0,a)
    B(x-side*w*.5*cos(a),y-side*w*.5*sin(a),z+h/2,.006,d,h,cover,.001,a)
    label((x,y,z+h+.0014),(side*w*cos(a),side*w*sin(a),0),(-side*d*sin(a),side*d*cos(a),0),index)
def sheet(x,y,z,w,d,a,index):
    B(x,y,z,w,d,.0014,'paper',0,a)
    label((x,y,z+.00085),(-w*cos(a),-w*sin(a),0),(d*sin(a),-d*cos(a),0),index)

def chair(x,y,a,back=True):
    def xy(u,v):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
    c=.176 if back else .141
    for i in (-1,1):
        for j in (-1,1):
            X,Y=xy(i*c,j*c)
            h=.84 if back and j>0 else .427
            B(X,Y,h/2,.04,.04,h,'teak',.003,a)
        X,Y=xy(i*c,0)
        B(X,Y,.212,.028,c*2,.036,'walnut',.003,a)
        B(X,Y,.389,.031,c*2,.055,'teak',.003,a)
        X,Y=xy(0,i*c)
        B(X,Y,.158,c*2,.024,.031,'teak',.003,a)
        B(X,Y,.369,c*2,.024,.053,'teak',.003,a)
    B(x,y,.432,c*2+.081,c*2+.072,.036,'elm',.007,a)
    if back:
        for i in range(4):
            X,Y=xy(.08*(i-1.5),c)
            B(X,Y,.626,.031,.019,.355,'teak',.003,a)
        X,Y=xy(0,c)
        B(X,Y,.802,.401,.033,.108,'teak',.008,a)
    block(x,y,c*2+.1,c*2+.1)

def radio():
    G('08_radio')
    # Escutcheon looks into room (+Y). Dial at world (3.51,.73,4.26).
    x,y=3.436,.625
    for i in (-1,1):
        B(x+i*.146,y,.77,.051,.121,.018,'ebony',.002)
    B(x,y,.881,.421,.171,.206,'leather',.01)
    B(x,y+.088,.88,.413,.016,.192,'vinyl',.004)
    for dx in (-.204,.204):
        B(x+dx,y+.095,.878,.006,.006,.183,'bronze')
    for z in (.787,.974):B(x,y+.095,z,.407,.006,.006,'bronze')
    label((x-.001,.722,.941),(-.394,0,0),(0,0,.047),0)
    label((x-.068,.722,.853),(-.254,0,0),(0,0,.112),8)
    for i in range(4):
        B(x+.13,.723,.808+.008*i,.12,.004,.003,'steel')
    for X in (3.524,3.599):
        L((X,.722,.865),(X,.739,.865),.026,'shine',20)
        L((X,.739,.865),(X,.747,.865),.022,'ebony',20)
        L((X,.748,.865),(X-.009,.748,.881),.0017,'starch',5)
        for j in range(11):
            a=.076*pi*j+.12*pi
            L((X+.029*cos(a),.722,.865+.029*sin(a)),(X+.032*cos(a),.722,.865+.032*sin(a)),.0009,'paper',4)
    for i in range(5):
        B(3.322+i*.044,.658,.993,.031,.048,.021,'enamel' if i else 'red',.003)
    for X in (x-.18,x+.18):
        B(X,.565,1.012,.016,.023,.083,'vinyl',.002)
        L((X,.556,.96),(X,.58,.96),.012,'shine',9)
    B(x,.565,1.052,.362,.025,.022,'vinyl',.004)
    B(x,.581,1.051,.308,.003,.005,'steel')
    L((3.622,.584,.976),(3.395,.545,1.239),.005,'shine',8)
    L((3.395,.545,1.239),(3.138,.501,1.537),.0028,'shine',6)
    S(3.138,.501,1.537,.006,.006,.006,'steel',7,4)
    # One rewound cassette, loose on the desk.
    B(3.481,.827,.769,.107,.069,.014,'vinyl',.002)
    label((3.481,.839,.7762),(-.096,0,0),(0,-.023,0),4)
    for X in (3.46,3.502):
        L((X,.819,.775),(X,.819,.777),.013,'starch',12)
        L((X,.819,.7769),(X,.819,.7777),.007,'ebony',9)

def writing():
    G('07_desk')
    x,y=2.982,.584
    B(x,y,.738,1.832,.673,.046,'elm',.006)
    B(x,y,.705,1.81,.641,.037,'teak',.005)
    for i in (-1,1):
        for j in (-1,1):
            B(x+i*.848,y+j*.256,.35,.061,.062,.7,'teak',.006)
    for xx in (2.126,2.583,3.823):
        B(xx,y,.631,.033,.573,.145,'teak',.003)
    B(2.362,.58,.406,.481,.542,.586,'walnut',.006)
    for j in range(4):
        Y=.866 if j!=1 else .903
        z=.194+j*.143
        B(2.359,Y,z,.434,.051,.13,'teak',.005)
        B(2.359,Y+.026,z,.398,.01,.091,'elm',.004)
        if j==1:B(2.359,.861,z,.423,.038,.115,'elm')
        L((2.359,Y+.029,z),(2.359,Y+.058,z),.012,'bronze')
        S(2.359,Y+.059,z,.018,.009,.018,'bronze',8,4)
    for j in range(2):
        X=2.917+.581*j
        B(X,.844,.628,.563,.045,.136,'teak',.006)
        for i in (-1,1):L((X+.058*i,.868,.626),(X+.058*i,.898,.626),.006,'bronze')
        L((X-.066,.898,.626),(X+.066,.898,.626),.009,'bronze')
    block(x,y,1.86,.69)
    chair(2.831,1.345,.245)
    # Letters, a diary, music exercise pages and tin pencil cup.
    sheet(3.063,.614,.7628,.238,.188,.036,2)
    sheet(3.036,.736,.765,.223,.168,-.092,1)
    sheet(2.591,.673,.7628,.216,.304,.03,7)
    sheet(2.776,.652,.7642,.164,.253,-.096,7)
    book(2.304,.696,.762,.155,.211,.018,.063,10,'strap',-1)
    book(2.287,.684,.783,.158,.206,.022,-.104,6,'jade',-1)
    L((3.168,.82,.768),(3.211,.662,.768),.005,'ebony',9)
    L((3.168,.82,.768),(3.16,.849,.768),.006,'bronze',9)
    lathe(2.427,.413,.762,[(.046,0),(.051,.004),(.053,.106),(.051,.112),(.049,.106),(.046,.016)],'steel',16)
    for j in range(7):
        a=j*2.4
        p=2.427+.012*cos(a),.413+.012*sin(a),.78
        q=2.427+.057*cos(a),.413+.061*sin(a),.947+.032*sin(2*a)
        L(p,q,.004,['red','teak','cobalt','ebony'][j%4],6)
        L(q,(q[0]+.004*cos(a),q[1]+.004*sin(a),q[2]+.009),.004,'pine',6,.0006)
    # An enamel alarm clock faces the room.
    x,y=2.763,.402
    L((x,y,.788),(x,y,.822),.026,'bronze')
    B(x,y,.77,.124,.066,.018,'red',.005)
    L((x,y-.033,.855),(x,y+.033,.855),.078,'red',22)
    L((x,y+.033,.855),(x,y+.041,.855),.069,'bronze',24)
    L((x,y+.041,.855),(x,y+.043,.855),.066,'paper',24)
    for i in range(12):
        t=tau*i/12
        L((x+.051*cos(t),y+.044,.855+.051*sin(t)),(x+.061*cos(t),y+.044,.855+.061*sin(t)),.0018,'ebony',4)
    L((x,y+.045,.855),(x-.041,y+.045,.851),.0026,'ebony',5)
    L((x,y+.046,.855),(x-.048,y+.046,.881),.0016,'red',5)
    for s in (-1,1):
        S(x+.047*s,y,.923,.03,.026,.017,'red')
        L((x+.023*s,y,.903),(x+.047*s,y,.925),.005,'bronze')
    radio()

def cup(x,y,z):
    lathe(x,y,z,[(.036,0),(.043,.007),(.046,.091),(.048,.097),(.043,.099),(.042,.09),(.039,.012)],
          ['enamel','enamel','cobalt','cobalt','enamel','enamel'],20)
    pipe([(x+.043+.031*sin(i*pi/14),y,z+.053+.031*cos(i*pi/14)) for i in range(15)],.005,'enamel',6)
def thermos(x,y,z,mat='red'):
    lathe(x,y,z,[(.067,0),(.08,.012),(.081,.039),(.078,.046),(.079,.304),(.081,.311),
        (.076,.323),(.049,.352),(.046,.372),(.051,.379),(.051,.414),(.046,.418)],
        ['vinyl','vinyl','shine',mat,'shine',mat,mat,'bronze','starch','enamel','enamel'],24)
    pipe([(x+.076,y,z+.266),(x+.119,y,z+.258),(x+.133,y,z+.218),
          (x+.121,y,z+.112),(x+.076,y,z+.102)],.012,'vinyl',7)
    for i in range(7):
        a=tau*i/7
        S(x+.019*cos(a),y+.078,z+.18+.026*sin(a),.012,.002,.014,'paper',7,3)
    S(x,y+.082,z+.181,.009,.001,.009,'bronze',7,3)
def rice(x,y,z,k):
    lathe(x,y,z,[(.039,0),(.039,.012),(.05,.02),(.073,.05),(.075,.064),(.072,.066),(.069,.062),(.05,.024)],
          ['cobalt','porcelain','porcelain','porcelain','cobalt','porcelain','porcelain'],24)
    for i in range(10):
        a=i*tau/10
        S(x+.062*cos(a),y+.062*sin(a),z+.034,.0032,.007,.007,'cobalt',6,3,a)
    S(x,y,z+.059,.071,.07,.024,'starch')
    for i in range(95):
        a=i*2.4
        r=.068*sqrt(i/95)
        t=k.uniform(0,pi)
        S(x+r*cos(a),y+r*sin(a),z+.059+.024*sqrt(1-r*r/.0049)+k.uniform(-.001,.002),.0051,.0022,.0023,'starch' if i%5 else 'paper',5,3,t)
def supper():
    G('09_supper')
    x,y=3.97,2.567
    z=.737
    B(x,y,z-.022,1.145,.862,.044,'teak',.011)
    B(x,y,z+.001,1.142,.858,.009,'elm',.003)
    for s in (-1,1):
        B(x+.547*s,y,.683,.033,.803,.052,'walnut',.004)
        B(x,y+.399*s,.683,1.082,.033,.052,'walnut',.004)
        for q in (-1,1):
            Y=y+s*(.308+.014*q)
            L((x+.449*q,Y,.017),(x-.436*q,Y,.695),.016,'mint',10)
            L((x+.449*q,Y,.017),(x+.422*q,Y,.038),.019,'vinyl',9)
        L((x,y+.281*s,.358),(x,y+.346*s,.358),.023,'bronze',8)
        L((x+s*.431,y-.306,.03),(x+s*.431,y+.31,.03),.016,'mint',8)
    block(x,y,1.15,.88)
    chair(3.813,3.249,-.082,False)
    chair(4.286,1.859,-.242,False)
    # Hand meal for two: glazed rice bowls, preserved vegetables, tea & fruit.
    r=Random(5197);z=.743
    thermos(4.339,2.339,z)
    cup(3.621,2.78,z)
    L((3.621,2.78,z+.055),(3.621,2.78,z+.057),.04,'tea',20)
    for X,Y in [(3.879,2.813),(4.092,2.323)]:rice(X,Y,z,r)
    for s in (-1,1):
        for k in (-1,1):
            dx=.0071*k
            L((x+.239*s+dx,y+.116*s,z+.004),(x+.215*s+dx,y+.343*s,z+.004),.0026,'walnut',7,.004)
    for X,Y in [(3.809,2.507),(4.094,2.605)]:
        lathe(X,Y,z,[(.068,0),(.094,.009),(.127,.028),(.126,.033),(.101,.021),(.064,.011)],
            ['enamel','enamel','cobalt','enamel','enamel'],22)
    for i in range(43):
        t=i*2.4
        rr=.089*sqrt(i/43)
        S(3.809+rr*cos(t),2.507+rr*sin(t),z+.039-.012*rr/.089,.036,.008,.008,
          r.choice(['pickle','pickle','jade','olive']),7,3,r.uniform(0,tau))
    for i in range(17):
        t=i*2.4
        rr=.078*sqrt(i/17)
        S(4.094+rr*cos(t),2.605+rr*sin(t),z+.036,.027,.019,.018,
          'persimmon' if i%2 else 'pickle',7,4,r.uniform(0,tau))
    for i in range(2):
        S(3.524+.067*i,2.269+.038*i,z+.033,.041,.04,.034,'persimmon',12,6)
        L((3.524+.067*i,2.269+.038*i,z+.066),(3.526+.067*i,2.275+.038*i,z+.074),.004,'jade',5)
    sheet(4.321,2.807,z+.001,.15,.106,-.31,5)

def wash():
    G('10_washstand')
    # Tubular green stand with a rolled enamel basin, rack and cloth towel.
    x,y=5.686,1.188
    block(5.648,1.183,.675,.951)
    for i in (-1,1):
        for j in (-1,1):
            a=x+.184*i
            b=y+.237*j
            L((a,b,.014),(a,b,.796),.014,'mint',10)
            L((a,b,.001),(a,b,.04),.016,'vinyl')
        for z in (.195,.719):
            L((x-.187,y+i*.237,z),(x+.187,y+i*.237,z),.011,'mint')
            L((x+i*.184,y-.239,z),(x+i*.184,y+.239,z),.011,'mint')
        L((x+.184,y+i*.237,.79),(x+.184,y+i*.237,1.684),.014,'mint')
        S(x+.184,y+i*.237,1.686,.021,.021,.021,'shine',9,4)
    B(x,y,.198,.392,.481,.025,'mint',.006)
    B(x+.088,y,.302,.133,.24,.188,'paper',.006)
    label((x+.02,y,.302),(0,-.233,0),(0,0,.18),9)
    B(x+.189,y,1.347,.021,.428,.527,'mint',.007)
    B(x+.169,y,1.347,.017,.374,.485,'glass',.005)
    for z in (1.092,1.599):
        B(x+.167,y,z,.033,.413,.023,'heater',.005)
    L((x+.184,y-.24,1.645),(x+.184,y+.24,1.645),.014,'mint')
    B(x+.118,y,1.003,.172,.571,.026,'mint',.004)
    B(x+.039,y,1.019,.013,.566,.031,'mint',.003)
    cup(x+.086,y-.149,1.017)
    for i in (-1,1):
        a=y-.149+i*.015
        L((x+.085,a,1.043),(x+.065,a+.04*i,1.223),.005,'red' if i>0 else 'mint')
        B(x+.065,a+.039*i,1.219,.015,.012,.032,'paper',.003)
    B(x+.103,y+.123,1.031,.096,.147,.022,'porcelain',.005)
    B(x+.102,y+.122,1.062,.073,.117,.043,'pickle',.012)
    pipe([(x+.191*cos(i*tau/34),y+.191*sin(i*tau/34),.771) for i in range(35)],.011,'mint',8)
    for i in (-1,1):
        L((x,y+.186*i,.771),(x,y+.236*i,.716),.013,'mint')
    lathe(x,y,.653,[(.128,0),(.136,.007),(.172,.082),(.19,.135),(.206,.142),
        (.211,.151),(.209,.157),(.202,.16),(.183,.146),(.15,.061),(.122,.018)],
        ['enamel']*4+['cobalt']*4+['enamel','enamel'],36)
    for k in range(3):
        a=k*2.094
        X,Y=x+.072*cos(a),y+.072*sin(a)
        for j in range(7):
            t=j*tau/7
            S(X+.011*cos(t),Y+.011*sin(t),.672,.011,.005,.0007,'red',7,3,t)
        S(X,Y,.673,.007,.007,.001,'bronze',8,3)
    L((x-.264,y-.24,.726),(x-.264,y+.249,.726),.011,'shine')
    for j in (-1,1):
        L((x-.264,y+j*.239,.726),(x-.186,y+j*.239,.756),.01,'mint')
    def towel(u,v):
        return (x-.294+.012*sin(24*u+v*3)+.006*sin(47*u)+.015*v**7,
                y+.33*(u-.5)+.008*sin(12*v),.309+.417*v+.012*sin(24*u)*(1-v))
    grid(towel,24,12,'padded',.65,.92,True)
    for a in (.03,.052,.073):
        pipe([towel(j/24,a) for j in range(25)],.004,'cobalt',4)
    G('11_pails')
    block(5.734,1.995,.513,.576)
    yy=1.982
    lathe(5.724,yy,0,[(.118,0),(.127,.008),(.154,.28),(.16,.29),(.16,.297),(.152,.297),(.148,.269),(.122,.021)],
          ['steel','steel','shine','shine','steel','steel','steel'],24)
    pipe([(5.724+.063*sin(t),yy+.158*cos(t),.264+.137*sin(t)) for t in [j*pi/18 for j in range(19)]],.005,'iron',6)

def outerwear():
    G('12_hooks')
    B(5.961,3.269,1.93,.049,1.951,.116,'teak',.006)
    for j in range(6):
        y=2.413+j*.342
        pipe([(5.935,y,1.947),(5.847,y,1.911),(5.821,y,1.938)],.01,'bronze')
        S(5.816,y,1.941,.014,.014,.014,'bronze',7,4)
    block(5.754,3.27,.475,1.969)
    # Rounded, slightly uneven torso and gathered sleeves hanging from a wire hanger.
    def jacket(y,dy,mat):
        pipe([(5.84,y,1.898),(5.806,y,1.948),(5.777,y,1.93),(5.811,y,1.851),
              (5.811,y-.214,1.736),(5.811,y+.214,1.736),(5.811,y,1.851)],.006,'steel')
        def body(t,v):
            a=t*tau
            width=.221+.019*sin(v*pi)-.128*max(0,(v-.818)/.182)+.012*sin(8*v)
            fold=.021*sin(a*7+.41*sin(6*v))+.011*cos(13*a-v*4)
            return (5.808+(.092+fold)*cos(a)-.04*(1-v),y+width*sin(a)+.023*(1-v),
                1.012+dy+.838*v-.073*abs(sin(a))*v**7+.018*cos(a*4)*(1-v)**2)
        grid(body,42,28,mat,1.22,1.78)
        for i in range(5):
            x0,y0,z0=body(.5,.17+i*.147)
            S(x0-.006,y0,z0,.004,.008,.008,'ebony',8,3)
        pipe([body(.5,j/21) for j in range(22)],.004,'vinyl',4)
        for sign in (-1,1):
            t=.5+sign*.063
            x0,y0,z0=body(t,.72)
            B(x0-.011,y0,z0,.013,.095,.114,mat,.003)
            B(x0-.017,y0,z0+.039,.012,.104,.028,mat,.003)
            def sleeve(t,v):
                a=t*tau
                r=.043+.035*v+.006*sin(8*v*pi+a)
                return (5.804-.1*(1-v)+r*cos(a)+.01*sin(5*v),
                        y+sign*(.214+.074*sin(v*pi)-.064*v**3)+r*sin(a),
                        1.065+dy+.708*v+.014*cos(3*a)*sin(pi*v))
            grid(sleeve,17,17,mat,.55,1.54)
            pipe([sleeve(i/14,.045) for i in range(15)],.006,'vinyl',4)
            face([P(body(.5,.854)),P(body(.5+.201*sign,.91)),P(body(.5+.063*sign,1))],M_('vinyl'))
        pipe([body(j/33,.036) for j in range(34)],.004,mat)
    jacket(2.755,0,'indigo')
    # Short shoulder bag with looped webbing and brass buckle.
    Y=3.781
    B(5.808,Y,1.201,.164,.371,.336,'leather',.031)
    B(5.724,Y,1.257,.041,.355,.178,'teak',.011)
    for j in (-1,1):
        L((5.805,Y+.172*j,1.331),(5.821,Y+.022*j,1.937),.013,'leather')
        B(5.694,Y+.105*j,1.183,.027,.039,.133,'strap',.003)
        B(5.674,Y+.105*j,1.183,.014,.051,.041,'bronze',.003)
    Y=3.438
    def scarf(u,v):
        return (5.796+.029*sin(17*u+4*v)-.095*(1-v),Y+.135*(u-.5)+.039*sin(7*v),
                .76+1.157*v+.012*cos(12*u))
    grid(scarf,19,19,'ochre',.31,2.1)
    for i in range(14):
        x,y,z=scarf(i/13,0)
        L((x,y,z),(x+.008,y-.003,z-.047),.0016,'strap',4)
    for i in (0,1,2):
        y=4.122+.018*i
        pipe([(5.841+.024*cos(a),y,1.901+.037*sin(a)) for a in [j*tau/14 for j in range(15)]],.002,'shine',4)
        L((5.84,y,1.869),(5.818,y,1.813),.004,'bronze',6)
        B(5.815,y,1.819,.019,.008,.017,'bronze',.002)
    G('13_shoes')
    for h in (.061,.271):
        B(5.759,3.397,h,.339,1.149,.022,'elm',.003)
    for y in (2.847,3.947):
        B(5.758,y,.157,.351,.036,.314,'teak',.005)
    for j in range(4):
        y=3.019+j*.138
        z=.281 if j<2 else .072
        S(5.742,y,z+.02,.139,.056,.02,'vinyl',11,5)
        S(5.743,y,z+.057,.137,.056,.052,'leather' if j<2 else 'indigo',13,6)
        S(5.806,y,z+.079,.079,.05,.055,'leather' if j<2 else 'indigo',12,5)
        S(5.827,y,z+.126,.048,.04,.011,'ebony',10,4)
        for i in range(5):
            L((5.702+i*.011,y-.031,z+.102),(5.702+i*.011,y+.031,z+.105),.002,'stone',4)
    B(5.77,3.731,.14,.299,.372,.142,'stone',.004)
    B(5.77,3.731,.212,.32,.38,.032,'paper',.003)

def wardrobe():
    G('14_wardrobe')
    # Double doors and shallow wall cabinet. Both face south.
    block(1.075,5.058,1.875,.682)
    x,y=1.074,5.05
    for i in (-1,1):
        for j in (-1,1):B(x+i*.83,y+j*.227,.105,.09,.081,.21,'walnut',.007)
    B(x,y,1.096,1.787,.531,1.938,'walnut',.01)
    for z in (.144,2.066):
        B(x,y,z,1.868,.611,.075,'teak',.009)
        B(x,y,z+.036,1.85,.594,.022,'elm',.004)
    for i in (-1,1):
        X=x+i*.443
        B(X,4.774,1.279,.865,.058,1.501,'teak',.005)
        for j in (-1,1):
            B(X+.355*j,4.734,1.282,.036,.029,1.329,'elm',.004)
            B(X,4.734,1.282+.649*j,.708,.029,.034,'elm',.004)
        B(X,4.732,1.281,.657,.019,1.237,'walnut',.005)
        B(X,4.712,1.281,.606,.024,1.19,'teak',.007)
        B(X,4.763,.356,.852,.083,.296,'teak',.006)
        B(X,4.714,.352,.74,.024,.202,'elm',.004)
        for j in (-1,1):
            L((X+j*.081,4.703,.36),(X+j*.081,4.663,.36),.009,'bronze')
            L((x+i*.074,4.752,1.18+.09*j),(x+i*.074,4.682,1.18+.09*j),.008,'bronze')
        L((X-.087,4.663,.36),(X+.087,4.663,.36),.011,'bronze')
        L((x+i*.074,4.68,1.087),(x+i*.074,4.68,1.273),.011,'bronze')
        B(x+i*.075,4.731,1.042,.04,.008,.059,'bronze',.005)
        for j in range(3):
            L((x+i*.88,4.752,.648+j*.53),(x+i*.88,4.752,.755+j*.53),.008,'bronze')
    G('15_travel')
    for x,z,w,mat in [(.704,2.25,.788,'leather'),(1.521,2.25,.597,'olive')]:
        B(x,y,z,w,.466,.275,mat,.027)
        B(x,y,z+.014,w+.007,.471,.019,'walnut',.008)
        for i in (-1,1):
            B(x+i*w*.334,y,z,.051,.475,.286,'leather',.008)
            B(x+i*w*.334,4.806,z-.016,.059,.016,.056,'bronze',.004)
            B(x+i*.105,4.797,z,.042,.029,.047,'strap',.006)
        pipe([(x-.109,4.801,z),(x-.079,4.75,z),(x+.079,4.75,z),(x+.109,4.801,z)],.013,'walnut',7)
    G('16_drawers')
    block(2.697,5.095,1.285,.653)
    B(2.686,5.123,.04,1.152,.424,.08,'walnut',.004)
    B(2.686,5.123,.496,1.198,.457,.905,'teak',.006)
    for j in range(4):
        z=.185+.209*j
        B(2.686,4.865,z,1.141,.072,.188,'elm',.005)
        for x in (2.35,3.014):
            L((x,4.828,z),(x,4.784,z),.017,'bronze')
            S(x,4.781,z,.022,.014,.022,'bronze',9,4)
    B(2.686,5.099,.963,1.284,.56,.054,'walnut',.007)
    thermos(2.272,5.086,.991,'mint')
    cup(2.483,4.971,.991)
    for i in range(4):
        book(2.983,5.004,.992+.03*i,.188,.268,.027,.063*sin(i),[6,3,10,6][i],'wine' if i%2 else 'jade')
    for j in range(6):
        x=2.625+.041*j
        B(x,5.262,1.116,.036,.149,.241,'vinyl' if j%2 else 'ebony',.003)
        B(x,5.187,1.113,.027,.002,.161,'paper')
        for i in range(3):
            B(x,5.185,1.059+.01*i,.019,.001,.004,'red' if j%2 else 'cobalt')
    # Autumn calendar on the back wall, with a bent bottom corner.
    G('17_calendar')
    x,y,z=3.812,5.397,1.657
    B(x,y,z,.474,.016,.686,'paper',.002)
    label((x,y-.009,z),(.47,0,0),(0,0,.682),'calendar')
    L((x-.247,y-.01,z+.34),(x+.247,y-.01,z+.34),.012,'wine',9)
    for s in (-1,1):L((x+.216*s,y-.01,z+.34),(x,y,2.108),.002,'iron',5)
    L((x,5.424,2.105),(x,y-.018,2.105),.005,'iron')
    block(x,5.402,.488,.056)
    # Tucked-away laundry trunk and a folded blanket at the foot of the cabinet.
    B(3.84,5.154,.182,.72,.437,.362,'olive',.012)
    B(3.84,5.154,.337,.738,.449,.054,'strap',.009)
    B(3.84,4.924,.298,.084,.016,.085,'bronze',.003)
    for i in (-1,1):
        B(3.84+.281*i,5.154,.33,.035,.463,.072,'walnut',.003)
    block(3.84,5.154,.75,.484)
    B(3.826,5.113,.405,.629,.372,.069,'padded',.022)
    B(3.81,5.098,.469,.61,.343,.076,'linen',.026)
    # A cheap framed music sheet above the headboard, lit by the window.
    y=2.404
    B(.032,y,1.715,.041,.538,.643,'walnut',.004)
    B(.056,y,1.715,.008,.48,.596,'paper')
    label((.061,y,1.718),(0,.39,0),(0,0,.518),7)
    block(.031,y,.064,.556)

def build():
    palette()
    curtains()
    bed()
    writing()
    supper()
    wash()
    outerwear()
    wardrobe()
