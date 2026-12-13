"""皇朝录像厅 • original two-/three-ink carton art, tickets, ledger & price boards.
Titles, artwork, rental codes and all prices are fictional props.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import pi,cos,sin
import random
out=Path(__file__).resolve().parents[1]/'assets/signs'
out.mkdir(exist_ok=True,parents=True)
r=random.Random(978311)
np_rng=np.random.default_rng(9103)
cream='#f5e4b9';paper='#ede3c9';red='#aa3022';blue='#214969';gold='#efb643'
green='#144f46';ink='#20231f';dark='#192026';rose='#e89070'
@lru_cache(None)
def ft(n,k=0):
    if k=='h':return ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',n,index=1)
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',n,index=k)
def start(w,h,b):
    global im,d
    im=Image.new('RGB',(w,h),b)
    d=ImageDraw.Draw(im)
def t(x,y,s,n,c,k=0,anchor='mm',stroke=0):
    d.text((x,y),s,fill=c,font=ft(n,k),anchor=anchor,stroke_width=stroke)
def dot(x,y,w,c):d.ellipse((x-w,y-w,x+w,y+w),fill=c)
def ring(x,y,w,c,b=3):d.ellipse((x-w,y-w,x+w,y+w),outline=c,width=b)
def rect(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),fill=c)
def line(v,c,w=3):d.line(v,fill=c,width=w,joint='curve')
def frame(w,h,c,s=12,b=3):d.rectangle((s,s,w-s-1,h-s-1),outline=c,width=b)
def age(image,m=4):
    a=np.array(image,dtype='int16')
    for b in [0,1,2]:a[:,:,b]+=np_rng.normal(0,m/2,a.shape[:2]).astype('int16')
    a+=np_rng.normal(0,m,(*a.shape[:2],1)).astype('int16')
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def save(name,image,m=5):
    age(image,m).save(out/('vshop_'+name+'.png'),compress_level=2)
def atlas(name,cols,items,w,h,draw):
    target=Image.new('RGB',(cols*w,((items+cols-1)//cols)*h))
    for k in range(items):
        draw(k)
        assert im.size==(w,h)
        target.paste(im,(w*(k%cols),h*(k//cols)))
    save(name,target,5)
titles=['夜班电车','芦苇荡','末路飞车','旧站来信','潮声','夜渡','小巷春秋','冰河以北',
        '雨夜的钟','明天的路','海上长风','北国琴声','白桦岭','一路往南','松江夏日','码头寻人',
        '青春在唱','山城三月','往日琴声','风从北来','远方有你','夏夜微光','双城月色','陌上归人']
inks=[('#142538','#345062','#c04628',cream),('#424b2e','#8b8b52','#d8b354',paper),
      ('#1c2226','#674237','#9e231e','#fcc573'),('#172f3d','#346778','#d7a06a','#f9e7bd'),
      ('#672b27','#be4736','#ea9948','#ffedb6'),('#19262c','#356168','#9bb094','#d7e2c9'),
      ('#332324','#89614b','#d58647',cream),('#16252d','#2d4f6d','#7c9daf','#faf2d5')]
def cover(k):
    a,b,c,f=inks[k]
    start(512,768,a)
    rect(0,49,512,535,b)
    dot(352,240,144,c)
    for j in range(7):
        y=228+j*18;rect(170,y,352,3+j,b)
    if k in (1,4,7):
        for i in range(3):
            points=[(j*32,358+64*i-r.randint(0,95)+24*sin(.7*j+i)) for j in range(17)]
            d.polygon(points+[(512,588),(0,588)],fill=[c,b,a][i])
        if k==1:
            for x in range(0,540,20):
                h=r.randint(222,464);s=r.randint(-34,33)
                line([(x,588),(x+s,h)],a,3)
                d.polygon([(x+s-5,h+42),(x+s+10,h+28),(x+s*1.3,h-33)],fill=a)
        elif k==4:
            for u,v,ss in [(230,474,1),(132,428,.52),(407,432,.33)]:
                for sign in [-1,1]:
                    d.polygon([(u+4*sign,v),(u+4*sign,v-171*ss),(u+83*sign*ss,v-17*ss)],fill=f if sign<0 else c)
                line([(u-108*ss,v+9),(u+108*ss,v+9)],f,7)
        else:
            for j in range(160):
                x=r.randrange(510);y=r.randrange(80,544)
                line([(x,y),(x+3,y+8)],paper,2)
    else:
        for j in range(17):
            x=j*33;h=r.randint(100,292)
            rect(x,568-h,37,h+18,a)
            for z in range(576-h,546,28):
                if r.random()<.52:rect(x+6,z,10,9,c)
        for x in [94,447]:
            line([(x,98),(x,565)],a,7)
            line([(x-52,144),(x+58,144)],a,6)
        for j in [0,17]:
            line([(0,125+j),(94,144+j),(238,175+j),(333,174+j),(447,144+j),(512,153+j)],a,3)
        if k in (0,3):
            rect(0,425,512,142,a)
            for x in range(-10,500,39):rect(x,428,32,57,f if x%4 else c)
            rect(0,514,512,7,c)
            for x in range(8,510,78):dot(x,551,12,b)
        else:
            for j in range(14):
                y=365+j*13
                line([(0,y),(512,y+int((j-9)*7.2))],c if j%4 else b,3)
    if k%2==0:
        n=min(130,409//len(titles[k]))
        t(259,344,titles[k],n,a,0,stroke=4)
        t(255,339,titles[k],n,f,0,stroke=2)
    else:
        for i,ch in enumerate(titles[k]):
            t(108,126+i*101,ch,95,a,0,stroke=4)
            t(104,122+i*101,ch,95,f,0)
    t(256,25,'银  幕  故  事     •     彩  色  故  事  片',19,f,1)
    t(256,616,['爱  情','抒  情','动  作','文  艺','抒  情','故  事','生  活','探  险'][k]+'    /    国 语',25,f,'h')
    t(256,673,titles[k],53,c)
    t(256,733,'VHS     •     PAL     /     '+str(92+3*k)+' MIN',22,f,'h')
    frame(512,768,f,8,2)
    for i in range(220):
        x=r.choice([r.randint(0,17),r.randint(495,512)])
        y=r.randint(0,768);line([(x,y),(x+1,y+4)],paper,1)
def spine(k):
    a,b,c,f=inks[k%8]
    if k%3==1:a,f=f,a
    start(96,512,a)
    rect(4,8,88,43,c);t(48,29,'VHS',22,f,'h')
    for j,ch in enumerate(titles[k]):
        t(48,110+j*64,ch,52,f,0)
    rect(5,378,86,26,b);t(48,391,'PAL',17,paper,'h')
    rect(6,413,84,85,paper)
    t(48,438,chr(65+k//8)+'-'+str(k+31),24,blue,'h')
    for j in range(12):rect(14+6*j,459,r.randint(1,3),22,ink)
    frame(96,512,b,2,2)
def snack(k):
    title=['香瓜子','雪米饼','牛乳糖','山楂片','花生豆','虾条'][k]
    a,b,c=[(red,gold,cream),(blue,paper,red),(green,cream,gold),('#a23638',cream,green),('#965327',gold,paper),('#c36420',paper,green)][k]
    start(384,512,a)
    for j in range(10):
        y=j*58
        line([(0,y+56),(384,y-25)],b,5)
    dot(192,254,171,b);ring(192,254,157,a,5)
    if k in (0,3):
        for i in range(16):
            q=i*pi/8
            dot(192+51*cos(q),171+51*sin(q),17,c)
        dot(192,171,41,a)
        for z in range(-22,24,11):
            for x in range(-18,22,9):dot(192+x,171+z,3,b)
    else:
        for u,v in [(129,178),(192,152),(244,191)]:
            dot(u,v,30,c);ring(u,v,30,a,4)
            for j in range(6):dot(u+13*cos(j*pi/3),v+13*sin(j*pi/3),3,a)
    t(192,287,title,86 if k<5 else 106,a,0,stroke=1)
    t(192,361,['原味炒货','香脆可口','香浓奶味','酸酸甜甜','五香酥脆','鲜香松脆'][k],28,a,1)
    rect(12,440,360,37,a)
    t(192,458,'北  方  食  品  厂',24,paper,'h')
    for j in range(18):rect(j*24,4,11,13,b);rect(j*24,493,11,13,b)
def marks(k):
    start(576,288,paper)
    if k<6:
        title=['桔 子 汽 水','白 梨 汽 水','山 楂 汽 水','薄 荷 糖','什 锦 糖','果 丹 皮'][k]
        a,b=[(red,gold),(green,'#96ac54'),('#962221',rose),(blue,'#94c6c3'),(red,rose),(red,gold)][k]
        rect(0,0,576,72,a);rect(0,214,576,74,a)
        for j in range(14):dot(8+j*43,33,7,b)
        t(288,141,title,89 if k>=3 else 73,a,0)
        t(288,241,'桦 林 饮 料 厂' if k<3 else '零 售   •   称 重',31,paper,1)
        frame(576,288,b,8,4)
    elif k==6:
        start(576,288,'#f2c28f')
        frame(576,288,red,10,5);frame(576,288,red,20,2)
        t(233,58,'皇 朝 录 像 厅',42,red)
        t(232,134,'入 场 券',78,red)
        t(224,206,'贰 圆     当 日 有 效',31,red,1)
        t(211,246,'NO.  082461',20,ink,'h')
        for i in range(17):line([(428,21+15*i),(428,28+15*i)],red,2)
        t(488,93,'副',46,red);t(488,170,'券',46,red)
        ring(340,153,82,blue,5);ring(340,153,75,blue,2)
        t(340,117,'验 票',27,blue,1);t(340,155,'97.10.18',23,blue,'h');t(340,191,'晚 场',24,blue,1)
    elif k==7:
        start(576,288,'#e8cf96')
        frame(576,288,red,11,4)
        t(288,84,'今 日 票 价',61,red)
        line([(36,139),(540,139)],red,3)
        t(288,202,'每 场  贰 元',71,red,0)
    elif k==8:
        start(576,288,'#82271e');frame(576,288,gold,10,3);frame(576,288,gold,18,2)
        t(288,88,'售票处',100,cream,0)
        t(288,216,'皇  朝  录  像  厅',44,gold,1)
    elif k==9:
        t(288,65,'租  带  须  知',52,red);frame(576,288,blue,9,3)
        line([(32,110),(544,110)],red,3)
        t(288,156,'每盘每日一元',50,blue,1)
        t(288,228,'还带前请倒带',45,blue,1)
    elif k==10:
        t(288,59,'零 售 价 目',48,red,0);frame(576,288,green,10,4)
        t(288,138,'汽水    每瓶  八角',44,green,1)
        t(288,217,'瓜子    每袋  五角',44,green,1)
    else:
        start(576,288,paper);frame(576,288,blue,12,4)
        t(288,74,'VHS     E-180',58,blue,'h')
        line([(36,127),(540,127)],red,4)
        t(288,193,'旧站来信     A-34',53,ink,1)
# Irregular pen paths in a ten by sixteen grid.
pen={
'0':[(7,0),(3,2),(0,11),(1,15),(5,15),(9,11),(10,3),(7,0)],
'1':[(2,4),(7,0),(4,16)],'2':[(0,4),(4,0),(9,1),(9,5),(0,15),(10,14)],
'3':[(1,2),(8,0),(5,7),(9,9),(7,14),(2,16),(0,14)],
'4':[(8,16),(8,0),(0,11),(11,10)],'5':[(10,1),(3,1),(1,7),(8,7),(9,11),(6,15),(1,15)],
'6':[(9,0),(4,4),(0,13),(2,16),(7,15),(9,11),(6,8),(1,9)],
'7':[(1,2),(10,1),(4,15)],'8':[(4,8),(9,3),(8,0),(4,0),(1,4),(8,11),(7,15),(3,16),(0,13),(4,8)],
'9':[(2,16),(8,10),(9,2),(6,0),(1,4),(2,9),(7,8)],'.':[(3,15),(4,16)],'/':[(10,0),(0,16)],
'-':[(1,9),(9,8)],'v':[(0,7),(4,15),(13,0)]}
def scrawl(x,y,s,n=2.4,c='#2e4576'):
    for char in s:
        a=r.uniform(-1.4,1.3);b=r.uniform(-1.1,1.1)
        line([(x+(u-v*.16+a+r.uniform(-.34,.34))*n,y+(v+b+r.uniform(-.29,.29))*n) for u,v in pen[char]],c,r.choice([3,3,4]))
        x+=n*(7 if char=='.' else 14)
def ledger():
    start(1408,920,'#e2d7b5')
    for i in range(5):
        for j in range(80):dot(r.randrange(1408),r.randrange(920),r.choice([1,2,3]),'#d2bc9a')
    for n in range(2):
        x=704*n
        t(x+354,67,'皇朝录像厅     租片登记簿',42,'#2a514b',1)
        t(x+349,129,'一九九七年十月                          第 '+str(26+n)+' 页',22,'#2a514b',1)
        for i in range(12):
            line([(x+38,171+i*63),(x+664,171+i*63)],'#718d81',2)
        for i in [38,176,302,430,552,664]:
            line([(x+i,171),(x+i,864)],'#718d81',2)
        for u,label in zip([108,241,364,492,611],['日期','带号','证号','租金','归还']):
            t(x+u,200,label,29,green,1)
        line([(x+38,228),(x+664,228)],'#995047',2)
        for i in range(10-4*n):
            q=10*n+i;y=246+i*63
            scrawl(x+51,y,'10/'+str(15+q//5),1.79)
            scrawl(x+201,y,str(31+q*3%24),2.13)
            scrawl(x+322,y,str(103+q*17%51),2.02)
            scrawl(x+449,y,'1.0' if i%4 else '2.0',2.03)
            if q<8 or q in [9,10,11]:scrawl(x+585,y,'v',2.7,'#993b29')
        if n==0:
            line([(200,451),(284,473)],red,3)
            scrawl(228,442,'41',1.33,red)
    for i in range(27):
        c=int(145+79*(i/26)**.57)
        col=(c,int(.945*c),int(.779*c))
        for s in [-1,1]:line([(704+s*i,0),(704+s*i,919)],col,1)
    save('ledger',im,4)
if __name__=='__main__':
    atlas('cover',4,8,512,768,cover)
    atlas('spine',12,24,96,512,spine)
    atlas('snack',3,6,384,512,snack)
    atlas('marks',3,12,576,288,marks)
    ledger()
