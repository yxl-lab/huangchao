from craft import ROOT
from PIL import Image,ImageDraw,ImageFont
import numpy as np, math,random,subprocess
out=ROOT/'assets/signs';r=random.Random(1997);g=np.random.default_rng(27)
def canvas(w,h,bg):
 global im,d
 im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
def label(p,s,n,c='#482e20',song=1):
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc' if song else '/System/Library/Fonts/STHeiti Medium.ttc',n,index=1 if song else 0)
 d.text(p,s,fill=c,font=font,anchor='mm',stroke_width=max(0,n//66),stroke_fill=c)
def save(key,amount=4):
 w,h=im.size
 a=np.array(im).astype(float)
 f=g.normal(0,amount,(h,w))+np.array(Image.fromarray(g.normal(0,amount,(h//34+2,w//34+2)).astype('f')).resize((w,h)))
 Image.fromarray(np.clip(a+f[:,:,None],0,255).astype('uint8')).save(out/(key+'.png'))
for k,s in enumerate(['好片连映','皇朝录像厅','免费茶水','欢迎光临','内地港台欧美','放映中','楼上','放映厅','  泳  池  ','请勿吸烟','茶水自取']):
 w,h= (880,340) if k!=1 else (1160,340)
 if k in [3,4]: w,h=(340,1160)
 canvas(w,h,'#e5d7b4' if k!=5 else '#a21e18')
 if k==3:
  for i,c in enumerate(s):label((170,153+280*i),c,236,'#ad2419')
 elif k==4:
  for i,c in enumerate(s):label((86+(i%2)*161,202+380*(i//2)),c,144,'#9e211e')
 else:
  d.rectangle((13,13,w-13,h-13),outline='#945332',width=4)
  label((w/2,h/2),s,int(w/(len(s)+.6)),'#ae2a1b' if k!=5 else '#fff3c8',k!=1)
 save('sign'+str(k))
canvas(564,790,'#dfcfab')
d.rectangle((12,10,551,778),outline='#9f3930',width=4)
for j,title in enumerate(['观 影 须 知','本 日 放 映']):
 label((282,70+j*380),title,54,'#ab3020');d.line((60,119+j*380,504,119+j*380),'#8f3020',3)
for j,s in enumerate(['凭票入场　对号入座','爱护公物　请勿喧哗','录像带请于次日归还','午场　　一点　潮声','晚场　　六点　夜渡','夜场　　九点　末路飞车']):
 label((282,180+(j%3)*70+(j//3)*380),s,38)
save('notice')
canvas(1140,760,'#ded2b3')
d.rectangle((17,17,1123,743),outline='#70412d',width=8)
label((570,95),'坚 持 锻 炼　强 健 体 魄',73,'#803e31',0)
d.rectangle((35,159,1105,620),fill='#8cb6af')
for x in range(35,1105,26):
 d.rectangle((x,145,x+22,208),'#bbba94')
for i in range(610):
 x,y=r.randint(43,1054),r.randint(216,602)
 d.line((x,y,x+r.uniform(3,49),y+r.uniform(-4,3)),r.choice(['#e9d5aa','#739798','#a7b898']),3)
for i in range(9):
 x,y=105+108*i,280+(i%3)*110
 d.ellipse((x-20,y-13,x+20,y+27),'#a46e4a');d.pieslice((x-23,y-20,x+23,y+16),158,374,'#49393a')
 d.arc((x-66,y+16,x+57,y+68),174,338,'#995036',11)
label((567,675),'游 泳 前 请 做 好 准 备 活 动　　　注 意 卫 生　　遵 守 秩 序',29)
save('pool')
canvas(632,810,'#d0bc95');label((310,63),'桦林工人报',84)
for c in range(3):
 x=16+205*c
 for j in range(33):
  y=131+20*j
  for a in range(13):d.rectangle((x+a*15,y,x+a*15+r.randint(7,12),y+r.randint(8,14)),'#796b55')
 d.line((x-5,124,x-5,789),'#69583d')
d.rectangle((23,136,405,285),'#d8c5a8'); label((210,196),'秋季文体活动',49);label((210,253),'职工家属踊跃参加',33)
save('paper')
canvas(1024,1024,'#435952')
for j in range(8):
 for k in range(8):
  x=k*128;y=j*128;c=r.choice(['#292d28','#956348','#bab197','#1d2926','#994535','#243f4d','#c9b084','#3d3030','#272620'])
  ink='#f6d08d' if c not in ['#bab197','#c9b084'] else '#30261f'
  d.rectangle((x,y,x+127,y+127),c)
  d.rectangle((x+12,y+6,x+116,y+122),outline=ink,width=1)
  for a in [22,29,102]:d.line((x+17,y+a,x+111,y+a),ink,2)
  label((x+64,y+60),r.choice(['夜渡','归乡','潮声','往事','秋水','星海','黄昏','流年','林场','旧梦','无声','海风','恋曲']),33,ink)
  label((x+64,y+88),'HC · %03d'%(k+j*8),13,ink)
save('spines')
canvas(1024,1024,'#182424')
for j in range(980):
 a=math.cos(j*.007);d.line((0,j+30,1024,j+30),(35+int(10*a),58+int(9*a),53+int(9*a)))
d.rounded_rectangle((95,255,929,768),radius=58,fill='#b98340',outline='#f9d28a',width=12)
d.rounded_rectangle((129,286,895,720),radius=40,fill='#662c21')
for x in (315,710):
 d.ellipse((x-138,387,x+138,663),fill='#161f1b',outline='#e7b967',width=10)
 d.ellipse((x-65,460,x+65,590),fill='#e7c67b')
 for j in range(6):
  a=j*math.pi/3;xx=x+46*math.sin(a);yy=525+46*math.cos(a);d.ellipse((xx-11,yy-11,xx+11,yy+11),'#293833')
label((512,366),'皇  朝',100,'#f1d593')
icon=ROOT/'tmp/Huangchao.iconset';icon.mkdir(exist_ok=True)
for n in [16,32,128,256,512]:
 for sc in [1,2]:im.resize((n*sc,n*sc),Image.Resampling.LANCZOS).save(icon/('icon_%dx%d'%(n,n)+('@2x' if sc==2 else '')+'.png'))
subprocess.run(['iconutil','-c','icns',str(icon),'-o',str(ROOT/'assets/Huangchao.icns')],check=True)
canvas(1920,1080,'#171e1b')
label((960,413),'桦  林      一 九 九 七',38,'#d3ad73')
label((960,537),'皇 朝 录 像 厅',102,'#e5d6b6')
label((960,686),'好 片 连 映　　　免 费 茶 水',28,'#c5a87a')
im.save(ROOT/'game/launch.png')
