#!/usr/bin/env python3
"""独立几何复核，Python 3 标准库，单线程，不调用引擎或改动资产。
在 video_hall 运行 python3 qa/check_path.py > qa/check_path.txt
所有位置均为建模空间 x、y 水平，z 向上，单位米。
F1 与 F2 独立占据相同的水平坐标，楼梯 S 仅在上下两端连接。
"""
from pathlib import Path
from collections import deque,defaultdict
import json,math,struct,hashlib,sys,os
try:os.nice(10)
except (AttributeError,OSError):pass
GAME=Path(__file__).resolve().parents[1]/'game'
R=.205
XMIN,XMAX,YMIN,YMAX=.205,7.795,-2.765,14.295
START,END=.815,6.04
STAIR=(6.47,7.64)
DF=.025
W,H=321,692
Y0=-2.8
SIZE=W*H
F1,S,F2=0,1,2
NAMES=['首层','楼梯','二层']
HINGES={'Door0':(3.03,5.42,1),'Door1':(4.51,5.42,-1),
        'DoorFront0':(2.92,0,-1),'DoorFront1':(4.56,0,1)}
def read(name):
    return json.loads((GAME/name).read_text())
def checksum(file):
    sha=hashlib.sha256()
    with (GAME/file).open('rb') as f:
        for b in iter(lambda:f.read(1<<18),b''):sha.update(b)
    return sha.hexdigest()[:16]
def load_boxes():
    boxes=[read('hall_data.json'),[],read('upper.json')]
    for x in (3.03,4.51):boxes[F1].append([x,5.80,.05,.76])
    for x in (2.92,4.56):boxes[F1].append([x,-.42,.05,.84])
    index=defaultdict(list)
    for layer in (F1,F2):
        for i,(x,y,w,d) in enumerate(boxes[layer]):
            a,b=x-w*.5,x+w*.5
            c,e=y-d*.5,y+d*.5
            for m in range(math.floor(a-R),math.floor(b+R)+1):
                for n in range(math.floor(c-R),math.floor(e+R)+1):
                    index[layer,m,n].append((i,a,b,c,e))
    return boxes,index

def failure(x,y,l):
    if not XMIN<=x<=XMAX or not YMIN<=y<=YMAX:return '外边界'
    if l==S:
        if STAIR[0]<=x<=STAIR[1] and START<=y<=END:return ''
        return '楼梯侧向边界'
    if l==F1:
        if START<=y<=5.6 and x>5.85:return '首层楼梯侧墙'
        if .615<=y<START and x>5.85 and not STAIR[0]<=x<=STAIR[1]:return '下梯口扶栏'
    else:
        if not .205<=y<=7.285:return '上层边界'
        if x>5.8 and y<6.25 and not (STAIR[0]<=x<=STAIR[1] and y>END):
            return '上层楼梯侧墙'
    for i,a,b,c,d in INDEX.get((l,math.floor(x),math.floor(y)),()):
        if max(a-x,0,x-b)**2+max(c-y,0,y-d)**2<R*R-1e-10:
            return '障碍 #%d %s'%(i,BOXES[l][i])
    return ''

def cell(x,y,layer):
    return round(x/DF)+W*round((y-Y0)/DF)+layer*SIZE
