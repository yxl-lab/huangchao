"""Meter-scale indexed surface builder. Source Z-up, single conversion at export."""
from math import pi,cos,sin,sqrt,tau,atan2
from pathlib import Path
from array import array
import json, shutil, itertools, random
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'game'/'models'
M={}; groups={}; active='site'; blocks=[]
scales={'brick':(1.28,1.0),'brick2':(1.35,1.05),'concrete':(3,3),'floor':(3.8,3.8),'street':(4,4),'plaster':(1.8,1.8),'iron':(2,2),'wood':(1.3,1.3),'fabric':(.55,.55),'woodbark':(1,1.6),'ground':(4,4),'gravel':(2.8,2.8),'green':(2,2),'rust':(1.25,1.25),'lane':(4.8,4.8)}
def group(name):
 global active
 active=name
def block(x,y,w,d):
 blocks.append([round(t,4) for t in (x,y,w,d)])
def material(name,color='#ffffff',rough=.7,metal=0,tex=None,alpha=1.0):
 M[name]=(color,rough,metal,tex,alpha);return name
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def mul(a,s):return (a[0]*s,a[1]*s,a[2]*s)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):return mul(a,1/max(1e-14,sqrt(a[0]**2+a[1]**2+a[2]**2)))
def rotator(rot):
 if not rot:return lambda a:a
 if type(rot) in (list,tuple):
  (a,b,c)=rot;sa,sb,sc=map(sin,rot);ca,cb,cc=map(cos,rot)
  def f(p):
   x,y,z=p;y,z=y*ca-z*sa,y*sa+z*ca;x,z=x*cb+z*sb,-x*sb+z*cb
   return x*cc-y*sc,x*sc+y*cc,z
  return f
 c,s=cos(rot),sin(rot)
 return lambda p:(c*p[0]-s*p[1],s*p[0]+c*p[1],p[2])
class Surface:
 def __init__(self):self.v=array('f');self.i=array('I')
def face(v,mat,uv=None,smooth=False,normals=None):
 n=len(v)
 if n<3:return
 g=groups.setdefault(active,{})
 if mat not in g:g[mat]=Surface()
 s=g[mat];o=len(s.v)//8
 normal=unit(cross(sub(v[1],v[0]),sub(v[-1],v[0])))
 if not any(normal):normal=unit(cross(sub(v[1],v[0]),sub(v[2],v[0])))
 if uv is None:
  su,sv=scales.get(M.get(mat,(0,0,0,mat))[3],(1,1))
  i=max(range(3),key=lambda j:abs(normal[j]));a=1 if i==0 else 0;b=1 if i==2 else 2
  uv=[(p[a]/su,p[b]/sv) for p in v]
 for j,p in enumerate(v):
  x,y,z=p;nx,ny,nz=normals[j] if normals else normal;u,w=uv[j]
  s.v.extend((x,z,-y,nx,nz,-ny,u,1-w))
 for k in range(2,n):s.i.extend((o,o+k-1,o+k))
