"""Static floor occlusion from craft groups for the two video-hall storeys.
Call build(craft.groups) after assembling geometry. No scene export is needed.
RGB contains a raw scalar multiplier. In Godot sample WITHOUT source_color,
at uv=(world.x/8.,1.+world.z/depth), clamp at edges, use only on floors.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,maximum_filter,uniform_filter
from PIL import Image,ImageDraw

OUTPUT=Path(__file__).resolve().parents[1]/'assets'/'signs'
PLANES=(('groundshade',0.,14.5,1856),('uppershade',3.4,7.65,980))
WIDTH=1024
PAD=52
IGNORE={'floormain','floorup','ground','street','asphalt','floor','floorboard','ceiling'}
# The base of the walls is a distinct lowertrim mesh, retained only at its own level.
def projected(groupdict,floor,depth):
    """Yield triangles near this floor in map coordinates, with relative height."""
    for name,group in groupdict.items():
        if name.lower().startswith(('door','foundation')):continue
        for key,s in group.items():
            if key.lower() in IGNORE:continue
            v=np.frombuffer(s.v,dtype=np.float32).reshape(-1,8)[:,:3]
            if not len(v) or v[:,1].min()>floor+1.06 or v[:,1].max()<floor-.012:continue
            indices=np.frombuffer(s.i,dtype=np.uint32).reshape(-1,3)
            for start in range(0,len(indices),8192):
                # glTF interleaving: x, z(height), -y. Keep +y pointing towards the top.
                tri=v[indices[start:start+8192]]
                tri[:,:,1]-=floor
                lo=tri.min(axis=1); hi=tri.max(axis=1)
                good=(lo[:,1]>=-.055)&(lo[:,1]<=1.06)&(hi[:,1]>=-.012)
                good&=(hi[:,1]-lo[:,1]<1.75)  # cross-storey vertical faces
                good&=(hi[:,0]>=-.36)&(lo[:,0]<=8.36)&(hi[:,2]>=-depth-.36)&(lo[:,2]<=.36)
                # Protect against unnamed slabs and flat decoration on the floor.
                good&=((hi[:,0]-lo[:,0])*(hi[:,2]-lo[:,2])<6.25)
                good&=~((hi[:,1]<.004)&(lo[:,1]>-.005)&
                        ((hi[:,0]-lo[:,0])*(hi[:,2]-lo[:,2])>2.4))
                if good.any():yield tri[good]

def trim_top(points,h):
    # Clip sloped chair legs at the slice instead of darkening their whole footprint.
    out=[];a=points[-1]
    for b in points:
        if (a[1]<=h)!=(b[1]<=h):
            t=(h-a[1])/(b[1]-a[1])
            out.append((a[0]+(b[0]-a[0])*t,h,a[2]+(b[2]-a[2])*t))
        if b[1]<=h:out.append(b)
        a=b
    return out

def stamp(dst,tri,h,depth,rows):
    points=tri if max(tri[0][1],tri[1][1],tri[2][1])<=h else trim_top(tri,h)
    if not points:return
    xy=[(int(p[0]*128+PAD),int((p[2]+depth)*(rows/depth)+PAD)) for p in points]
    if len(xy)<3:dst.point(xy,fill=255)
    else:dst.polygon(xy,fill=255)

def soft(field,k):
    # Three box passes approximate a Gaussian with bounded cost.
    cur=np.asarray(field,dtype=np.float32)/255.
    for _ in range(3):cur=uniform_filter(cur,k,mode='nearest')
    return cur

def bake(groupdict,floor,depth,height):
    size=(WIDTH+2*PAD,height+2*PAD)
    bands=[Image.new('L',size) for _ in range(3)]
    painters=[ImageDraw.Draw(mask) for mask in bands]
    for tris in projected(groupdict,floor,depth):
        # Orthographic unions from the sole, knee and seat/table-top heights.
        z=tris[:,:,1].min(axis=1)
        for limit,painter in zip((.068,.345,1.06),painters):
            for tri in tris[z<=limit].tolist():
                stamp(painter,tri,limit,depth,height)
    sole=maximum_filter(np.asarray(bands[0]),size=3)
    density=gaussian_filter(sole.astype(np.float32)/255.,sigma=1.35)*72.
    density+=soft(sole,11)*23.
    density+=soft(bands[1],17)*15.
    # Diffuse footprint with a small shift towards the back of the room.
    high=soft(bands[2],35)
    density+=high*26.+np.roll(high,(-8,3),axis=(0,1))*31.
    # Soft shoulder avoids flat black patches under dense furniture and cabinets.
    excess=np.maximum(density-78.,0.)
    density=np.minimum(78.,density)+37.*(1.-np.exp(-excess/36.))
    gray=np.rint(255.-density[PAD:PAD+height,PAD:PAD+WIDTH]).astype('uint8')
    return Image.fromarray(gray).convert('RGB')

def build(groupdict):
    OUTPUT.mkdir(parents=True,exist_ok=True)
    for name,z,depth,height in PLANES:
        image=bake(groupdict,z,depth,height)
        image.save(OUTPUT/(name+'.png'),compress_level=3)
        print(name,image.size,'range',image.getextrema()[0])
