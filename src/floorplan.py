#!/usr/bin/env python3
"""Generate qa/上下层平面.svg from the packaged geometry and game data.

Run python3 -B src/floorplan.py from any directory. Uses only the standard
library. All plan coordinates are in the original model space (metres, Z up).
Architectural cuts, treads and seat directions come from hall.gltf/.bin.
Incidentals and furnishings are diagrammatic, located by gameplay rectangles.
"""
from pathlib import Path
import math
import struct
import json
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
GAME=ROOT/'game'
OUT=ROOT/'qa'/'上下层平面.svg'

def read(file):
    return json.loads((GAME/file).read_text(encoding='utf-8'))

gltf=read('models/hall.gltf')
low=read('hall_data.json')
high=read('upper.json')
tour=read('tour.json')
views=read('views.json')
meshes={m['name']:m['primitives'] for m in gltf['meshes']}
assert all(not {'matrix','translation','rotation','scale'} & set(n) for n in gltf['nodes'])

def primitive(node,mat):
    return next(p for p in meshes[node] if gltf['materials'][p['material']]['name']==mat)

def points(node,mat):
    # Read only selected position streams. Locate vertices by the glTF stride.
    a=gltf['accessors'][primitive(node,mat)['attributes']['POSITION']]
    b=gltf['bufferViews'][a['bufferView']]
    assert a['componentType']==5126 and a['type']=='VEC3'
    stride=b.get('byteStride',12)
    with (GAME/'models'/gltf['buffers'][b['buffer']]['uri']).open('rb') as f:
        f.seek(b.get('byteOffset',0)+a.get('byteOffset',0))
        buf=f.read((a['count']-1)*stride+12)
    for i in range(a['count']):
        x,z,my=struct.unpack_from('<fff',buf,i*stride)
        yield round(x,5),round(-my,5),round(z,5)

def solids(node,mat,beveled=False):
    # craft.box consists of either six quads or six quads, twelve bevels
    # and eight corner triangles. Preserve their separation in a shared mesh.
    pts=list(points(node,mat))
    n=96 if beveled else 24
    assert len(pts)%n==0,(node,mat,len(pts))
    for i in range(0,len(pts),n):
        yield pts[i:i+n]

def bounds(verts):
    return tuple(v for axis in zip(*verts) for v in (min(axis),max(axis)))

def dimensions(node,mat,beveled=False):
    return [bounds(a) for a in solids(node,mat,beveled)]

_,W,_,D,_,_=dimensions('Foundation','floorMain')[0]
slabs=dimensions('Loft_shell','floorUp')
_,room_end,_,D2,under,Z=slabs[0]
walls0=(dimensions('Paint_and_lime','shadowgreen')+
        dimensions('Front_Entrance','shadowgreen')+
        dimensions('Balustrade','shadowgreen'))
walls1=dimensions('Loft_shell','shadowgreen')
# At windowsill height the upper exterior wall continues above the lower shell.
loft_shell=dimensions('Loft_shell','lime')
walls1 += [b for b in loft_shell if b[4]<Z+1.65<b[5] and (b[1]<=0 or b[0]>=W or b[3]<=0)]
window=dimensions('Loft_shell','smokeglass')[0]
treads=sorted(dimensions('Balustrade','steps',True),key=lambda a:a[5])
x0,x1,y0,_,_,_=treads[0]
y1=treads[-1][3]
cut=(y0+y1)/2
assert abs(treads[-1][5]-Z)<.0001 and len(treads)==19
assert W==8 and D==14.5 and D2==7.65 and abs(Z-3.4)<.001
assert len(low)>=32 and len(high)>=24
assert math.dist(tour[0][:2],views['hall'][0][:2])<.001