def position(k):
    return round((k%W)*DF,5),round((k%SIZE//W)*DF+Y0,5),k//SIZE
def neighbours(k):
    yield k-1;yield k+1;yield k-W;yield k+W
    if k in LINKS:yield LINKS[k]
def flood(M,start):
    if M[start]!=1:return 0
    q=deque([start]);M[start]=2
    count=0
    while q:
        k=q.popleft()
        count+=1
        for n in neighbours(k):
            if M[n]==1:
                M[n]=2;q.append(n)
    return count
def walkable_grid():
    global LINKS
    LINKS={}
    for i in range(math.ceil(STAIR[0]/DF),math.floor(STAIR[1]/DF)+1):
        for low,up,y in [(F1,S,START),(S,F2,END)]:
            j=math.floor((y-Y0)/DF)
            p=low*SIZE+j*W+i
            q=up*SIZE+(j+1)*W+i
            LINKS[p]=q;LINKS[q]=p
    M=bytearray(SIZE*3)
    for l in (F1,S,F2):
        for j in range(1,H-1):
            y=round(Y0+j*DF,6)
            if (l==S and not START<=y<=END) or (l==F2 and not .205<=y<=7.285):continue
            for i in range(1,W-1):
                if not failure(i*DF,y,l):M[l*SIZE+j*W+i]=1
    reached=flood(M,cell(3.75,-1.65,F1))
    print('入口起点 (3.75,-1.65)，可达格 %d，水平投影面积 %.3f m²'%(reached,reached*DF*DF))
    for l,name in enumerate(NAMES):
        section=M[l*SIZE:(l+1)*SIZE]
        print(' ',name,'连通 %.3f m²，隔离 %.3f m²'%(section.count(2)*DF*DF,section.count(1)*DF*DF))
    scratch=M[:];i=scratch.find(b'\1');islands=[]
    while i>=0:
        n=flood(scratch,i)
        islands.append((n,position(i)))
        i=scratch.find(b'\1',i+1)
    print('独立小空间 %d 组。仅在机位或路线落入其中时构成阻塞。'%len(islands))
    for n,(x,y,l) in sorted(islands,reverse=True)[:8]:
        print('  %s 示例点 (%.3f,%.3f) 面积 %.4f m²'%(NAMES[l],x,y,n*DF*DF))
    return M
def reachable(x,y,l):
    if failure(x,y,l):return False
    k=cell(x,y,l)
    return any(M[n]==2 for n in (k,k+1,k-1,k+W,k-W))

def layer_at(x,y,h):
    if STAIR[0]<=x<=STAIR[1] and START<=y<=END and (h>1.85 or y<5.6):
        return S
    return F2 if h>4.85 else F1
def viewpoints(data):
    if isinstance(data,list):data={str(i):q for i,q in enumerate(data)}
    views={}
    for key,p in data.items():
        if isinstance(p,dict):
            p=next(p[k] for k in ('eye','from','pos','p','position','origin') if k in p)
        if isinstance(p[0],(tuple,list)):p=p[0]
        x,y,h=map(float,p[:3])
        views[key]=(x,y,h,layer_at(x,y,h))
    return views
def inspect_views(views):
    print('机位检查，使用原始眼高')
    passed=0
    for name,(x,y,h,l) in views.items():
        reason=failure(x,y,l)
        connected=reachable(x,y,l)
        passed+=int(connected)
        print('  %-16s (%.3f,%.3f,%.3f) %s %s'%(name,x,y,h,NAMES[l],('通过' if connected else reason or '与入口不连通')))
    print('合法且可达机位 %d / %d'%(passed,len(views)))

def next_layer(prev,x,y,l):
    if l==S:
        if y<START:return F1
        if y>END:return F2
    elif STAIR[0]<=x<=STAIR[1]:
        if l==F1 and prev<START<=y:return S
        if l==F2 and prev>END>=y:return S
    return l
def inspect_tour(data):
    if isinstance(data,dict):data=data['route']
    data=data+[data[0]]
    print('自动路线检查，节点号自 0 起，逐段按 1.5cm 或更细间距取样。')
    l=F1
    n_bad=0;wrong=0;distance=0;length3=0;checks=0
    def elevation(y,level):return 0. if level==F1 else 3.4 if level==F2 else 3.4*(y-START)/(END-START)
    changes=[];dwell=0
    for j,w in enumerate(data):
        x,y=w[:2]
        if j:
            p,q=data[j-1][:2]
            d=math.hypot(x-p,y-q)
            n=max(1,math.ceil(d/.015));distance+=d
            bad=None
            prev=q
            for i in range(1,n+1):
                X=p+(x-p)*i/n;Y=q+(y-q)*i/n
                level=next_layer(prev,X,Y,l)
                if l!=level:changes.append((j-1,j,NAMES[l]+'→'+NAMES[level],round(X,3),round(Y,3)))
                length3+=math.hypot(d/n,elevation(Y,level)-elevation(prev,l))
                l=level;prev=Y
                failure_id=failure(X,Y,l)
                if failure_id and bad is None:bad=(X,Y,l,failure_id)
                checks+=1
            if bad:
                n_bad+=1
                print('  线段 %d→%d 首次阻挡 (%.4f,%.4f) %s %s'%(j-1,j,bad[0],bad[1],NAMES[bad[2]],bad[3]))
        if j<len(data)-1 and not reachable(x,y,l):
            wrong+=1
            print('  节点 #%d %s (%.3f,%.3f) 不可达 %s'%(j,NAMES[l],x,y,failure(x,y,l)))
        if j<len(data)-1 and len(w)>5 and isinstance(w[5],(int,float)):dwell+=w[5]
    print('  转层',changes)
    print('  水平路径长 %.3f m，含坡度长 %.3f m，驻留 %.2f s，采样 %d 次。'%(distance,length3,dwell,checks))
    print('  可达节点 %d / %d，无遮挡直线段 %d / %d'%(len(data)-1-wrong,len(data)-1,len(data)-1-n_bad,len(data)-1))
    print('  线段包括首尾闭环，节点和驻留仅计一次。')

def inspect_mesh(views):
    gl=read('models/hall.gltf')
    f=(GAME/'models'/gl['buffers'][0]['uri']).open('rb')
    def stream(key,pos):
        a=gl['accessors'][key];b=gl['bufferViews'][a['bufferView']]
        f.seek(b.get('byteOffset',0)+a.get('byteOffset',0))
        if pos:
            assert a['componentType']==5126
            stride=b.get('byteStride',12)
            return struct.iter_unpack('<3f%dx'%(stride-12),f.read(a['count']*stride))
        fmt,size={5125:('<3I',4),5123:('<3H',2)}[a['componentType']]
        return struct.iter_unpack(fmt,f.read(a['count']*size))
    h0=1.58;h2=4.98
    floors=[(h0,F1,YMIN,YMAX),(h2,F2,.205,7.285)]
    stairs=[(h0,S,START,END)]
    print('网格切面，首层代表眼高 %.3f，二层 %.3f，楼梯按 1.58+3.40*(y-.815)/5.225 斜面切片。'%(h0,h2))
    def places(node,payload):
        hinge=HINGES.get(node)
        if not hinge:return [(x,-z,y) for x,y,z in payload]
        a,b,s=hinge
        return [(a+s*(z+b),b+s*(x-a),y) for x,y,z in payload]
    hits={};samples=0
    for node in gl['nodes']:
        if not 'mesh' in node:continue
        assert not any(t in node for t in ['matrix','scale','rotation','translation'])
        name=node['name']
        for prim in gl['meshes'][node['mesh']]['primitives']:
            m=gl['materials'][prim['material']]['name']
            vk=prim['attributes']['POSITION']
            n=gl['accessors'][vk]
            p,q=n['min'],n['max']
            levels=floors
            if q[0]>=STAIR[0] and p[0]<=STAIR[1] and -p[2]>=START and -q[2]<=END:
                levels=floors+stairs
            levels=[t for t in levels if t[1]==S or p[1]<=t[0]<=q[1]]
            if not levels:continue
            V=places(name,stream(vk,True))
            for ia,ib,ic in stream(prim['indices'],False):
                a,b,c=V[ia],V[ib],V[ic]
                zmin=min(a[2],b[2],c[2]);zmax=max(a[2],b[2],c[2])
                for h,l,lo,hi in levels:
                    if l==S:
                        if max(a[1],b[1],c[1])<lo or min(a[1],b[1],c[1])>hi:continue
                        A,B,C=[(X,Y,Z-3.4*(Y-START)/(END-START)) for X,Y,Z in (a,b,c)]
                    else:
                        if not zmin<=h<zmax:continue
                        A,B,C=a,b,c
                    pts=[]
                    for p,q in ((A,B),(B,C),(C,A)):
                        if (p[2]<=h)==(q[2]<=h):continue
                        t=(h-p[2])/(q[2]-p[2])
                        pts.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
                    if len(pts)!=2:continue
                    x,y=pts[0];dx,dy=pts[1][0]-x,pts[1][1]-y
                    count=1+int(math.hypot(dx,dy)/.014)
                    for i in range(count+1):
                        u=x+dx*i/count;v=y+dy*i/count
                        if not lo<=v<=hi:continue
                        samples+=1
                        if not reachable(u,v,l):continue
                        key=(NAMES[l],name,m)
                        height=h+(3.4*(v-START)/(END-START) if l==S else 0)
                        if key not in hits:hits[key]=[u,u,v,v,height,height]
                        else:
                            t=hits[key]
                            t[:]=[min(t[0],u),max(t[1],u),min(t[2],v),max(t[3],v),min(t[4],height),max(t[5],height)]
    f.close()
    print('眼高三角切片采样 %d 次；与可达镜头中心相交 %d 组。'%(samples,len(hits)))
    for key,extent in sorted(hits.items()):
        print('  %s %s %s  X[%.4f,%.4f] Y[%.4f,%.4f] Z[%.3f,%.3f]'%(*key,*extent))

def main():
    global M,BOXES,INDEX
    print('录像厅 / 独立路径与模型复核，建模坐标 X Y Z，尺寸单位米。')
    for file in ('hall_data.json','upper.json','views.json','tour.json','models/hall.gltf','models/hall.bin'):
        print('  SHA256 前十六位',checksum(file),file)
    BOXES,INDEX=load_boxes()
    print('R=%.3f，网格 %.3f，首层 %d 个矩形及 4 扇全开门，二层 %d 个矩形。'%(R,DF,len(BOXES[F1])-4,len(BOXES[F2])))
    M=walkable_grid()
    views=viewpoints(read('views.json'))
    inspect_views(views)
    inspect_tour(read('tour.json'))
    if '--skip-mesh' not in sys.argv:inspect_mesh(views)
    print('限制：仅测静态全开门。四邻接或直线路径不能代替按键、门扇运动、视锥近裁剪、滑墙及连续帧实测。')
if __name__=='__main__':main()
