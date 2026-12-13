"""皇朝录像厅 | Playback bench, VHS shells, optical keys and tea corner.
Run with the project Python for the local print atlas and a geometry audit.
Call used.build() from hall after television(). Geometry helpers use millimetres
in object coordinates. The generated assets are original, including the lettering.
"""
from math import sin, cos, tau, pi, hypot, atan2
from pathlib import Path
from random import Random
import craft as c

ATLAS = c.ROOT/'assets/signs/used_print.png'
# Top left, width, height. Surround each piece of print with a mip border.
TILES = {
    'poster':(12,12,1024,552),'sleeve':(1056,12,976,552),
    'ink':(12,590,462,236),'ink2':(492,590,462,236),
    'spine':(976,590,678,88),'spine2':(976,700,678,88),
    'stamp':(1676,590,356,212),'badge':(12,848,650,129),
    'vcr':(12,997,650,129),'display':(680,850,576,107),
    'display2':(680,980,576,107),'tv':(1280,846,750,132),
    'strip':(1280,1000,750,112),'tea':(12,1150,852,536),
    'rim':(12,1710,562,298),'buttons':(884,1150,1136,576),
    'edge':(600,1748,842,131),'table':(1460,1752,566,262),
    'side':(602,1900,842,114)
}
BUTTONS = [
    ('电源','red'),('静音','ash'),('退带','ash'),('录像','red'),
    ('1','cream'),('2','cream'),('3','cream'),('频道+','ash'),
    ('4','cream'),('5','cream'),('6','cream'),('频道-','ash'),
    ('7','cream'),('8','cream'),('9','cream'),('音量+','ash'),
    ('回看','ash'),('0','cream'),('选台','ash'),('音量-','ash'),
    ('倒带','ash'),('放像','green'),('快进','ash'),('停止','ash'),
    ('慢放','ash'),('暂停','ash'),('跟踪','ash'),('复位','ash'),
    ('定时','ash'),('制式','ash'),('画面','ash'),('变速','ash')]
# Pen paths on a 100-unit square. The first title is written by hand.
CHAO=[[(4,9),(16,18)],[(3,34),(14,42)],[(3,88),(17,59)],[(21,19),(53,16)],[(35,3),(34,29)],
      [(22,30),(51,28),(50,57),(23,60),(22,30)],[(23,44),(49,42)],[(17,74),(54,70)],[(36,57),(35,94)],
      [(44,94),(57,70),(60,43),(60,11),(90,8),(91,89),(84,93),(76,86)],[(59,35),(88,31)],[(59,57),(90,55)]]
SHENG=[[(8,18),(90,13)],[(49,3),(48,34)],[(17,37),(83,32)],[(21,50),(86,45),(83,67),(20,69)],
       [(52,48),(51,66)],[(21,50),(18,74),(14,83),(5,94)]]