def orientation(nodes,materials,target):
    # Recover grain of each seat from its longest horizontal edges.
    angles={}
    for mat in materials:
        for piece in solids(nodes,mat,True):
            a,b,c,d,e,f=bounds(piece)
            if not .44<f<.46:continue
            mx,my=(a+b)/2,(c+d)/2
            i=min(target,key=lambda i:math.dist(low[i][:2],(mx,my)))
            if i in angles:continue
            # For each face containing a long edge use only its perimeter.
            edges=[(piece[k],piece[k//4*4+(k+1)%4]) for k in range(72)]
            u,v=max(edges,key=lambda p:abs(p[0][0]-p[1][0]))
            angles[i]=math.degrees(math.atan((v[1]-u[1])/(v[0]-u[0])))
    assert set(angles)==set(target)
    assert max(abs(v) for v in angles.values()) < (3 if len(target)==8 else 32)
    return angles

angles=orientation('Slatted_benches',['teak','umber','oxblood','varnish'],range(8))
angles.update(orientation('Slatted_benches',['velour'],range(8,14)))

# The lower and upper drawings meet at the conventional break halfway up
# the flight. Crossing segments are split analytically at the same point.
def split_tour():
    side=0
    runs=[[],[]]
    stops=[[],[]]
    run=[]
    cycle=tour+[tour[0]]
    for i,v in enumerate(cycle):
        x,y=v[:2]
        if i:
            a,b=cycle[i-1][:2]
            if min(a,x)>x0 and ((b<cut<=y and side==0) or (b>=cut>y and side==1)):
                mid=(a+(x-a)*(cut-b)/(y-b),cut)
                runs[side].append(run+[mid])
                side=1-side
                run=[mid]
        run.append((x,y))
        if i<len(tour):stops[side].append((x,y))
    runs[side].append(run)
    assert side==0 and len(runs[0])==2 and len(runs[1])==1
    runs[0]=[runs[0][-1][:-1]+runs[0][0]]
    assert sum(map(len,stops))==len(tour)
    return runs,stops

routes,stops=split_tour()
def distance(segments):
    return sum(math.dist(a,b) for seg in segments for a,b in zip(seg,seg[1:]))
flat=distance([[v[:2] for v in tour+[tour[0]]]])
assert abs(distance(routes[0]+routes[1])-flat)<.00001

# Graphic language
PAGE_W,PAGE_H=1660,1580
s=66
paper='#e8d8b8'
board='#f5ebd4'
ink='#302f29'
graphite='#635845'
faint='#a29273'
wall='#37403b'
red='#902c23'
lightred='#d19f84'
green='#47655f'
sage='#b7c1aa'
wood='#d0ac7e'
edge='#66543d'
white='#fcf4df'
NONE='none'
svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(PAGE_W),height=str(PAGE_H),
               viewBox=f'0 0 {PAGE_W} {PAGE_H}',role='img',**{'aria-labelledby':'title desc'})
ET.SubElement(svg,'title',id='title').text='皇朝录像厅 · 首层与二层平面'
ET.SubElement(svg,'desc',id='desc').text=('左图为门廊、售票门厅与放映厅，右图为临街楼上居室的空间推演。'
    '暗红点线标出自动巡游闭环。楼梯在中段断开，两图接续。下方为沿进深的示意剖面。')
ET.SubElement(svg,'metadata').text='game/models/hall.gltf + hall.bin | game/hall_data.json | game/upper.json | game/tour.json | game/views.json'
defs=ET.SubElement(svg,'defs')
ET.SubElement(defs,'style').text="""
text { font-family:"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Microsoft YaHei",sans-serif }
.song { font-family:"Songti SC","STSong","Source Han Serif SC","Noto Serif CJK SC",serif }
.num { font-family:"Avenir Next","Helvetica Neue",Arial,sans-serif; font-variant-numeric:tabular-nums }
"""
def fmt(t):
    if not isinstance(t,(int,float)):return t
    return f'{t:.2f}'.rstrip('0').rstrip('.')

def elem(tag,par=None,**kw):
    return ET.SubElement(svg if par is None else par,tag,
        {k.replace('_','-'):fmt(v) for k,v in kw.items() if v is not None})
def dot(x,y,r,fill,stroke=NONE,sw=1,par=None):
    return elem('circle',par,cx=x,cy=y,r=r,fill=fill,stroke=stroke,stroke_width=sw)
def path(d,stroke,sw=1,fill=NONE,dash=None,par=None,**kw):
    return elem('path',par,d=d,stroke=stroke,fill=fill,stroke_width=sw,stroke_dasharray=dash,**kw)
def poly(pts,stroke,sw=1,fill=NONE,dash=None,par=None,close=False,**kw):
    coords=' L '.join(' '.join(map(fmt,p)) for p in pts)
    return path('M '+coords+(' Z' if close else ''),stroke,sw,fill,dash,par,**kw)
def line(a,b,stroke,sw=1,dash=None,par=None):
    return poly([a,b],stroke,sw,dash=dash,par=par)
def rect(x,y,w,h,fill,stroke=NONE,sw=1,r=0,par=None,**kw):
    assert w>=0 and h>=0
    return elem('rect',par,x=x,y=y,width=w,height=h,rx=r or None,
                fill=fill,stroke=stroke,stroke_width=sw,**kw)
def text(x,y,label,size=20,color=ink,anchor='middle',font='',weight=500,angle=0,tracking=0,halo=None):
    # Central baseline for CJK characters and lining numerals.
    n=elem('text',x=x,y=y+size*(.346 if font=='num' else .35),font_size=size,
           text_anchor=anchor,fill=color,font_weight=weight,letter_spacing=tracking or None,
           transform=f'rotate({angle} {fmt(x)} {fmt(y)})' if angle else None,
           stroke=halo,stroke_width=4 if halo else None,stroke_linejoin='round' if halo else None,
           paint_order='stroke' if halo else None,**{'class':font or None})
    n.text=label
    return n

for name,spacing,col,sw in [('hatch',7,'#bcaa87',1.05),('blanket',9,'#9d6350',1)]:
    p=elem('pattern',defs,id=name,patternUnits='userSpaceOnUse',width=spacing,height=spacing)
    path(f'M-2 2L2 -2 M0 {spacing}L{spacing} 0 M{spacing-2} {spacing+2}L{spacing+2} {spacing-2}',col,sw,par=p)
# Subtle paper fibres avoid SVG filters or a bitmap dependency.
p=elem('pattern',defs,id='grain',patternUnits='userSpaceOnUse',width=59,height=57)
for k in range(49):
    x=(k*31.21)%59;y=(k*k*7.71+3.94*k)%57
    dot(x,y,.29+(k%4)*.105,'#b19e77' if k%3 else white,par=p)
rect(0,0,PAGE_W,PAGE_H,paper)
rect(0,0,PAGE_W,PAGE_H,'url(#grain)',opacity='.27')
for X in (30,1630):
    for Y in (30,1550):
        line((X-9,Y),(X+9,Y),faint,1.2)
        line((X,Y-9),(X,Y+9),faint,1.2)

text(63,67,'皇朝录像厅',51,ink,'start','song',700,tracking=4)
line((365,41),(365,93),faint,2)
text(396,72,'上下层平面与巡游路线',29,graphite,'start',weight=600,tracking=3)
text(1596,52,'桦林 · 一九九七年秋',25,ink,'end','song',700,tracking=3)
text(1596,89,'LOST WORLDS     /     CASE 03',16,red,'end','num',600,tracking=2)
line((63,121),(1597,121),ink,2.5)
line((63,127),(1597,127),faint,1)

def dimh(a,b,y,label,ref):
    for x in (a,b):
        line((x,y-9),(x,ref),faint,1)
        line((x-5,y+6),(x+5,y-6),graphite,2)
    line((a,y),(b,y),graphite,1)
    text((a+b)/2,y,label,19,graphite,font='num',weight=600,halo=paper)
def dimv(x,a,b,ref):
    for y in (a,b):
        line((x-9,y),(ref,y),faint,1)
        line((x-5,y+6),(x+5,y-6),graphite,2)
    line((x,a),(x,b),graphite,1)
    text(x,(a+b)/2,f'{abs(a-b)/s:.2f}',19,graphite,font='num',angle=-90,weight=600,halo=paper)
def north(cx,y):
    poly([(cx-8,y+16),(cx,y-19),(cx+8,y+16),(cx,y+9)],green,1.8,board,close=True)
    poly([(cx,y+9),(cx,y-19),(cx-8,y+16)],NONE,0,green,close=True)
    text(cx+18,y,'后场',18,green,'start',weight=600)

class Plan:
    def __init__(self,x,depth,upper):
        self.x=x
        self.depth=depth
        self.y=268+depth*s
        self.level=upper
    def xy(self,x,y):return self.x+x*s,self.y-y*s
    def box(self,x,y,w,d,fill,stroke=edge,sw=1.5,r=0,par=None,**kw):
        return rect(*self.xy(x-w/2,y+d/2),w*s,d*s,fill,stroke,sw,r,par,**kw)
    def ring(self,x,y,r,fill,stroke=edge,sw=1.3,par=None):
        return dot(*self.xy(x,y),r*s,fill,stroke,sw,par)
    def pen(self,points,c=edge,w=1.2,dash=None,par=None):
        return poly([self.xy(*v) for v in points],c,w,dash=dash,par=par,stroke_linejoin='round')
    def label(self,x,y,q,size=21,color=ink,**kw):
        return text(*self.xy(x,y),q,size,color,**kw)
    def rotate(self,x,y,a):
        xx,yy=self.xy(x,y)
        return elem('g',transform=f'rotate({fmt(-a)} {fmt(xx)} {fmt(yy)})')
    def frame(self):
        x=self.x;y=self.y;w=W*s
        text(x,169,'二层' if self.level else '首层',33,ink,'start','song',700,tracking=2)
        text(x+94,171,'临街居室与过道' if self.level else '售票门厅与放映厅',22,graphite,'start',weight=600)
        if self.level:
            rect(x+267,153,97,36,NONE,red,1.8)
            text(x+316,171,'空间推演',19,red,weight=700)
        text(x+w,171,f'+{Z:.2f} m' if self.level else '±0.00 m',21,red,'end','num',600)
        dimh(x,x+w,218,f'{W:.2f}',246)
        ref=(high[-2][1] if self.level else low[19][1])
        dimv(x-54,268,y-ref*s,x-21)
        dimv(x-54,y-ref*s,y,x-21)
        dimv(x-103,268,y,x-55)
        self.box(W/2,self.depth/2,W,self.depth,board,NONE)
        if self.level:
            self.box(3,2.75,6,5.5,'#f7e1bf',NONE)
            for i in range(1,18):
                q=.3*i
                self.pen([(0,q),(6,q)],'#e9d6b5',.9)
        else:
            self.box(4,-1.698,10,3.396,'url(#hatch)',faint,1.3)
            self.box(4,(D+5.42)/2,8,D-5.42,'#ede9d2',NONE)
            for i in range(1,8):
                self.pen([(i,0),(i,5.3)],'#e7dac1',.85)
            for i in range(1,6):
                self.pen([(0,i),(6.06,i)],'#e7dac1',.85)
        for a,b,c,d,_,_ in (walls1 if self.level else walls0):
            self.box((a+b)/2,(c+d)/2,b-a,d-c,wall,NONE)
    def window(self,a,b,y,n):
        self.box((a+b)/2,y,b-a,.126,board,wall,1.6)
        self.pen([(a,y),(b,y)],green,1.4)
        for k in range(n+1):
            self.box(a+(b-a)*k/n,y,.057,.153,wall,NONE)
    def door(self,x,y,w,sign):
        # Arcade shows a pair of leaves open 90 degrees.
        for j in [-1,1]:
            u=x+w*j
            self.box(u,y+sign*w/2,.052,w,green,wall,1)
            self.pen([(u-j*w*math.cos(q*math.pi/38),y+sign*w*math.sin(q*math.pi/38))
                      for q in range(20)],graphite,1.3,'4 3')
            self.ring(u,y,.042,wall,NONE)
    def callout(self,x,y,word,dx,dy=0):
        ax,ay=self.xy(x,y)
        dot(ax,ay,3.4,green,white,1)
        poly([(ax,ay),(dx-17,ay+dy),(dx-6,ay+dy)],green,1.3)
        text(dx,ay+dy,word,19,green,'start',weight=600)
    def stairs(self):
        # Slashed cut line denotes a single flight drawn in halves.
        upper=self.level
        mid=(x0+x1)/2
        a,b=(cut,y1) if upper else (y0,cut)
        self.box(mid,(a+b)/2,x1-x0,b-a,'#d4d3bd',NONE)
        if upper:
            self.box(mid,(cut+1.698)/2,x1-x0,cut-1.698,'url(#hatch)',NONE)
            self.pen([(x0,1.698),(x1,1.698)],graphite,1.3,'5 3')
        for u,v,c,d,_,_ in treads:
            if a<=c<=b:self.pen([(u,c),(v,c)],graphite,1.35)
        for x in (x0+.095,x1-.045):
            self.pen([(x,a),(x,b)],ink,3)
        for offset in (-.045,.045):
            self.pen([(x0-.04,cut-.18+offset),(x1+.02,cut+.18+offset)],ink,2)
        direction=-1 if upper else 1
        x=mid+.43
        end=(a+.25 if upper else b-.38)
        self.pen([(x,b-.2 if upper else a+.18),(x,end)],green,2.4)
        self.pen([(x-.10,end-.22*direction),(x,end),(x+.10,end-.22*direction)],green,2.4)
        for i,q in enumerate('下行' if upper else '上行'):
            self.label(mid-.42,(a+b)/2+.16-.32*i,q,18,ink,weight=700,halo='#d4d3bd')
    def route(self):
        pts=[self.xy(*v) for v in routes[self.level][0]]
        poly(pts,board,6.6,stroke_linecap='round',stroke_linejoin='round')
        poly(pts,red,3.4,dash='8 6',stroke_linecap='round',stroke_linejoin='round')
        for x,y in stops[self.level]:
            self.ring(x,y,.055,white,red,2)
        if not self.level:
            x,y=views['hall'][0][:2]
            self.ring(x,y,.142,board,red,2.3)
            self.ring(x,y,.082,red,NONE)

L=Plan(178,D,0)
U=Plan(966,D2,1)

def draw_lower():
    L.frame()
    L.window(1.68,2.92,-.035,2)
    L.window(4.56,5.80,-.035,2)
    L.door(3.74,-.035,.82,-1)
    L.door(3.77,5.42,.738,1)
    L.stairs()
    # The two long side curtains are continuous drapes, not masonry.
    for j in (23,24):
        x,y,w,d=low[j]
        x+=.045 if j==24 else -.045
        for a,b in [(7.54,9.98),(10.065,11.843),(11.91,13.93)]:
            L.pen([(x+.062*math.sin(i*math.pi/2),a+(b-a)*i/64) for i in range(65)],edge,1.75)
        for y in (8.12,11.04,13.99):
            L.box(x,y,.19,.22,wall,NONE)
    for j in (25,26):
        x,y,w,d=low[j]
        for k in range(5):L.ring(x+(k-2)*.099,y,.072,wood)
    # Slat direction and rotation are derived from the actual seating mesh.
    for j,(x,y,w,d) in enumerate(low[:14]):
        par=L.rotate(x,y,angles[j])
        if j<8:
            L.box(x,y,1.974,.427,wood,edge,1.55,2,par)
            for k in range(4):
                v=y+(k-1.5)*.081
                L.pen([(x-.983,v),(x+.983,v)],edge,.85,par=par)
            for sign in (-1,1):
                for k in (-1,1):L.ring(x+.828*sign,y+k*.156,.022,edge,NONE,par=par)
            L.box(x,y-.224,1.977,.055,edge,edge,1,1,par)
        else:
            L.box(x,y+.02,.426,.408,'#be8165',edge,1.5,5,par)
            L.box(x,y-.229,.417,.059,edge,edge,1,2,par)
            for sign in (-1,1):
                L.pen([(x+.221*sign,y-.23),(x+.221*sign,y+.145)],ink,1.5,par=par)
    # TV, cabinet, loudspeakers and the three banks of tapes at the back.
    x,y,_,_=low[17]
    L.box(x,y-.042,3.47,.89,wood)
    L.box(x,y+.093,.8,.46,graphite)
    L.box(x,y-.124,1.048,.39,green,ink,1.8,4)
    L.box(x,y-.338,.914,.072,white,ink,1.25,2)
    for dx in (-1.913,1.913):
        L.box(x+dx,y,.445,.46,wall,ink)
        L.box(x+dx,y-.22,.376,.053,faint,ink,1)
    for i in (14,15,16):
        x,y,w,d=low[i]
        L.box(x,y,w,d-.055,wood)
        for n in range(1,round(w/.08)):
            u=x-w/2+n*.08
            L.pen([(u,y-.19),(u,y+.22)],edge,1)
        L.pen([(x-w/2,y-.195),(x+w/2,y-.195)],edge,1.45)
    for x in (1.919,5.863):L.box(x,5.808,.596,.32,green,wall,1.3,2)
    x,y,w,d=low[18]
    L.box(x,y,w,d,wood)
    L.box(x,y+.522,.521,.354,board)
    L.ring(x,y+.51,.064,white)
    for k in range(3):
        L.ring(5.52,3.56+.21*k,.058,white)
        L.ring(5.78,3.61+.252*k,.092,lightred)
    # Ticket counter / rental shelf / stool.
    x,y,w,d=low[21]
    L.box(x,y,w,d,wood)
    for k in range(48):
        v=y-d/2+.087+k*.094
        L.pen([(x-.127,v),(x+.206,v)],edge,.9)
    x,y,w,d=low[22]
    L.box(x,y,w,d,sage)
    L.box(x,y,w-.146,d-.135,'#d7d8bc',edge,1)
    for dy in [-1.09,1.09]:
        L.box(x,y+dy,w-.24,.47,white,edge,1)
        for k in range(3):L.pen([(x-.164,y+dy-.05+.093*k),(x+.12,y+dy-.05+.093*k)],graphite,.85)
    if len(low)>32:L.ring(*low[32][:2],.153,wood)
    for q,i in enumerate('售票柜'):L.label(x,y+.36-.36*q,i,20,weight=700)
    for q,i in enumerate('租带架'):L.label(.221,3.45-.32*q,i,17,weight=600,halo=wood)
    for i in (27,28):
        x,y,w,d=low[i]
        L.box(x,y,w,d,wall)
        L.box(x,y,w-.11,d-.11,board,wall)
    # Roadster, shown from above.
    x,y=low[29][:2]
    par=L.rotate(x,y,math.degrees(.19))
    for sign in (-1,1):
        L.box(x+sign*.505,y,.681,.059,wall,ink,1,3,par)
        L.box(x+sign*.502,y,.413,.082,sage,ink,.85,2,par)
    L.pen([(x-.514,y),(x-.198,y-.04),(x+.409,y),(x+.536,y)],ink,3,par=par)
    L.box(x-.184,y,.22,.183,edge,wall,1,5,par)
    L.pen([(x+.236,y-.266),(x+.348,y-.21),(x+.369,y),(x+.348,y+.21),(x+.236,y+.266)],ink,2.6,par=par)
    L.box(x+.58,y,.28,.369,'url(#hatch)',wall,1.3,3,par)
    L.route()
    L.label(1.85,12.86,'放映厅',28,ink,font='song',weight=700,tracking=3)
    L.label(1.79,4.66,'门厅',27,ink,font='song',weight=700,tracking=3)
    L.label(3.74,-1.59,'临街入口',26,ink,font='song',weight=700,tracking=3,halo=paper)
    L.pen([(3.74,-2.89),(3.74,-2.05)],green,2.8)
    L.pen([(3.59,-2.31),(3.74,-2.05),(3.89,-2.31)],green,2.8)
    L.label(1.49,-1.98,'门廊',20,graphite,weight=600,halo=paper)
    L.callout(4.25,13.84,'播放柜',747)
    L.callout(*low[13][:2],'折椅',747)
    L.callout(6.52,10.82,'木长凳',747)
    L.callout(7.61,9.26,'侧帘',747)
    L.callout(6.98,5.84,'片库',747)
    L.callout(5.8,4.55,'茶水桌',747)
    L.callout(7.72,1.71,'楼梯',747)
    L.callout(7.43,-.56,'自行车',777)
    north(774,1389)

def draw_upper():
    U.frame()
    U.window(window[0],window[1],-.035,4)
    for x in (4.51,5.64):
        U.box(x,5.50,.08,.197,wall,NONE)
    for x in (1.35,3.66,6.34):
        U.box(x,7.59,1.55,.094,wood)
        U.pen([(x-.713,7.59),(x+.713,7.59)],edge,1.1)
    U.stairs()
    # Drawn fabric, radiator and storage.
    for i in (0,1):
        x,y,w,d=high[i]
        U.pen([(x-w/2+w*j/46,y+.069*math.sin(math.pi*j*.5)) for j in range(47)],green,1.7)
    x,y,w,d=high[4]
    for j in range(14):U.box(x-w/2+.127+j*.155,y,.12,.155,sage,green,1,2)
    for i in (16,17,19):
        x,y,w,d=high[i]
        U.box(x,y,w,d-.057,wood)
        U.box(x,y-.209,w-.11,.076,edge,NONE)
        if i==16:
            U.pen([(x,y-d*.42),(x,y+d*.42)],edge)
            U.label(x,y+.05,'衣柜',18,weight=600,halo=wood)
        elif i==17:U.label(x,y+.04,'斗柜',17,weight=600)
        else:U.box(x,y,.38,.23,white,edge,1)
    # Bed, separate pillows, nightstand, lamp and slippers.
    x,y,_,_=high[5]
    U.box(x-.021,y,1.437,2.06,white,edge,1.8,4)
    U.box(x-.021,y+1.024,1.443,.071,edge,NONE)
    U.box(x-.021,y-.215,1.44,1.51,lightred,edge,1.4,3)
    U.box(x-.021,y-.215,1.44,1.51,'url(#blanket)',NONE)
    U.box(x-.021,y+.396,1.441,.166,white,edge,1.2)
    for u,v,a in ((.531,2.793,3.32),(1.184,2.838,-5.27)):
        U.box(u,v,.608,.412,white,edge,1.2,6,U.rotate(u,v,a))
    x,y,w,d=high[7]
    U.box(x,y,w,d,wood)
    U.ring(x+.082,y+.066,.105,sage)
    U.ring(x-.108,y+.066,.109,green)
    for x in (1.823,1.909):U.box(x,1.42,.078,.259,green,edge,1,2)
    # Writing table, papers, radio and folding table.
    x,y,w,d=high[8]
    U.box(x,y,w,d,wood)
    for i in range(3):
        u=x-.526+i*.135
        U.box(u,y,.219,.315,white,edge,1.2,1,U.rotate(u,y,8-11*i))
    U.box(3.436,.625,.421,.171,wall,ink,1,1)
    U.pen([(3.26,.681),(3.565,.681)],white,1.6)
    for i,deg in ((9,9),(11,-4.7),(12,-13.86)):
        x,y,w,d=high[i]
        par=U.rotate(x,y,deg)
        U.box(x,y,w-.039,d-.039,wood,edge,1.45,3,par)
        if i==9:U.box(x,y+.176,.43,.052,edge,ink,1,1,par)
    x,y,w,d=high[10]
    U.box(x,y,w,d,wood,edge,1.6,2)
    for u,v,r in ((3.879,2.813,.09),(4.092,2.323,.09),(3.91,2.51,.115),(4.339,2.339,.072),(3.621,2.78,.05)):
        U.ring(u,v,r,white)
    U.pen([(3.55,2.368),(3.79,2.346)],edge,1.4)
    U.pen([(3.56,2.414),(3.79,2.39)],edge,1.4)
    x,y,w,d=high[15]
    U.box(x,y,w-.19,d-.1,sage,green,1,3)
    for k in range(8):U.pen([(x+.094,y-.779+.221*k),(x-.155,y-.728+.221*k)],green,1.25)
    x,y=high[13][:2]
    U.ring(x,y,.26,sage)
    U.ring(x,y,.229,white,green,1.5)
    U.ring(x,y,.155,board,green,.9)
    x,y=high[14][:2]
    U.ring(x,y,.154,sage)
    U.ring(x,y,.08,lightred)
    U.route()
    U.label(1.35,4.03,'起居兼卧室',24,ink,font='song',weight=700,tracking=1)
    U.label(2.13,6.52,'楼上过道',25,ink,font='song',weight=700,tracking=3)
    U.label(4.857,2.62,'饭',17,weight=600)
    U.label(4.857,2.3,'桌',17,weight=600)
    U.label(6.991,.90,'楼板',18,graphite,weight=600)
    for x,y,word in ((.85,1.48,'床铺'),(3.437,.623,'书桌与收音机'),(5.637,1.18,'脸盆架')):
        U.pen([(x,y),(x,-.558)],green,1.3)
        U.ring(x,y,.05,green,white,1)
        U.label(x,-.886,word,19,green,weight=600)
    U.callout(7.576,6.74,'平台',1534)

def section():
    # Diagram of the longitudinal sequence, projecting the adjoining room
    # beside the stairs. This is an explanatory section, not a measured cut.
    line((901,886),(1596,886),ink,1.8)
    text(902,931,'从街面到放映厅',30,ink,'start','song',700,tracking=2)
    text(1596,934,'纵剖示意 · 另设比例',19,graphite,'end',weight=600)
    K=40; A=940; B=1263
    def p(y,z):return A+K*y,B-K*z
    def box(a,b,c,d,fill,stroke=NONE,sw=1):
        rect(*p(a,d),(b-a)*K,(d-c)*K,fill,stroke,sw)
    def pen(pts,c=ink,w=1.3,dash=None):
        poly([p(*q) for q in pts],c,w,dash=dash,stroke_linejoin='round')
    def name(y,z,t,size=18,fill=ink):text(*p(y,z),t,size,fill,weight=600)
    main_top=max(t[5] for t in dimensions('Paint_and_lime','lime'))
    Z1=max(t[5] for t in walls1)
    box(0,D2,0,Z1,board)
    box(D2,D,0,main_top,'#ede9d2')
    assert Z1>main_top>Z
    box(0,D2,Z,Z1,'#f7e1bf')
    box(D2,D,0,max(t[5] for t in walls0),'#ccd1bc')
    box(-.21,0,0,Z1,wall)
    box(D2,D2+.148,under,Z1,wall)
    box(D,D+.22,0,main_top+.22,wall)
    box(0,D,-.24,0,wall)
    box(0,D2,Z1,Z1+.2,wall)
    box(D2,D,main_top,main_top+.22,wall)
    box(-.21,0,window[4],window[5],board)
    pen([(-.105,window[4]),(-.105,window[5])],green,1.8)
    for _,_,a,b,c,d in slabs[1:]:
        box(a,b,c,d,wall)
    pen([(slabs[1][3],under),(slabs[2][2],under)],faint,1.2,'6 5')
    box(5.32,5.52,0,2.828,wall)
    for y in (7.02,10.34,13.26):
        h=2.79 if y<D2 else 3.27
        pen([(y,under if y<D2 else main_top),(y,h)],graphite,1.1)
        box(y-.12,y+.12,h-.04,h+.04,green,wall)
        dot(*p(y,h-.08),2.3,white,edge,1)
    box(5.42,6.082,.128,1.41,wood,edge)
    # Tread/riser polyline read from the same stair geometry as the plans.
    steps=[(y0,0)]
    for _,_,a,b,_,h in treads:
        steps.extend(((a,h),(b,h)))
    pen(steps,wall,3)
    pen([(y0,.083),(y1,Z-.254)],wall,2)
    for i,(_,_,a,b,_,h) in enumerate(treads):
        if not i%2:pen([(a+.052,h),(a+.052,h+.899)],green,1.2)
    pen([(y0+.052,treads[0][5]+.899),(treads[-1][2]+.052,Z+.899)],green,2.6)
    for i in (0,2,4,6,8):
        y=low[i][1]
        box(y-.213,y+.213,.365,.45,edge)
        pen([(y-.218,.865),(y-.173,.44),(y-.205,0)],edge,2.5)
        pen([(y+.148,.428),(y+.19,0)],edge,2.5)
    x,y,w,d=low[17]
    box(y-.459,y+.415,0,.78,wood,edge,1.3)
    box(y-.346,y+.308,.795,1.578,green,ink,1.5)
    box(y-.392,y-.297,.91,1.48,white,ink,1)
    pen([(7.65,main_top),(7.65,Z)],wall,2)
    name(3.55,5.467,'临街居室',21)
    name(1.44,2.45,f'{len(treads)} 级',18,green)
    name(10.997,2.34,'放映厅',21)
    name(6.588,5.45,'过道',18)
    name(1.202,-.85,'街面',19,graphite)
    name(13.245,-.85,'后场',19,graphite)
    pen([(2.21,-.85),(12.23,-.85)],faint,1.6)
    pen([(11.927,-.729),(12.23,-.85),(11.927,-.971)],graphite,1.6)
    for y,z,label in ((13.3,0,'±0.00'),(6.14,Z,f'+{Z:.2f}'),(14.13,main_top,f'+{main_top:.2f}')):
        u,v=p(y,z)
        line((u,v),(1595,v),faint,1.05,'5 4')
        poly([(u,v),(u+6,v-10),(u+12,v)],green,1,green,close=True)
        text(1596,v-15,label,17,green,'end','num',600)
    line((901,1334),(1596,1334),faint,1.3)
    text(902,1372,'推演依据',21,red,'start',weight=700)
    text(1020,1372,'二层按楼梯平台与临街采光关系布置。',21,ink,'start')
    text(902,1412,'本图记录可漫游场景的尺寸，未采用原取景地实测平面。',20,graphite,'start')

def legend():
    line((63,1478),(1597,1478),ink,2.1)
    text(64,1526,'图例',23,ink,'start',weight=700)
    rect(155,1518,41,13,wall)
    text(213,1525,'墙体',20,ink,'start')
    rect(297,1514,39,21,wood,edge,1.55,2)
    text(353,1525,'家具示意',20,ink,'start')
    line((479,1525),(546,1525),red,3.3,'8 5')
    dot(512,1525,4.3,white,red,2.1)
    text(562,1525,'自动巡游',20,ink,'start')
    dot(699,1525,10,board,red,2.3)
    dot(699,1525,5.6,red)
    text(723,1525,'起点',20,ink,'start')
    line((835,1505),(835,1544),faint,1.5)
    text(879,1525,'平面同尺度 · 单位为米',20,graphite,'start',weight=600)
    x=1220
    for i in range(5):
        rect(x+s*i,1527,s,11,ink if i%2==0 else board,ink,1.15)
    for i in range(6):
        text(x+s*i,1510,str(i),17,ink,font='num',weight=600)
    text(x+5*s+24,1510,'m',17,ink,font='num',weight=600)

if __name__=='__main__':
    draw_lower()
    draw_upper()
    section()
    legend()
    ET.indent(svg,space='  ')
    data=ET.tostring(svg,encoding='utf-8',xml_declaration=True)
    tree=ET.fromstring(data)
    assert not any(k.endswith('href') for n in tree.iter() for k in n.attrib)
    assert not any('nan' in v.lower() for n in tree.iter() for v in n.attrib.values())
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(data)
    print(OUT,len(data),'bytes')
    print(f'首层 {W:.2f} × {D:.2f}，二层 {W:.2f} × {D2:.2f}，层差 {Z:.2f} 米，{len(treads)} 级')
    print('巡游点',len(tour),'分层',list(map(len,stops)),f'闭环投影 {flat:.3f} 米，分层长度核对通过')
