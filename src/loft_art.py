"""Original printed cotton, illustrated October calendar and everyday paper props.
No stills or input images. Run this generator once before building loft.py.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from math import sin,cos,pi,tau
import calendar,random
import numpy as np
out=Path(__file__).resolve().parents[1]/'assets'/'signs'
out.mkdir(parents=True,exist_ok=True)
r=random.Random(19971003)
nr=np.random.default_rng(2908)
def start(w,h,bg):
    global im,d
    im=Image.new('RGB',(w,h),bg)
    d=ImageDraw.Draw(im)
def text(x,y,t,px,ink,face=1):
    f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',px,index=face)
    d.text((x,y),t,font=f,anchor='mm',fill=ink)
def output(key,weave=False):
    w,h=im.size
    yy,xx=np.indices((h,w),dtype='float32')
    fleck=nr.normal(0,4.2 if weave else 2.8,(h,w)).astype('float32')
    # Interlaced linen on the fabrics and flecked pulp on printed paper.
    if weave:
        fleck += 5.0*np.sin(xx*pi*.5)+4.1*np.cos(yy*pi*.5)+2.9*np.cos((yy+xx)*pi*.5)
        fleck += nr.normal(0,2,(1,w))+nr.normal(0,2.6,(h,1))
    else:
        fleck += -10.5*((xx/w-.5)**4+(yy/h-.5)**4)*10
    pixels=np.asarray(im,dtype='float32')+fleck[:,:,None]
    Image.fromarray(np.uint8(np.clip(pixels,0,255))).save(out/('loft_'+key+'.png'))
def dot(x,y,radius,c):
    d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=c)
def leaf(x,y,a,l,w,ink,line):
    pts=[]
    for i in range(30):
        t=i/29
        u,v=l*t,w*(.13*sin(t*tau)+.97*sin(pi*t)**.8)*(1 if i%2 else .94)
        pts.append((x+u*cos(a)+v*sin(a),y+u*sin(a)-v*cos(a)))
    for i in reversed(range(30)):
        t=i/29
        u,v=l*t,-w*(1.15*sin(pi*t)**.95)*(1 if i%2 else .9)
        pts.append((x+u*cos(a)+v*sin(a),y+u*sin(a)-v*cos(a)))
    d.polygon(pts,ink)
    d.line([pts[0],pts[28]],line,width=max(1,int(l*.018)))
    for i in (5,10,15,20):
        p=(x+l*i/30*cos(a),y+l*i/30*sin(a))
        d.line((p,pts[i+5]),line,1)
        d.line((p,pts[59-(i+5)]),line,1)
def petal(x,y,a,l,w,ink,hi):
    def q(i,j):return x+cos(a)*i+sin(a)*j,y+sin(a)*i-cos(a)*j
    vs=[q(l*(.53+.47*cos(tau*i/23)),w*sin(tau*i/23)*(.87+.19*cos(tau*i/23))) for i in range(23)]
    d.polygon(vs,fill=ink)
    d.line(vs[-6:]+vs[:6],fill=hi,width=max(1,int(w*.124)))
    for j in (-.33,0,.33):
        d.line([q(l*.34,0),q(.69*l,j*w)],fill=hi,width=1)
def posy(x,y,L,palette,light):
    for i in range(6):
        a=(i+r.random())*tau/6
        leaf(x,y,a,L*r.uniform(1.12,1.52),.282*L,r.choice(['#324f44','#496044','#75825a','#48543c']),'#bea965')
    for j in (1,.66,.4):
        for i in range(12):
            a=(i*2.4+j*1.68)
            petal(x,y,a,L*j*r.uniform(.76,1.1),L*j*.39,r.choice(palette),light)
    for i in range(21):
        a=i*2.411
        dot(x+cos(a)*L*.14*r.random(),y+sin(a)*L*.14*r.random(),L*.025,'#eac47b')
# Cotton eiderdown cover. Two offset bouquets, tiny repeating rosettes.
start(1024,1024,'#7a3836')
for y in range(0,1088,64):
    for x in range(-64,1088,64):
        x+=32*(y//64%2)
        for i in range(5):
            a=tau*i/5
            dot(x+5.9*cos(a),y+5.9*sin(a),2.8,'#ac644d')
        dot(x,y,2.8,'#c99264')
for x,y in [(246,242),(744,735)]:
    posy(x,y,143,['#b44541','#ba5246','#db7760','#ca634c'],'#efa478')
    posy(x+141,y-102,74,['#daa570','#d79454','#ca6148'],'#ecc89a')
    posy(x-129,y+126,79,['#cba57a','#c68469','#d49280'],'#efe3af')
for x,y in [(215,747),(758,227),(488,447)]:
    for i in range(7):
        a=tau*i/7
        leaf(x,y,a,r.uniform(80,135),16,'#8c764d','#cc935f')
    posy(x,y,65,['#d58059','#bd6542','#b34c39'],'#e6ad75')
output('bloom',True)
# Shaded window cotton. Very fine plaid at 36 cm per repeat.
start(512,512,'#77958b')
for y in range(0,512,128):
    for dx,c,w in [(9,'#617f73',5),(15,'#bcc2a6',2),(31,'#819d89',9),
                   (75,'#c7c5a5',9),(85,'#456b63',3),(99,'#9da992',1)]:
        d.line((y+dx,0,y+dx,512),c,w)
        d.line((0,y+dx,512,y+dx),'#91a690' if w<5 else '#617d73',max(1,w//2))
for y in range(32,512,128):
    for x in range(54,512,128):
        for i in range(4):
            a=i*pi/2
            petal(x,y,a,12,3,'#c3bd86','#d2d0b0')
output('window',True)
start(512,512,'#d9ccb4')
for x in range(0,512,32):
    d.line((x,0,x,511),'#b29b82',1)
    d.line((x+3,0,x+3,511),'#b8a790',1)
for y in range(32,512,64):
    for x in range(23+32*(y//64%2),512,64):
        dot(x,y,2.5,'#ab715e')
        d.line([(x,y+3),(x+6,y+9),(x+2,y+14)],'#819785',2)
        leaf(x+2,y+6,3.1,9,3,'#7a8f79','#73836f')
output('linen',True)
# Wall calendar. Painted river in autumn with a flight of cranes.
start(768,1120,'#f0e5c9')
navy,red,cream,old='#30404a','#9b3022','#efe5c9','#804531'
for j in range(520):
    c=tuple(round(a+(b-a)*j/520) for a,b in zip((104,145,145),(249,217,167)))
    d.line((0,j,768,j),c)
dot(523,202,77,'#f9d99b')
for row,col in enumerate(['#8d9480','#798677','#57746e','#424e49']):
    pts=[(x,265+38*row-35*sin(x*.014+row*5.45)-18*sin(x*.021)-8*sin(x*.058+row*1.7)+r.random()*5) for x in range(0,770,3)]
    d.polygon(pts+[(768,482),(0,482)],col)
for y in range(379,521):
    d.line((0,y,768,y),r.choice(['#899989','#909c89','#9aa38d']))
    dx=r.uniform(-42,48)
    d.line((516+dx,y,531+dx+r.uniform(-12,59),y),'#e3b374',2)
for x in range(-5,228,24):
    y=508+r.uniform(-35,11)
    d.line((x,y,x-18,y-166),'#482e27',6)
    for j in range(220):
        q=r.uniform(0,1)
        a=x-18+q*9+r.gauss(0,27)
        b=y-222+q*132+r.gauss(0,10)
        dot(a,b,r.uniform(1,9),r.choice(['#994328','#c9682c','#bf5231','#986029','#d98b43']))
for x,y,w in [(229,162,86),(366,106,52),(450,161,36)]:
    def P(a,b):return x+w*a,y+w*b
    d.polygon([P(-.3,.15),P(-.83,-.6),P(-.31,-.27),P(.23,.04),P(.72,-.27),P(.3,.32)],'#f2e8cc')
    d.polygon([P(-.82,-.6),P(-.42,-.42),P(-.33,-.1)],navy)
    d.line([P(-.8,.42),P(.38,.21),P(.82,-.03),P(1,-.04)],'#eee2c1',6)
    dot(*P(.87,-.05),4,red)
d.rectangle((12,12,755,1107),outline=old,width=2)
text(120,75,'秋  江',46,cream,0)
text(165,588,'1997',65,red)
text(400,582,'十  月',57,red,0)
text(607,586,'丁丑年',31,old)
for i,ch in enumerate('日一二三四五六'):
    text(95+i*96,669,ch,30,red if i==0 else navy)
d.line((55,698,713,698),red,3)
for j,row in enumerate(calendar.Calendar(6).monthdayscalendar(1997,10)):
    for i,n in enumerate(row):
        if n:
            x,y=95+i*96,736+j*64
            text(x,y,str(n),44,red if i==0 or n<=2 else navy)
            if n==19:d.ellipse((x-27,y-26,x+26,y+23),outline='#bc6244',width=3)
d.line((55,1026,713,1026),red,3)
text(385,1061,'桦 林 市 日 用 工 业 品 公 司',29,navy)
output('calendar')
# Single atlas for paper, dial and cassette. 4 rows of 3 cells, 512 x 384 each.
start(1536,1536,'#e6d7b9')
def origin(n):
    global X,Y
    X=n%3*512;Y=n//3*384
def box(x,y,u,v,c,border=None,w=1):d.rectangle((X+x,Y+y,X+u,Y+v),fill=c,outline=border,width=w)
def tx(x,y,t,px,c,idx=1):text(X+x,Y+y,t,px,c,idx)
origin(0)
box(0,0,511,383,'#182627')
for j,(unit,vals) in enumerate([('FM  MHz',[88,90,92,94,96,98,100,102,104,106,108]),('AM  kHz',[530,600,700,800,900,1000,1100,1200,1300,1400,1600])]):
    tx(85,50+j*168,unit,28,'#d7ab6d')
    for i,t in enumerate(vals):tx(36+i*44,101+j*167,str(t),18,'#f6dfaa')
    for k in range(101):
        x=36+k*4.4
        box(x,122+j*167,x+2,143+(k%5==0)*21+j*167,'#a3c6bd')
box(246,9,251,369,'#ef5b33')
origin(1)
box(0,0,511,383,'#ede1cd')
for j in range(7):
    box(32,53+j*47,481,53+j*47,'#b9b6a3')
for j,t in enumerate(['','饭留在锅里了。','晚上回来别忘了插门。','明早买点煤，','还有一包红糖。','','十月十九']):
    for i,ch in enumerate(t):
        tx((58 if j<6 else 278)+i*39+r.uniform(-2,2),30+j*47+r.uniform(-2,3),ch,r.randint(31,36),'#355582',0)
origin(2)
box(0,0,511,383,'#d9b27e')
for i in range(6):
    box(28+i*46,26,68+i*46,76,None,red,3)
box(392,26,476,118,None,red,3)
tx(434,72,'邮',39,red)
for y in (165,228,290):
    box(65,y,434,y+1,'#a4815a')
tx(103,352,'国内信封',18,old)
origin(3)
box(0,0,511,383,'#6c2921')
box(15,15,497,368,None,'#ccab6a',3)
box(22,22,490,361,None,'#ccab6a',1)
tx(256,148,'日 记',65,'#dcb975',0)
tx(256,296,'一 九 九 七',24,'#cfaa6e')
origin(4)
box(0,0,511,383,'#e8e3c7')
box(16,19,497,60,'#b33925')
tx(102,42,'A   60',33,cream)
for y in (147,222,297):box(29,y,477,y+2,'#918470')
tx(226,109,'翻 录   10.16',38,'#34455f',0)
origin(5)
box(0,0,511,383,'#f0ddbf')
box(27,12,491,367,None,red,5)
tx(258,84,'桦林市日杂商店',36,old)
tx(258,201,'收  据',75,red)
tx(254,313,'一九九七年十月',30,old)
origin(6)
box(0,0,511,383,'#a4aa89')
box(11,11,500,372,None,cream,4)
tx(256,143,'声 乐 练 习',49,navy)
tx(256,252,'第一册',29,navy)
for i in range(5):box(70,299+i*9,442,300+i*9,navy)
origin(7)
box(0,0,511,383,'#e8dec7')
for j in range(6):
    for k in range(5):box(35,24+j*59+k*6,470,25+j*59+k*6,'#4e4c40')
    for i in range(16):
        u,v=61+24*i,22+59*j+r.randint(0,9)*3
        dot(X+u,Y+v,4,navy)
        box(u+3,v-26,u+4,v,navy)
origin(8)
box(0,0,511,383,'#232b2a')
for y in range(8,380,14):
    for x in range(8,504,14):
        dot(X+x+7*(y//14%2),Y+y,4.5,'#101415')
        d.arc((X+x-4,Y+y-4,X+x+4,Y+y+4),10,154,fill='#777665',width=1)
origin(9)
box(0,0,511,383,'#e4dec0')
box(11,11,500,372,None,navy,4)
tx(261,88,'清 香',59,red)
tx(262,222,'洗 衣 粉',74,navy,0)
tx(261,323,'净重 400 克',28,red)
origin(10)
box(0,0,511,383,'#d6be98')
box(89,20,424,365,None,navy,2)
tx(256,178,'练习簿',53,navy)
tx(256,283,'桦林印刷厂',25,red)
origin(11)
box(0,0,511,383,'#bda684')
for i in range(14):
    box(15,15+i*25,497,17+i*25,'#4e4535')
tx(245,195,'',22,red)
output('print')
