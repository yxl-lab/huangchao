"""Draw the foliage atlas procedurally. No photos or input bitmaps.
Use Python with Pillow, from any working directory.
The sixteen sprites share one cutout texture to keep one draw call per crown.
Their placement starts at the lower left, as it does for the UVs in nature.py.
"""
from PIL import Image, ImageDraw
from math import pi, sin, cos, atan2, hypot
from pathlib import Path
from random import Random
R = Random(931079)
U = R.uniform
s = 512
S = 2
canvas = Image.new("RGBA", (4*s*S,4*s*S))
d = ImageDraw.Draw(canvas)
def anchor(n):
    global x0,y0
    x0,y0 = (n%4)*s, (4-n//4)*s
def point(p):
    return round((x0 + p.real)*S),round((y0 - p.imag)*S)
def stroke(coords,c,width):
    d.line([point(p) for p in coords], c, max(1,round(width*S)))
def fill(coords,c):
    d.polygon([point(p) for p in coords], c)
def disc(p,r,c):
    x,y=point(p)
    r=round(r*S)
    d.ellipse((x-r,y-r,x+r,y+r), c)
def vec(a,r=1):
    return complex(cos(a),sin(a))*r
def grade(c,light):
    return tuple(int(max(0,min(255,v*light))) for v in c)
def leaf(a,b,col,width=.27):
    t=b-a
    v=1j*t*width
    mid=U(-.3,.3)
    core=[a+t*u+v*mid*sin(pi*u) for u in [k/20 for k in range(21)]]
    for sign in [-1,1]:
        side=[core[i]+v*sign*sin(pi*(i/20)**.78)**.87*U(.98,1.02)*(1 if i%2 else .9) for i in range(21)]
        fill(side+core[::-1],grade(col,1.03 if sign==1 else .95))
        for u in range(2,15,3):
            stroke([core[u],side[u+4]],grade(col,1.13),max(.55,abs(t)*.006))
    stroke(core,grade(col,1.24),max(.7,abs(t)*.013))
    if R.random()<.3:
        for k in range(4):
            p=core[R.randrange(5,13)]+v*U(-.5,.5)
            disc(p,U(.003,.018)*abs(t),grade(col,U(.53,.83)))
def branch(col):
    # A main twig ending in a plume and alternating side shoots.
    base=complex(256,5)
    tip=complex(U(195,310),U(365,408))
    bend=U(-40,40)
    stem=[base+(tip-base)*u+bend*sin(pi*u) for u in [k/10 for k in range(11)]]
    for i in range(10):
        stroke(stem[i:i+2],(94,73,46),8-.61*i)
    for i in range(1,11):
        for sign in (-1,1):
            if U(0,1)<.1:continue
            p=stem[i]
            end=complex(256 + sign*(1-.75*(i/10)**2.8)*U(124,187),p.imag+U(60,127)*(1-i/26))
            end=complex(end.real,min(end.imag,425))
            curve=[p+(end-p)*(u/7)-1j*15*sin(pi*u/7) for u in range(8)]
            hue=R.choice(col)
            for j in range(7):
                stroke(curve[j:j+2],(108,86,43),3.5-j*.4)
                pa=curve[j+1]
                dir=atan2((end-p).imag,(end-p).real)
                ddir=dir+(-1 if j%2 else 1)*U(.35,1.37)
                r=U(47,82)
                pt=pa+vec(ddir,r)
                if 25<pt.real<481 and 30<pt.imag<483:
                    leaf(pa,pt,grade(hue,U(.77,1.18)),U(.26,.4))
for k,pal in enumerate([
    [(150,147,47),(170,169,51),(117,131,34),(167,153,58)],
    [(188,166,45),(207,177,54),(155,151,37),(181,163,28)],
    [(218,154,40),(192,125,22),(217,174,47),(201,147,39)],
    [(122,131,39),(114,124,56),(93,117,39),(137,149,60)],
    [(105,131,45),(170,154,42),(185,171,74),(144,145,23)],
    [(213,155,45),(192,157,22),(213,174,54),(181,138,32)],
    [(173,115,30),(175,106,30),(184,129,27),(213,152,45)],
    [(137,143,57),(106,122,38),(86,111,47),(102,120,43)]
]):
    anchor(k)
    branch(pal)
for k,col in [(8,(129,135,48)),(9,(189,150,54))]:
    anchor(k)
    for x in range(4,509):
        edge=(x-256)/250
        mul=U(.85,1.09)*(.88+.12*sin(x/7)+.17*(x>256)+.17*(abs(edge)>.93)+.25*(abs(edge)<.022))
        for y in range(5,505,10):
            c=tuple((a+(b-a)*(y/512)**2.7) for a,b in zip(col,(225,167,79)))
            stroke([complex(x,y),complex(x,y+10)], grade(c,mul*U(.96,1.04)*(.78+.25*y/512)),1.25)
    for i in range(75):
        p=complex(U(18,492),U(60,460))
        stroke([p,p+U(5,36)*1j],grade(col,U(.41,.88)),U(.7,5))
anchor(10)
for i in range(-6,7):
    y=20+U(0,112)
    x=256
    p=complex(x,y)
    stroke([256+5j,p],(175,142,69),7)
    for j in range(1,31):
        q=complex(256+31*i*(j/30)**1.32,y+(460-y)*(1-abs(i)*U(.046,.047))*j/30)
        stroke([p,q], (187,152,76),2)
        for sgn in (-1,1):
            r=p+complex(sgn*U(1,11),U(8,28))
            stroke([p,r],grade((213,164,74),U(.73,1.25)),U(1,4))
        p=q
anchor(11)
leaf(256+6j, 223+498j, (178,119,37),.362)
for k in range(12,15):
    anchor(k)
    for i in range((32,42,24)[k-12]):
        p=complex(U(110,410),U(5,24))
        h=U(113,405)
        dx=U(-110,110)
        if k==14: dx*=.64
        color=R.choice([[(96,112,40),(126,131,39),(185,152,56)],[(185,135,57),(184,158,74),(136,133,47)],[(106,116,37),(131,146,59)]][k-12])
        path=[]
        for j in range(17):
            t=j/16
            path.append(p+complex(dx*t**1.5,h*(t-.1*t**6)))
        for j in range(16):
            stroke(path[j:j+2],grade(color,.54+j*.043),max(.85,(1-j/16)*6))
            if j in (4,8,11) and R.random()<.66:
                u=path[j]
                leaf(u,u+complex(U(4,37)*(1 if j%2 else -1),U(36,96)),grade(color,U(.7,1.1)),U(.047,.135))
        q=path[-1]
        if k==14 and R.random()<.56:
            for j in range(9):
                leaf(q,q+vec(j*pi*2/9,U(9,18)),grade((239,182,32),U(.93,1.19)),.32)
            disc(q,5,(141,83,25))
        elif R.random()<.38:
            for j in range(30):
                a=q+complex(dx*.25,62)*j/30
                stroke([a,a+complex(U(-8,8),U(5,15))],grade((209,171,115),U(.75,1.16)),U(1,4))
anchor(15)
stroke([253+14j,259+126j],(113,79,32),7)
leaf(257+84j,219+480j,(220,159,46),.36)
out=Path(__file__).resolve().parents[1]/'assets/signs/flora_autumn.png'
out.parent.mkdir(exist_ok=True,parents=True)
canvas.resize((s*4,s*4),Image.Resampling.BOX).save(out)