def print_art():
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont
    r=Random(2199704)
    atlas=Image.new('RGB',(2048,2048),'#433933')
    song='/System/Library/Fonts/Supplemental/Songti.ttc'
    hei='/System/Library/Fonts/STHeiti Medium.ttc'
    def new(key,bg):
        nonlocal im,d,w,h
        w,h=TILES[key][2:]
        im=Image.new('RGB',(w,h),bg)
        d=ImageDraw.Draw(im)
    def txt(x,y,s,size,col,serif=False):
        f=ImageFont.truetype(song if serif else hei,size,index=1 if serif else 0)
        d.text((x,y),s,col,font=f,anchor='mm')
    def save(key):
        x,y,w,h=TILES[key]
        # Small rubs at corners and hairline scanner streaks on aged stock.
        if key in ('poster','sleeve','ink','ink2','tea','stamp','spine','spine2'):
            for i in range(w//2):
                xx=r.choice([r.randint(0,9),w-r.randint(1,11)])
                yy=r.randrange(h)
                d.line((xx,yy,xx+r.randint(-3,4),yy+r.randint(-4,4)),r.choice(['#cdbb91','#e5d4ab','#a89368']),r.randrange(1,4))
        atlas.paste(Image.fromarray(np.pad(np.asarray(im),((8,8),(8,8),(0,0)),mode='edge')),(x-8,y-8))
    def hand(x,y,size,color):
        for index,paths in enumerate([CHAO,SHENG]):
            for pts in paths:
                pos=[(x+index*size*1.06+(u+(50-v)*.091+r.uniform(-1.1,1.1))*size/100,
                      y+(v+r.uniform(-1,1))*size/100-index*size*.037) for u,v in pts]
                for a,b in zip(pos,pos[1:]):
                    d.line([a,b],color,width=r.randint(3,6))
                    d.line([a,(b[0]+2,b[1]+1)],'#244268',1)
    w=h=0
    im=d=None
    cream='#f8eec8';navy='#173b4c';scarlet='#b22e20'
    new('poster','#c9aa79')
    # Original small-format illustrated film insert. Dry print, a faded fold,
    # one earlier return sticker peeking out from under the newer one.
    for y in range(28,522):
        q=min(1,y/265)
        bg=(int(59+181*q),int(109+100*q),int(132+20*q))
        if y>267:bg=(29,81+int(20*cos(y*.044)),97+int(24*cos(y*.044)))
        d.line((22,y,1002,y),bg)
    d.ellipse((382,113,503,234),'#ffe3a1')
    for x,y in [(265,123),(203,106),(311,102),(268,86)]:
        d.line((x-12,y-5,x,y,x+9,y-7),navy,3)
    for _ in range(610):
        x,y=r.randint(22,970),r.randint(269,521)
        ink=r.choice(['#5f9697','#87a5a3','#22445d','#1d4457'])
        if abs(x-450)<r.uniform(3,66):ink=r.choice(['#f9d49c','#dc784d'])
        d.line((x,y,x+r.randint(5,32),y-1),ink,r.randint(1,3))
    d.polygon([(22,337),(125,309),(258,309),(351,371),(479,388),(636,485),(664,523),(22,523)],'#142e3c')
    d.polygon([(125,310),(156,119),(195,119),(225,310)],cream)
    for i,y in enumerate([152,228]):
        d.polygon([(151-12*i,y),(200+12*i,y),(206+12*i,y+36),(145-12*i,y+36)],scarlet)
    d.rectangle((140,103,210,120),navy)
    d.rectangle((150,73,200,101),cream)
    d.polygon([(127,75),(174,42),(221,75)],scarlet)
    d.rectangle((607,30,998,520),'#1b3541')
    txt(801,83,'彩 色 故 事 片',33,cream,True)
    txt(803,219,'潮声',167,'#f9c059',True)
    d.line((660,332,955,332),'#c0794d',3)
    txt(803,377,'海   边   的   夜',35,cream)
    txt(804,442,'配乐    《守灯》',29,'#eec885',True)
    d.rectangle((39,410,317,497),'#bd5230')
    d.rectangle((54,396,348,487),'#ede1c1',outline='#aa906e',width=3)
    txt(202,428,'午场   ·   留用',34,scarlet,True)
    txt(202,463,'皇朝     HC  ·  017',24,navy)
    d.line((591,13,597,538),'#958566',3)
    d.line((596,13,602,538),'#e0ceb0',2)
    save('poster')
    new('sleeve','#d3cbb7')
    d.rectangle((0,0,w,98),navy)
    for i,color in enumerate(['#cf995b','#b34b2e','#a73026','#7a3525']):
        d.polygon([(16,112+66*i),(695,112+66*i),(845,275+66*i),(16,275+66*i)],color)
    for j in range(4):
        d.arc((542+j*26,95+j*23,951-j*26,503-j*23),140,356,cream,12)
    txt(208,284,'180',193,cream)
    txt(266, 50,'高 密 度 录 像 带',47,cream,True)
    txt(250,494,'E - 180    /    PAL',56,navy)
    txt(716,52,'标准带速',37,cream)
    d.rectangle((604,335,911,458),'#f0e0b4',outline='#9d592e',width=3)
    txt(753,398,'备用带',67,'#3a4255',True)
    save('sleeve')
    for j,key in enumerate(['ink','ink2']):
        new(key,'#e9d9af')
        d.rectangle((13,12,w-14,h-13),outline=scarlet,width=3)
        d.rectangle((14,14,w-15,47),scarlet)
        txt(229,30,'皇 朝 录 像 厅     H C  ·  0'+('17' if not j else '31'),25,cream)
        d.line((23,177,440,177),'#846d57',2)
        if not j:hand(104,53,123,'#243858')
        else:txt(227,113,'夜　渡',91,'#283952',True)
        txt(232,201,'放 映 后 请 倒 带 至 片 首',21,navy,True)
        save(key)
    for j,key in enumerate(['spine','spine2']):
        new(key,'#e8d6b1')
        d.rectangle((0,0,150,88),scarlet)
        txt(72,44,'HC 017' if not j else 'HC 031',33,cream)
        txt(373,43,'潮　声' if not j else '夜　渡',62,navy,True)
        txt(587,44,'午 场' if not j else '晚 场',32,scarlet,True)
        save(key)
    new('stamp','#e8c375')
    d.rectangle((9,9,346,202),outline=scarlet,width=6)
    txt(176,70,'归  还',76,scarlet,True)
    txt(176,152,'九七年十月',44,scarlet,True)
    save('stamp')
    for key,title in [('badge','海星   录像机     HX - 630'),('vcr','海星   放像机     HX - 405')]:
        new(key,'#202321')
        txt(323,50,title,46,'#eee3c7')
        txt(323,102,'四 磁 头　　　自 动 跟 踪　　　立 体 声' if key=='badge' else '高 清 晰 度　　　自 动 倒 带',23,'#a2aaa4')
        save(key)
    for key,s in [('display','SP   0 0 : 1 7 : 2 6'),('display2','LP    − − : − − : − −')]:
        new(key,'#061413')
        d.rectangle((1,1,w-2,h-2),outline='#4e5b53',width=5)
        txt(w//2,h//2,s,55,'#70d9ab' if key=='display' else '#416757')
        save(key)
    new('tv','#393a38')
    txt(370,63,'彩 色 电 视 机    ·    HX  810',53,'#e3d9bb')
    save('tv')
    new('strip','#161818')
    for i,s in enumerate(['退带','倒带','放像','快进','暂停','停止']):
        txt(63+125*i,56,s,42,'#ddd8bd')
    save('strip')
    new('tea','#126250')
    for i in range(4):
        y=[10,32,504,525][i]
        d.line((0,y,w,y),'#f1cd71',5)
    d.ellipse((123,51,717,488),'#f2ddae',outline='#c19240',width=10)
    txt(420,222,'茉莉花茶',115,'#8a2d23',True)
    txt(421,352,'净重   100 克',41,'#1e4d3d',True)
    for x in (73,771):
        for y in [136,253,378]:
            for i in range(5):
                u=x+22*cos(tau*i/5);v=y+22*sin(tau*i/5)
                d.ellipse((u-17,v-17,u+17,v+17),cream)
            d.ellipse((x-8,y-8,x+8,y+8),'#e39c2e')
    save('tea')
    new('rim','#14604e')
    txt(274,143,'花　茶',119,'#f3da86',True)
    save('rim')
    new('buttons','#ac9a7c')
    bg={'red':'#a33221','green':'#376b64','cream':'#d3c7a8','ash':'#5b605f'}
    for i,(v,key) in enumerate(BUTTONS):
        x=142*(i%8);y=144*(i//8)
        d.rectangle((x,y,x+141,y+143),bg[key])
        col='#2f3231' if key=='cream' else '#efe8d2'
        txt(x+70,y+71,v,79 if len(v)==1 else (43 if len(v)==2 else 34),col)
        if i in (0,5,13,21,25):
            for _ in range(110):
                u=x+r.randint(32,111);k=y+r.randint(48,88)
                d.line((u,k,u+r.randrange(2,11),k-1),bg[key],r.randint(1,3))
    save('buttons')
    new('edge','#282d2f');txt(421,67,'海星   ·   录像机遥控器',66,'#b7ac90');save('edge')
    new('side','#d3cbb7');txt(421,57,'E - 180    ·    高 密 度 录 像 带',53,navy);save('side')
    new('table','#ecdcaf');d.rectangle((12,12,554,250),outline=scarlet,width=4)
    txt(278,79,'茶  叶  自  取',60,scarlet,True);txt(282,182,'用后请盖好茶罐',42,navy,True);save('table')
    g=np.random.default_rng(17973)
    a=np.asarray(atlas,dtype='float32')
    low=np.asarray(Image.fromarray(g.normal(0,2.6,(113,113)).astype('f')).resize((2048,2048)))
    a+=(g.normal(0,3.6,(2048,2048))+low)[:,:,None]
    ATLAS.parent.mkdir(exist_ok=True,parents=True)
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save(ATLAS)

def mat(key):return 'used_'+key
def materials():
    for n,col,r,m in [
        ('bakelite','24282a',.41,.08),('shell','373a3a',.51,.03),('dark','101414',.63,.01),
        ('film','39221e',.30,.26),('cream','dacca9',.57,.05),('ash','676863',.51,0),
        ('red','9f3220',.47,.03),('green','256350',.4,.08),('tin','c4c2b4',.27,.67),
        ('gold','dfb268',.28,.63),('band','d2a044',.57,.02),('cork','915b32',.89,0),
        ('board','763426',.49,.03)]:
        c.material(mat(n),'#'+col,r,m)
    c.material(mat('glass'),'#afc9ca',.18,.09,alpha=.135)
    c.material(mat('print'),tex=ATLAS.name,rough=.62)

def decal(verts,key,uv=((0,0),(1,0),(1,1),(0,1)),part=None):
    x,y,w,h=TILES[key]
    if part is not None:
        x+=(part%8)*142+9;y+=(part//8)*144+14;w,h=124,116
    c.face(verts,mat('print'),[((x+u*w)/2048,1-(y+(1-v)*h)/2048) for u,v in uv])

class Local:
    def __init__(self,x,y,z=.7865,a=0):
        self.pos=x,y,z
        self.rot=c.rotator(a)
        self.a=a
    def p(self,x,y,z):
        return c.add(self.pos,c.mul(self.rot((x,y,z)),.001))
    def b(self,x,y,z,w,d,h,m,bev=0,turn=0,tilt=0):
        c.box(self.p(x,y,z),(w*.001,d*.001,h*.001),mat(m),
              (tilt,0,self.a+turn) if tilt else self.a+turn,bev*.001)
    def rod(self,a,b,r,m,n=12,r2=None):
        c.rod(self.p(*a),self.p(*b),r*.001,mat(m),n,None if r2 is None else r2*.001)
    def disk(self,x,y,z,h,r,m,n=24,r2=None):
        self.rod((x,y,z),(x,y,z+h),r,m,n,r2)
    def print(self,x,y,z,w,h,key,tilt=0,a=0,part=None):
        rot=c.rotator((tilt,0,a))
        decal([self.p(*c.add((x,y,z),rot((u*w/2,v*h/2,0)))) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],key,part=part)
    def loop(self,x,y,z,w,d,r,m,warp=0,n=30):
        # A faceted oval band with a slight deformation, closed as one ribbon.
        def p(i,j):
            t=tau*i/n;ds=1+warp*cos(3*t+.8);b=tau*j/6
            return self.p(x+(w*ds+r*cos(b))*cos(t),y+(d*ds+r*cos(b))*sin(t),z+r*sin(b))
        for i in range(n):
            for j in range(6):
                c.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],mat(m))

def cassette(f,opened=False,z=0):
    # VHS housing 187 × 103 × 25 mm. Opaque surfaces end at the actual
    # cut-outs. Only the small window panes use a transparent material.
    body='shell' if opened else 'bakelite'
    f.b(0,0,z+1.7,187,103,3.4,body,1.1)
    for s in [-1,1]:
        f.b(92*s,-4,z+13,3,94,20,body,.6)
        f.b(0,41*s-1,z+12,181,3,18,'dark')
    f.b(0,-49,z+13,181,4.8,19,body,.5)
    f.b(0,46.5,z+13.4,187,10,22.3,'bakelite',1)
    f.b(0,40.9,z+23,184,1.2,2,'dark')
    # Recessed upper deck and ribbed intake flap.
    for y,h in [(-36,31),(30.25,19.5)]:
        f.b(0,y,z+23,187,h,4,body,.55)
    for s in [-1,1]:
        f.b(s*81,0,z+23,25,41,4,body,.5)
        for i in range(11):
            f.b(s*81,-17+i*3.4,z+25.23,12.2,1,.46,'ash' if i==7 else 'bakelite')
        for i in range(7):
            f.b(s*(74+2*i),46.5,z+24.8,.8,7,.49,'shell')
    f.b(0,0,z+23,53,41,4,body,.5)
    # Split the tape length asymmetrically between the two reels.
    for s in [-1,1]:
        x=s*47.5
        radius=37.6 if (s>0)==opened else 21.4
        f.disk(x,0,z+3.5,1.25,39,'ash',32)
        f.disk(x,0,z+4.75,13.2,radius,'film',36)
        f.disk(x,0,z+17.95,1.15,radius,'film',36)
        f.disk(x,0,z+19.1,.55,17.88,'cream',28)
        f.disk(x,0,z+19.65,.44,15.3,'ash',24)
        f.disk(x,0,z+20.09,.66,13.1,'cream',24)
        f.disk(x,0,z+20.75,.36,8.3,'dark',20)
        for i in range(6):
            a=tau*i/6+s*.15
            f.b(x+7.5*cos(a),7.5*sin(a),z+21.25,3.7,2.7,.49,'cream',turn=a)
        f.b(x,0,z+24.23,41.95,40.99,.44,'glass')
        for k in [-1,1]:
            f.b(x+20.6*k,0,z+24.67,.86,41,.42,'ash')
            f.b(x,20.14*k,z+24.67,40.4,.72,.42,'ash')
        for y in [-42.5,33.74]:
            f.disk(s*86,y,z+25,.52,2.45,'dark',12)
            f.disk(s*86,y,z+25.52,.18,1.9,'tin',10)
            for u in [0,pi/2]:
                f.b(s*86,y,z+25.79,3.1,.73,.16,'dark',turn=.44+u)
        # Free magnetised strip passes over two guides behind the flap.
        f.disk(s*88.4,37,z+4,14.4,2.2,'tin',10)
        dx=(88.4-47.5-radius)*s
        f.b(s*(88.4+47.5+radius)*.5,18,z+11,.22,hypot(dx,37),12.65,'film',
            turn=-atan2(dx,37))
    f.b(0,39.65,z+11,176.8,.24,12.65,'film')
    # The copy in the opened box has a handwritten title and a matching insert.
    f.b(0,-1,z+25.23,49,33,.46,'cream')
    f.print(0,-1,z+25.85,48,26,'ink' if opened else 'ink2')
    f.print(-3,-51.9,z+13,112,14.7,'spine' if opened else 'spine2',pi/2)
    for q in range(12):
        f.b(-19.25+3.5*q,24,z+25.18,1,5 if q%4 else 7,.36,'ash')
    v=[f.p(u,t,z+25.55) for u,t in [(-6,30),(6,30),(0,37)]]
    c.face(v,mat('cream'))

def open_case():
    f=Local(4.827,13.718,a=.105)
    f.b(0,0,1.55,207,122,3.1,'board',1.13)
    for s in [-1,1]:
        f.b(101*s,-.4,10.8,5,119,15.4,'board',1.3)
        f.b(0,58.85*s,7.1,197,4.3,8,'board',1.05)
        f.b(99*s,-.5,18.91,4,112,.82,'cream')
        f.rod((s*25,61,18.5),(s*101,61,18.5),3.7,'board',12)
    cassette(f,True,3.1)
    # The insert sits inside a hinged cover, its front facing the aisle.
    angle=1.211
    def h(u,v,z):
        return u,61+v*cos(angle)-z*sin(angle),18.5+v*sin(angle)+z*cos(angle)
    f.b(*h(0,60,0),207,120,4,'board',1.25,tilt=angle)
    f.b(*h(0,60,2.62),198,110,1.24,'cream',tilt=angle)
    f.print(*h(0,60,3.67),195,106,'poster',angle)
    for s in [-1,1]:
        f.b(*h(s*101,61,5.1),4.1,115,7.7,'board',.87,tilt=angle)
        f.b(*h(s*71,115.8,5.6),23,4.1,6.4,'board',.83,tilt=angle)

def spare():
    f=Local(5.229,13.884,a=.185)
    # Worn paper sleeve, with one open end and part of an old shell projecting.
    f.b(0,0,.55,191,109,1.1,'cream')
    f.b(-25,-.35,13.65,187,103,25.1,'shell',1.6)
    for s in [-1,1]:
        f.b(0,s*53.86,14.2,191,1.28,26.2,'cream')
    f.b(94.85,0,14.2,1.3,106,26.2,'cream')
    f.b(0,0,27.9,191,109,1.2,'cream')
    f.print(0,0,28.92,190,108,'sleeve')
    f.print(0,-54.95,14,185,24,'side',pi/2)
    f.b(-107,-.2,26.45,15,101,.47,'bakelite')
    for i in range(20):
        f.b(-107,-44+i*4.57,26.99,11.6,1,.57,'ash' if i==7 else 'shell')
    for j in range(2):
        x=67+j*4.6
        f.b(x,0,29.56,2.24,110,1.05,'band',turn=.013)
        for s in [-1,1]:
            f.b(x-s*.7,s*55.11,14.7,2.24,1.16,29.4,'band')

def remote():
    f=Local(4.531,13.617,a=-.269)
    # Tapered three-piece casing with an IR window, softened key tops and
    # polished patches under the frequently used programme and play keys.
    for z,w,d,h,m,b in [(5.4,46,177,10.8,'bakelite',3.9),(11.5,47,176,1.4,'dark',.45),
                        (15.3,47.4,177.5,6.2,'shell',2.5),(18.91,42.6,166,1.02,'bakelite',.42)]:
        f.b(0,0,z,w,d,h,m,b)
    f.b(0,88.85,11,30,2.2,8,'dark',.91)
    f.disk(-13,78,19.42,.6,1.8,'red',10)
    for i,(_,col) in enumerate(BUTTONS):
        x=(i%4-1.5)*10.04;y=66-17*(i//4)
        f.b(x,y,19.81,9.77,10.7,.78,'dark',.31)
        f.b(x,y,21.32,9.24,9.8,2.31,col,1.1)
        f.print(x,y,22.83,7.33,7.36,'buttons',part=i)
    f.print(0,-68,19.96,37.15,6.67,'edge')
    for i in range(3):
        f.b(0,-74-i*2,19.62,29,1,.4,'ash' if i==1 else 'shell')

def hardware():
    f=Local(3.83,13.606,.866)
    # Raised custom metal logotype, assembled from strokes rather than a decal.
    f.b(-332,-1.6,0,137,3.2,40,'dark',1.3)
    def stroke(x,y,u,v,w=2.9):
        f.rod((x,-4.42,y),(u,-4.42,v),w/2,'gold',7)
    for i in range(5):
        a=pi/2+i*tau/5
        v=[(-379,-5.02,0),(-379+15*cos(a),-5.02,15*sin(a)),
           (-379+6*cos(a+pi/5),-5.02,6*sin(a+pi/5))]
        c.face([f.p(*q) for q in v],mat('gold'))
        v[2]=(-379+6*cos(a-pi/5),-5.02,6*sin(a-pi/5))
        c.face([f.p(*q) for q in v[::-1]],mat('gold'))
    for base,parts in [
      (-342,[(1,3,5,0),(0,10,4,7),(0,-12,5,-4),(9,13,5,5),(8,9,28,9),
             (10,4,7,-9),(10,4,26,4),(26,4,24,-13),(24,-13,19,-12),
             (5,-2,30,-2),(7,-9,29,-9),(15,2,18,0),(14,-4,17,-7)]),
      (-302,[(3,13,3,2),(25,13,25,2),(3,13,25,13),(3,8,25,8),(3,2,25,2),
             (6,0,1,-7),(5,-3,26,-3),(13,0,13,-13),(5,-8,25,-8),(0,-13,29,-13)])]:
        for x,y,u,v in parts:stroke(base+x-8,y,base+u-8,v,2.33)
    f.print(-179,-.51,0,146,25,'tv',pi/2)
    for j in [0,1]:
        f=Local(3.83,13.559,.194+.246*j)
        f.print(-109,-.54,35,245,48,'badge' if j else 'vcr',pi/2)
        f.print(252,-.49,90,110,21,'display' if j else 'display2',pi/2)
        f.print(202.5,-.58,59,220,19,'strip',pi/2)
        for k in range(4):
            f.rod((-294+18*cos(pi/5*k+.6),-32.55,61+18*sin(pi/5*k+.6)),
                  (-294+18*cos(pi/5*k+.6),-33.41,61+18*sin(pi/5*k+.6)),1.45,'tin',8)
        for k,m in enumerate(('cream','red')):
            x=50+27*k
            f.rod((x,0,36),(x,-2.5,36),8.4,'tin',14)
            f.rod((x,-2.5,36),(x,-3.2,36),6.9,m,14)
            f.rod((x,-3.2,36),(x,-3.74,36),3,'dark',10)

def tea():
    # Thin heatproof mats make the bases meet the existing wood top exactly.
    for x,y,z,r,h in [(3.036,13.742,.7865,63,7.5),(2.641,13.912,.7865,94,3.5)]:
        f=Local(x,y,z)
        f.disk(0,0,0,h-.7,r,'cork',32,r-1)
        f.disk(0,0,h-.7,.7,r-2,'cream',32)
        f.loop(0,0,h+.26,r-5,r-5,.59,'board',n=34)
    for i in range(3):
        f=Local(5.52,3.56+.21*i,.8595)
        f.disk(0,0,0,5.5,60,'cork',24,57)
        f=Local(5.78,3.61+.252*i,.8595)
        f.disk(0,0,0,1.5,90,'cork',24)
    f=Local(5.665,4.567,.946)
    f.disk(0,0,0,6,58,'cork',24,54)
    # Tin seen from the aisle, curved two-colour wrapper and pressed rolled rim.
    f=Local(5.482,3.366,.8595,-1.41)
    for z,h,r,m,top in [(0,3,53,'gold',53),(3,103,51,'green',51),
                        (106,3,52,'gold',52),(109,10,53,'green',53),(119,2,53,'gold',53),
                        (121,.8,49,'green',49)]:
        f.disk(0,0,z,h,r,m,36,top)
    for j in range(18):
        p=[(j/18,0),((j+1)/18,0),((j+1)/18,1),(j/18,1)]
        decal([f.p(51.57*sin((u-.5)*2.73),-51.57*cos((u-.5)*2.73),10+88*v)
               for u,v in p],'tea',p)
    f.print(0,0,122.2,67,34,'rim')
    # Spoon lying beside the caddy, formed from a shallow dished mesh.
    f=Local(5.646,3.361,.8595,-1.44)
    for j in range(20):
        def cap(k,s):
            a=k*tau/20
            return f.p(14*s*cos(a),38+22*s*sin(a),.45+6*s*s)
        for i in range(3):
            a=i/3;b=(i+1)/3
            pts=[cap(j,a),cap(j,b),cap(j+1,b)]
            if i:pts.append(cap(j+1,a))
            c.face(pts,mat('tin'))
    f.rod((0,-69,1.37),(0,17,5.934),1.37,'tin',10,1.85)
    f.b(0,-52,1.69,7,31,1.6,'tin',.61,tilt=.045)
    f=Local(5.842,3.372,.8595,-1.52)
    f.b(0,0,.63,167,95,1.26,'cream',.36)
    f.print(0,0,1.61,161,80,'table')

def build():
    materials()
    c.group('Playback_media')
    open_case()
    cassette(Local(5.139,13.599,a=-.164))
    spare()
    remote()
    f=Local(4.68,13.565,a=.293)
    f.loop(0,0,.91,39,26,.91,'band',.158)
    f=Local(5.387,13.605,a=.14)
    f.b(0,0,.47,98,61,.94,'cream')
    f.print(0,0,1.36,95,57,'stamp')
    c.group('Playback_controls')
    hardware()
    c.group('Tea_used')
    tea()

def audit():
    import numpy as np
    build()
    total=0
    for group,mats in c.groups.items():
        triangles=0
        xyz=[]
        for name,s in mats.items():
            assert name.startswith('used_') and name in c.M
            v=np.frombuffer(s.v,dtype=np.float32).reshape(-1,8)
            t=np.frombuffer(s.i,dtype=np.uint32).reshape(-1,3)
            assert np.isfinite(v).all() and t.max()<len(v)
            p=v[t,:3].astype(float)
            q=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            assert np.linalg.norm(q,axis=1).min()>1e-13,(group,name)
            triangles+=len(t)
            xyz.extend(v[:,:3])
        print(group,triangles,'triangles',len(mats),'surfaces',np.min(xyz,0),np.max(xyz,0))
        total+=triangles
    print(total,'triangles',len(c.M),'materials',ATLAS.name)
    assert total<=25000
    # All separate props fit within the usable cabinet depth. The cable to
    # the right speaker descends to the shelf only behind Y 14.1.
    props=[]
    for fn in [open_case,lambda:cassette(Local(5.139,13.599,a=-.164)),spare,remote]:
        c.groups.clear()
        c.group('test')
        fn()
        pts=np.concatenate([np.frombuffer(a.v,dtype='f').reshape(-1,8)[:,:3] for a in c.groups['test'].values()])
        pts=pts[:,[0,2,1]]*[1,-1,1]
        lo=pts.min(0);hi=pts.max(0)
        assert lo[0]>4.36 and hi[0]<5.51 and lo[1]>13.475 and hi[1]<14.10 and lo[2]>=.78649
        assert all(np.any(lo>b) or np.any(a>hi) for a,b in props)
        props.append((lo,hi))
        print(fn.__name__,lo.round(5),hi.round(5))

if __name__=='__main__':
    print_art()
    audit()
