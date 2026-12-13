"""皇朝录像厅后墙。局部坐标从搁板左端向 +X 排列，标签面朝 +Y。
复用售票台的原创套封和房间报纸。只把网格加到调用时的组里。
"""
from math import cos, sin, pi, tau
from random import Random
from craft import add, box, face, material, rod, rotator, unit
from vshop import printface


def _local(origin, rotation):
    transform = rotator(rotation)
    return lambda a, b, c: add(origin, transform((a, b, c)))


def _cassette(x, y, bottom, q, depth, h, tilt, yaw, title, rng):
    """盒底最低一角接触搁板。标签贴合盒体，卷起处单独分段。"""
    base = (x, y, bottom + (h*abs(cos(tilt))+q*abs(sin(tilt)))/2)
    rot = (0, tilt, yaw)
    p = _local(base, rot)
    shell = rng.choice(('tape', 'tape', 'tape', 'plastic', 'slot', 'vshop_cream'))
    box(base, (q, depth, h), shell, rot, .0018)
    d, t, a = depth/2, h/2-.003, q/2-.0018
    if title < 8:
        # The broad illustrated face becomes the top on horizontal piles.
        printface([p(-q/2-.0003, u*(d-.002), v*t)
                   for u,v in ((1,-1),(-1,-1),(-1,1),(1,1))], 'cover', title)
    else:
        # Moulded lip along the long closing edge.
        face([p(-q/2-.0003, -d+b, c*t)
              for b,c in ((.008,-1),(.006,-1),(.006,1),(.008,1))], 'slot')
    peel = rng.random() < .18
    bands = ((0,0),(.873,0),(.941,.0011),(.98,.0036),(1,.009)) if peel else ((0,0),(1,0))
    for (v0,b0),(v1,b1) in zip(bands,bands[1:]):
        uv = [(0,v0),(1,v0),(1,v1),(0,v1)]
        printface([p(a*(1-2*u),d+.00045+b*(.56+.44*u),t*(2*v-1)-.28*b)
                   for (u,v),b in zip(uv,(b0,b0,b1,b1))], 'spine', title, uv)
    if rng.random() < .26:
        # Applied dots and a short worn strip of paper tape for the rental shelf.
        v = rng.uniform(-.079,-.066)
        m = rng.choice(('vshop_cream','vshop_edge','ivory'))
        face([p(a*u, d+.0009, v+s*.006+.0017*u)
              for u,s in ((1,-1),(-1,-1),(-1,1),(1,1))], m)
        rod(p(a*.46,d+.00095,v+.0007),p(a*.46,d+.0013,v+.0007),
            .0034, rng.choice(('vshop_maroon','bluering','vshop_green')), n=8)


def _sleeves(x, y, z, count, rng):
    """绑带纸盒，盒盖与底壳单独分色，正面的旧站来信标签沿用售票台编号。"""
    for j in range(count):
        a = rng.uniform(-.069,.089)
        p = _local((x+rng.uniform(-.006,.006),y+rng.uniform(-.013,.01),z+j*.052),a)
        box(p(0,0,.025), (.222,.148,.05), 'vshop_edge',a,.001)
        box(p(0,0,.0448), (.224,.149,.0136), 'vshop_cream',a,.001)
        for side in (-1,1):
            box(p(.084*side,0,.026),(.011,.15,.052),'vshop_maroon' if j==0 else 'vshop_blue',a)
        if j==0:
            printface([p(u*.038,.0756,.023+s*.017)
                       for u,s in ((1,-1),(-1,-1),(-1,1),(1,1))], 'marks',11)
        else:
            printface([p(u*.067,.0756,.025+s*.015)
                       for u,s in ((1,-1),(-1,-1),(-1,1),(1,1))], 'spine', 6+j,
                      [(0,1),(0,0),(1,0),(1,1)])


def _papers(x,y,z,count,rng):
    """散放期刊和折报。角度、纸厚、褪色程度及封边颜色逐本变化。"""
    for j in range(count):
        a = rng.uniform(-.081,.105)
        w = rng.uniform(.198,.215)
        d = rng.uniform(.242,.263)
        h = rng.uniform(.004,.012)
        p = _local((x+rng.uniform(-.011,.012),y+rng.uniform(-.012,.013),z),a)
        edge = rng.choice(('vshop_blue','vshop_maroon','vshop_edge','vshop_green','vshop_cream'))
        box(p(0,0,h*.5),(w,d,h),rng.choice(('vshop_cream','ivory','vshop_edge')),a)
        box(p(0,0,h),(w+.002,d+.001,.0009),edge,a)
        box(p(w/2,0,h/2),(.002,d,h),edge,a)
        pts=[p(u*(w/2-.001),v*(d/2-.001),h+.0007) for u,v in ((1,1),(-1,1),(-1,-1),(1,-1))]
        face(pts,'paper',[(0,0),(1,0),(1,1),(0,1)])
        z += h+.00095
    # A discarded torn admission ticket.
    printface([p(.043+u*.052-v*.006,.071+v*.025+u*.012,h+.0013)
               for u,v in ((1,1),(-1,1),(-1,-1),(1,-1))], 'marks',6)