def box(center,size,mat,rot=0,bevel=0):
 a,b,h=[abs(k)*.5 for k in size]
 if min(a,b,h)<1e-7:return
 R=rotator(rot)
 if bevel<=0:
  V=[add(center,R((x,y,z))) for z in (-h,h) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
  for ids in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:face([V[i] for i in ids],mat)
  return
 dims=[a,b,h];bev=min(bevel,.85*min(dims))
 def corner(t,k):
  return add(center,R([t[i]*(dims[i]-(0 if i==k else bev)) for i in range(3)]))
 def patch(v,n):
  if sum(a*b for a,b in zip(cross(sub(v[1],v[0]),sub(v[2],v[0])),R(n)))<0:v.reverse()
  face(v,mat)
 for i in range(3):
  j,k=(i+1)%3,(i+2)%3
  for sign in (-1,1):
   t=[0]*3;t[i]=sign;n=t.copy();v=[]
   for t[j],t[k] in [(-1,-1),(1,-1),(1,1),(-1,1)]:v.append(corner(t,i))
   patch(v,n)
   for t[j] in (-1,1):
    t[k]=0;n=t.copy();v=[]
    for t[k],axis in [(-1,i),(-1,j),(1,j),(1,i)]:v.append(corner(t,axis))
    patch(v,n)
 for t in itertools.product((-1,1),repeat=3):patch([corner(t,i) for i in range(3)],t)
def rod(a,b,r,mat,n=10,r2=None):
 if r2 is None:r2=r
 z=unit(sub(b,a))
 if not any(z):return
 x=unit(cross((0,0,1) if abs(z[2])<.92 else (0,1,0),z));y=cross(z,x)
 N=[add(mul(x,cos(i*tau/n)),mul(y,sin(i*tau/n))) for i in range(n)]
 A=[add(a,mul(d,r)) for d in N];B=[add(b,mul(d,max(r2,.00001))) for d in N]
 face(A[::-1],mat);face(B,mat)
 for j in range(n):
  i=j-1;face([A[i],A[j],B[j],B[i]],mat,normals=[N[i],N[j],N[j],N[i]])
def ball(center,size,mat,n=12,rings=6,rot=0):
 R=rotator(rot);prev=None
 for l in range(rings+1):
  a=pi*(l/rings-.5);V=[];N=[]
  for i in range(n):
   q=(cos(a)*cos(tau*i/n),cos(a)*sin(tau*i/n),sin(a))
   V.append(add(center,R([t*s for t,s in zip(q,size)])))
   N.append(unit(R([t/max(.000001,s) for t,s in zip(q,size)])))
  if prev:
   P,L=prev
   for j in range(n):
    i=j-1
    if l==1:face([P[i],V[j],V[i]],mat,normals=[L[i],N[j],N[i]])
    elif l==rings:face([P[i],P[j],V[i]],mat,normals=[L[i],L[j],N[i]])
    else:face([P[i],P[j],V[j],V[i]],mat,normals=[L[i],L[j],N[j],N[i]])
  prev=V,N
def linear(c):
 return [(int(c.lstrip('#')[i:i+2],16)/255)**2.2 for i in (0,2,4)]
def export(name='town'):
 import numpy as np
 gl={'asset':{'version':'2.0','generator':'Hualin workshop'},'scene':0,'scenes':[{'nodes':[]}],**{k:[] for k in ['nodes','meshes','bufferViews','accessors','materials','images','textures']}}
 def put(k,obj):
  a=gl[k];a.append(obj);return len(a)-1
 textures={};mats={}
 def tex(f):
  if f not in textures:
   if f.endswith('.png'):shutil.copyfile(ROOT/'assets'/'signs'/f,OUT/f)
   assert (OUT/f).exists(),f
   textures[f]=put('textures',{'source':put('images',{'uri':f})})
  return {'index':textures[f]}
 def mid(m):
  if m in mats:return mats[m]
  if m.startswith('#') and m not in M:material(m,m)
  if m in scales and m not in M:material(m,tex=m)
  col,rough,metal,t,alpha=M[m]
  pbr={'baseColorFactor':linear(col)+[alpha],'roughnessFactor':rough,'metallicFactor':metal}
  item={'name':m.replace('#','c_'),'pbrMetallicRoughness':pbr,'doubleSided':True}
  if t in scales:
   pbr['baseColorTexture']=tex(t+'.jpg')
   item['normalTexture']={**tex(t+'_n.jpg'),'scale':.72}
   pbr['metallicRoughnessTexture']=tex(t+'_r.jpg')
  elif t:
   pbr['baseColorTexture']=tex(t)
   if t.startswith('flora_'):item.update(alphaMode='MASK',alphaCutoff=.42)
  if alpha<1:item.update(alphaMode='BLEND')
  mats[m]=put('materials',item);return mats[m]
 def view(a,stride=None):
  d={'buffer':0,'byteOffset':binary.tell(),'byteLength':len(a)*4}
  if stride:d['byteStride']=stride
  a.tofile(binary);return put('bufferViews',d)
 def acc(v,c,t,off,**extra):
  return put('accessors',dict(bufferView=v,componentType=5125 if t=='SCALAR' else 5126,count=c,type=t,byteOffset=off,**extra))
 with open(OUT/(name+'.bin'),'wb') as binary:
  triangles=0
  for key,G in groups.items():
   prim=[]
   for m,s in G.items():
    v=view(s.v,32);c=len(s.v)//8
    xyz=np.frombuffer(s.v,dtype='f').reshape((-1,8))[:,:3]
    pos=acc(v,c,'VEC3',0,min=xyz.min(0).tolist(),max=xyz.max(0).tolist())
    attr=dict(POSITION=pos,NORMAL=acc(v,c,'VEC3',12),TEXCOORD_0=acc(v,c,'VEC2',24))
    prim.append(dict(material=mid(m),attributes=attr,indices=acc(view(s.i),len(s.i),'SCALAR',0)))
    triangles+=len(s.i)//3
   if prim:
    gl['scenes'][0]['nodes'].append(put('nodes',dict(name=key,mesh=put('meshes',dict(name=key,primitives=prim)))))
  gl['buffers']=[dict(uri=name+'.bin',byteLength=binary.tell())]
  print(name,len(groups),'objects',triangles,'triangles',binary.tell()/1e6,'MB',len(mats),'materials')
 (OUT/(name+'.gltf')).write_text(json.dumps(gl,separators=(',',':')))
 (ROOT/'game'/(name+'_data.json')).write_text(json.dumps(blocks))
