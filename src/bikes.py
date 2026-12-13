"""Original roadsters for the steelworks yard, metres, Z up.
28-inch tyre and level top tube: https://www.jsw.com.cn/2018/1012/1470672.shtml
Rack / centre stand: https://xmwb.xinmin.cn/resfile/2013-06-01/B05/T05B0601.pdf
Frame dimensions beyond the nominal tyre diameter are reconstructed.
"""
from craft import *
from random import Random
from math import pi,tau,sin,cos,atan2

def bicycle(x,y,angle=0,seed=1):
    """Roadster faces +X at angle 0. The nominal footprint is 1.81 by .60 m."""
    group('Roadster_%d_%d_%d'%(round(x*100),round(y*100),seed))
    R=Random(seed)
    compact=seed%4 in (2,3)
    S=.934 if compact else 1.
    basket=seed%3!=0
    shades=['#202622','#193934','#773732','#24394a','#252429','#22332a']
    shade=seed%len(shades)
    enamel=material('bike_paint_%d'%shade,shades[shade],.29,.32)
    bright=material('bike_chrome','#c9cbc4',.31,.84)
    rubber=material('bike_rubber','#262522',.84)
    leather=material('bike_saddle','#442b20',.51)
    trim=material('bike_stripes','#d2b066',.41,.52)
    reflector=material('bike_reflector','#bc3018',.26,.19)
    spoke=material('bike_spokes','#878b87',.49,.77)
    Rz=rotator(angle)
    def V(p):return add((x,y,0),mul(Rz(p),S))
    def shaft(a,b,r,m=bright,n=8,end=None):
        rod(V(a),V(b),r*S,m,n,None if end==None else end*S)
    def pipe(points,r,m=bright,n=7):
        for a,b in zip(points,points[1:]):shaft(a,b,r,m,n)
    def plank(p,d,m,bevel=0):
        box(V(p),mul(d,S),m,angle,bevel*S)
    def knob(p,d,m,n=10,rings=5):
        ball(V(p),mul(d,S),m,n,rings,angle)
    def ribbon(cx,cy,cz,rows,m,low=0,high=tau,n=44):
        # Revolve a tyre, polished rim, chainring or painted mudguard profile.
        for i in range(n+1):
            a=low+(high-low)*i/n
            ring=[V((cx+r*cos(a),cy+offset,cz+r*sin(a))) for r,offset in rows]
            normals=[]
            for j in range(len(rows)):
                rr0,yy0=rows[max(0,j-1)]
                rr1,yy1=rows[min(len(rows)-1,j+1)]
                normals.append(Rz(unit(((yy1-yy0)*cos(a),rr0-rr1,(yy1-yy0)*sin(a)))))
            if i:
                for j in range(1,len(ring)):
                    face([prev[j-1],prev[j],ring[j],ring[j-1]],m,
                         normals=[pn[j-1],pn[j],normals[j],normals[j-1]])
            prev,pn=ring,normals
    h=.3556
    back=-.55
    front=.55
    for cx in (front,back):
        # Spokes cross at the hub flanges instead of radiating from a point.
        ribbon(cx,0,h,[(.319,-.013),(.328,-.02),(.342,-.019),(.353,-.011),
                       (h,0),(.353,.011),(.342,.019),(.328,.02),(.319,.013)],rubber,n=48)
        ribbon(cx,0,h,[(.324,.015),(.307,.013),(.303,0),(.307,-.013),(.324,-.015)],bright,n=48)
        shaft((cx,-.074,h),(cx,.074,h),.012,bright,10)
        for s in (-1,1):
            if seed%2:
                ribbon(cx,0,h,[(.329,s*.0204),(.334,s*.0206)],trim)
            shaft((cx,s*.024,h),(cx,s*.031,h),.025,spoke,12)
            shaft((cx,s*.055,h),(cx,s*.078,h),.014,bright,6)
        spokes=32 if compact else 36
        offset=R.random()
        for i in range(spokes):
            a=i*tau/spokes+offset
            b=a+(.76 if i%4<2 else -.76)
            shaft((cx+.021*cos(b),.028*(1 if i%2 else -1),h+.021*sin(b)),
                  (cx+.309*cos(a),0,h+.309*sin(a)),.00112,spoke,3)
        shaft((cx,0,h-.308),(cx,0,h-.285),.0033,rubber,5)
        fender=bright if compact else enamel
        start,end=(.72,3.31) if cx>0 else (.074,3.22)
        ribbon(cx,0,h,[(.361,-.029),(.372,-.027),(.376,0),(.372,.027),(.361,.029)],
               fender,start,end,28)
        if not compact:
            ribbon(cx,0,h,[(.3764,-.0025),(.3764,.0025)],trim,start,end,28)
        for s in (-1,1):
            for a in ([3.08] if cx>0 else [2.36,3.04]):
                shaft((cx,.044*s,h),(cx+.37*cos(a),.027*s,h+.37*sin(a)),.0032,bright,5)
    # Seat tube, head tube and lug collars
    bb=(-.081,0,.302)
    upper=(-.235,0,.836)
    steerer=(.402,0,.741)
    crown=(.361,0,.883)
    shaft(bb,upper,.016,enamel,12)
    shaft(bb,steerer,.017,enamel,12)
    shaft(steerer,crown,.0215,enamel,12)
    if compact:
        pipe([(-.144,0,.51),(.028,0,.517),(.123,0,.546),(.369,0,.841)],.014,enamel,10)
    else:
        shaft((-.23,0,.825),(.375,0,.825),.015,enamel,12)
        for pos in (-.171,-.159,.275,.286):
            shaft((pos,0,.825),(pos+.004,0,.825),.0157,trim,10)
    for u in (.21,.23,.64,.72,.748,.86):
        p=add(mul(bb,1-u),mul(steerer,u))
        shaft(p,add(p,(.006,0,.0055)),.0177,trim,10)
    for a,b in [(steerer,crown),(bb,upper)]:
        for m in (.0,.927):
            start=add(a,mul(sub(b,a),m))
            shaft(start,add(start,mul(sub(b,a),.073)),.023 if a==steerer else .018,bright,12)
    shaft((.4,-.054,.744),(.4,.054,.744),.019,bright,10)
    for s in (-1,1):
        axle=(back,.049*s,h)
        shaft(axle,(-.231,.009*s,.817),.009,enamel,7,.013)
        shaft(axle,(-.081,.031*s,.302),.01,enamel,7,.013)
        pipe([(.4,.045*s,.744),(.451,.048*s,.548),(.492,.048*s,.417),(front,.048*s,h)],.012,enamel,9)
        shaft((.4,.045*s,.745),(.419,.046*s,.67),.014,bright,9)
        # Rod brake and pads along the front rim
        pipe([(.376,.047*s,.919),(.436,.047*s,.616),(.438,.018*s,.616)],.0038,bright,5)
        plank((.438,.019*s,.616),(.036,.009,.014),rubber,.002)
    # Crank / drive. Open guard, five spider arms and distinct chain runs.
    shaft((bb[0],-.083,bb[2]),(bb[0],.083,bb[2]),.021,bright,12)
    for cx,cz,r in [(back,h,.042),(bb[0],bb[2],.094)]:
        ribbon(cx,-.059,cz,[(r,-.005),(r,.005),(r-.011,.005),(r-.011,-.005),(r,-.005)],spoke,n=26)
        for i in range(5):
            a=i*tau/5
            shaft((cx,-.059,cz),(cx+(r-.006)*cos(a),-.059,cz+(r-.006)*sin(a)),.006,bright,5)
    for s in (-1,1):
        shaft((back,-.059,h+.042*s),(-.081,-.059,.302+.094*s),.004,spoke,5)
    ribbon(-.081,-.059,.302,[(.085,-.013),(.105,-.012),(.108,0),(.105,.013)],enamel,-.37,pi*.54,16)
    plank((-.319,-.059,.4),(.491,.026,.024),enamel,.004)
    shaft((-.538,-.073,.398),(-.089,-.073,.398),.002,trim,5)
    ang=R.uniform(-pi,pi)
    for s in (-1,1):
        px,pz=bb[0]+s*.168*cos(ang),bb[2]+s*.168*sin(ang)
        shaft((bb[0],s*.082,bb[2]),(px,s*.087,pz),.011,bright,7,.009)
        shaft((px,.087*s,pz),(px,.178*s,pz),.006,bright,7)
        plank((px,.137*s,pz),(.066,.083,.021),rubber,.005)
        for side in (-1,1):
            plank((px+.033*side,.137*s,pz),(.003,.054,.011),trim,.001)
        for m in range(4):
            plank((px-.022+.015*m,.137*s,pz+.011),(.004,.081,.005),rubber)
    # Rack, fold-down twin stand, old red reflector.
    for s in (-1,1):
        pipe([(-.241,.017*s,.81),(-.337,.072*s,.763),(-.735,.072*s,.763)],.007,enamel)
        for xx in (-.385,-.692):
            shaft((back,.06*s,h),(xx,.071*s,.763),.006,enamel)
        pipe([(back,.064*s,h),(-.601,.092*s,.16),(-.64,.117*s,.011)],.009,enamel)
        shaft((-.64,.074*s,.011),(-.64,.134*s,.011),.011,rubber)
        pipe([(-.628,.046*s,.746),(-.578,.046*s,.773),(-.342,.046*s,.773)],.004,bright)
    for xx in (-.734,-.661,-.536,-.422,-.347):
        shaft((xx,-.072,.763),(xx,.072,.763),.005,enamel)
    knob((-.91,0,.465),(.013,.024,.026),reflector)
    # Saddle with twin coil springs.
    shaft(upper,(-.269,0,.944),.013,bright,10)
    for s in (-1,1):
        shaft((-.275,0,.891),(-.33,.056*s,.891),.006,bright)
        coil=[(-.33+.018*cos(t*.83),.056*s+.018*sin(t*.83),.891+.00205*t) for t in range(27)]
        pipe(coil,.0035,spoke,4)
    seat=leather if seed%3 else rubber
    knob((-.31,0,.957),(.105,.094,.035),seat,16,7)
    knob((-.208,0,.955),(.114,.04,.026),seat,14,6)
    for s in (-1,1):knob((-.346,s*.086,.958),(.005,.005,.005),trim,6,3)
    # Raised handlebar, curved returns, grips, levers and bell.
    pipe([crown,(.322,0,1.031),(.403,0,1.044)],.0125,bright,9)
    shaft((.403,-.027,1.044),(.403,.027,1.044),.019,bright,8)
    for s in (-1,1):
        pipe([(.403,0,1.044),(.394,.115*s,1.046),(.37,.182*s,1.074),(.322,.218*s,1.096),
              (.19,.272*s,1.099)],.011,bright,9)
        shaft((.3,.227*s,1.097),(.18,.276*s,1.101),.017,rubber,10)
        shaft((.297,.229*s,1.097),(.287,.234*s,1.098),.0175,bright,10)
        pipe([(.377,.167*s,1.068),(.362,.188*s,1.034),(.235,.235*s,1.041)],.0045,bright,6)
    shaft((.346,.201,1.083),(.346,.201,1.106),.007,bright,6)
    knob((.346,.201,1.111),(.031,.031,.02),bright,12,6)
    shaft((.345,.195,1.098),(.31,.169,1.106),.005,rubber,6)
    if basket:
        # Rounded corners and a woven, flared wire mesh. The lip clears the bars.
        for s in (-1,1):
            shaft((front,s*.054,h),(.674,s*.111,.774),.0045,spoke,6)
            shaft((.353,.018*s,.919),(.475,s*.096,.919),.005,spoke,6)
        def rim(t):
            rx=.121+.029*t
            ry=.132+.051*t
            L=[]
            for dx,dy,i in [(1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)]:
                for j in range(4):
                    a=(i+j/3)*pi/2
                    L.append((.624+dx*(rx-.046)+.046*cos(a),dy*(ry-.046)+.046*sin(a),.771+.252*t))
            return L+[L[0]]
        for f,r in [(0,.004),(.54,.002),(.954,.002),(1,.0048)]:pipe(rim(f),r,enamel,5)
        base,top=rim(0),rim(1)
        for i in range(16):
            n=max(1,round(sum((v-u)**2 for u,v in zip(top[i],top[i+1]))**.5/.018))
            for k in range(n):
                for s in (-1,1):
                    def weave(r,t):
                        t=min(1,max(0,t))
                        return add(mul(r[i],1-t),mul(r[i+1],t))
                    p=weave(base,k/n)
                    q=weave(top,(k+2*s)/n)
                    shaft(p,q,.00132,spoke,3)
        for j in range(11):
            shaft((.51,-.092+.0184*j,.771),(.738,-.092+.0184*j,.771),.002,spoke,4)