def _cup(x,y,z,angle,rim):
    """空搪瓷杯。杯胎、内壁和卷边共用一个连续旋转剖面。"""
    profile=[(.039,0),(.04,.004),(.044,.082),(.045,.084),(.045,.087),
             (.042,.088),(.040,.086),(.037,.009)]
    rings=[[(x+r*cos(tau*i/18),y+r*sin(tau*i/18),z+h) for i in range(18)] for r,h in profile]
    face(rings[0][::-1],'bluecup')
    face(rings[-1],'bluecup')
    for j,(start,end) in enumerate(zip(rings,rings[1:])):
        dz = profile[j+1][1]-profile[j][1]
        dr = profile[j+1][0]-profile[j][0]
        normals = [unit((dz*cos(tau*i/18),dz*sin(tau*i/18),-dr)) for i in range(18)]
        for i in range(18):
            face([start[i-1],start[i],end[i],end[i-1]],rim if j in (2,3,4,5) else 'bluecup',
                 normals=[normals[i-1],normals[i],normals[i],normals[i-1]])
    p=_local((x,y,z),angle)
    handle=[p(.04+.029*sin(i*pi/8),0,.045+.028*cos(i*pi/8)) for i in range(9)]
    for a,b in zip(handle,handle[1:]):
        rod(a,b,.004,'bluecup',n=6)


def cases(x,y,z,w,n=24):
    if w < .031 or n <= 0:
        return
    for name in ('spine','cover','marks'):
        material('vshop_'+name,rough=.49,tex='vshop_'+name+'.png')
    for name,c,r in [('edge','#ccb388',.84),('cream','#e9d7ae',.53),('maroon','#892a20',.38),
                     ('blue','#264760',.36),('green','#617343',.52)]:
        material('vshop_'+name,c,rough=r,metal=.07 if name=='maroon' else .04 if name in ('green','blue') else 0)
    rng = Random(971018+round(x*1000)*100003+round(z*1000)*7+round(w*1000))
    cabinet = 0 if x<4 else 1 if x<6.4 else 2
    level = round((z-.869)/(.2745,.31,.258)[cabinet])
    titles = list(range(24))
    rng.shuffle(titles)
    left = x-w/2
    floor = z-.0019
    pitch = max(.034,min(.042,w/n))

    def depth_at(cx):
        # Existing loose tapes on first shelf sit forward at x+0.301, y+0.149.
        return y-.085 if level==0 and x+.04<cx<x+.55 else y

    def row(lo,hi,tilt=0):
        # Leaning cassette spines are parallel. Reserve their full envelope.
        length = (hi-lo)*w
        span = .208*abs(sin(tilt))
        count = max(1,round((length-span)*cos(tilt)/pitch))
        step = (length-span)/count
        if step<.027:
            return
        offset = rng.uniform(-.038,.012)
        for i in range(count):
            cx = left+lo*w+span*.5+(i+.5)*step
            q = min(.040,step*cos(tilt)-rng.uniform(.0018,.0039))
            h = rng.uniform(.199,.208) if tilt else rng.uniform(.188,.215)
            yaw = 0 if tilt else rng.uniform(-.012,.012)
            cy = depth_at(cx)+offset+rng.uniform(-.013,.016)
            if level>0 and rng.random()<.11:
                cy += .037
            if not titles:
                titles.extend(range(24))
                rng.shuffle(titles)
            _cassette(cx,cy,floor,q,rng.uniform(.118,.136),h,tilt,yaw,titles.pop(),rng)

    def pile(at,count):
        cx = left+w*at
        cy = depth_at(cx)+rng.uniform(-.018,.012)
        b = floor
        for j in range(count):
            q = rng.uniform(.032,.035)
            _cassette(cx+rng.uniform(-.006,.006),cy+rng.uniform(-.017,.016),b,q,.132,
                       rng.uniform(.201,.21),pi/2,rng.uniform(-.12,.12),rng.randrange(8),rng)
            b += q+.00035

    def show(at,k,turn):
        cx = left+w*at
        _cassette(cx,depth_at(cx)+.012,floor,.036,.137,.211,0,-pi/2+turn,k,rng)

    # Each plan is in fractions of interior shelf width. A few bays have
    # breathing room where returned tapes have yet to be put away.
    if w<.94:
        row(0,1)
    elif cabinet==0:
        if level==0:
            _sleeves(left+.13,y-.018,floor,3,rng)
            row(.224,.545)
            pile(.651,4)
            row(.77,1)
        elif level==1:
            row(0,.235)
            row(.235,.409,-.34)
            show(.534,5,.13)
            row(.621,.844,.26)
            row(.844,1)
        elif level==2:
            pile(.096,3)
            pile(.294,5)
            row(.406,.708)
            row(.745,.884,.22)
            row(.884,1)
        else:
            row(0,.345)
            row(.345,.523,-.419)
            pile(.72,2)
            row(.832,1)
    elif cabinet==1:
        if level==0:
            row(0,.258)
            pile(.391,5)
            _sleeves(left+w*.648,y-.102,floor,2,rng)
            row(.799,1)
        elif level==1:
            pile(.128,2)
            row(.272,.45,.34)
            row(.45,.694)
            show(.784,4,-.23)
            row(.875,1)
        elif level==2:
            row(0,.172)
            row(.172,.413,-.4)
            pile(.565,4)
            row(.696,1)
        else:
            show(.086,0,.12)
            row(.171,.392)
            row(.392,.545,-.223)
            row(.601,.793,.358)
            row(.793,1)
    elif level==0:
        _papers(left+.149,y-.027,floor,14,rng)
        pile(.467,3)
        row(.839,1)
    else:
        _cup(left+.085,y-.044,floor,2.21,'bluering')
        _cup(left+.195,y+.049,floor,.24,'thermos')
        _cup(left+.198,y-.085,floor,-.5,'bluering')
        _papers(left+.677,y-.017,floor,7,rng)
        row(.873,1)