def shed(x,y):
    """Six metre bicycle shelter. Low eaves on the -Y side."""
    group('Cycle_shelter_%d_%d'%(round(x*100),round(y*100)))
    paint=material('bike_shed_paint','#849887',.65,.2,tex='green')
    steel=material('bike_shed_steel','#74726a',.68,.38,tex='rust')
    def H(d):return 2.31+d*.17
    for i in (-2.81,0,2.81):
        for j in (-.99,.99):
            box((x+i,y+j,.103),(.216,.216,.206),'concrete',bevel=.013)
            box((x+i,y+j,.217),(.132,.132,.021),steel,bevel=.004)
            rod((x+i,y+j,.217),(x+i,y+j,H(j)-.074),.046,paint,12)
            for k in (-.048,.048):
                for l in (-.048,.048):
                    rod((x+i+k,y+j+l,.226),(x+i+k,y+j+l,.245),.009,steel,6)
            for sign in (-1,1):
                if abs(i+.43*sign)<3:
                    rod((x+i,y+j,H(j)-.54),(x+i+.43*sign,y+j,H(j)-.12),.021,paint,7)
        for sign in (-1,1):
            rod((x+i,y+sign*.99,H(sign*.99)-.55),(x+i,y+sign*.52,H(sign*.52)-.083),.018,paint,7)
        box((x+i,y,H(0)-.082),(.075,2.39,.084),steel,rot=(atan2(.17,1),0,0))
    for j in (-1.068,-.39,.39,1.068):
        box((x,y+j,H(j)-.033),(5.956,.049,.059),paint,bevel=.004)
    for z in (.44,1.32):
        rod((x-2.81,y+.99,z),(x+2.81,y+.99,z),.019,paint)
    # Corrugated galvanized sheets; modeled ridges cast shadows at the eaves.
    for i in range(241):
        dx=-3+6*i/240
        rise=.016+.016*cos(i*pi*.5)
        edge=[(x+dx,y+j,H(j)+rise) for j in (-1.2,1.2)]
        if i:
            face([prev[0],edge[0],edge[1],prev[1]],'iron')
        if i%12==0:
            for j in (-1.068,.39,1.068):
                rod((x+dx,y+j,H(j)+rise-.004),(x+dx,y+j,H(j)+rise+.01),.011,steel,6)
        prev=edge
    # A mismatched set of parked commuters, each with its own pedal position.
    for dx,dy,ang,seed in [(-2.06,-.16,-1.31,3),(-1.11,-.09,-1.46,1),(.81,-.22,1.33,6),(2.01,-.15,-1.65,2)]:
        bicycle(x+dx,y+dy,ang,seed)
