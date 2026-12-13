"""Build the packaged, editable Blender look-development scene for 皇朝录像厅.
Blender -b -t 4 --python-exit-code 1 -P src/scene.py -- [view name ...]
No view names = save the .blend only. Name order comes from game/views.json.
"""
from pathlib import Path
import math
import sys
import json
import struct
import zlib
import tempfile
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'game/models/hall.gltf'
DEST=ROOT/'blender/皇朝录像厅.blend'
VIEWS=ROOT/'game/views.json'
QA=ROOT/'qa'
requested=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
views=json.loads(VIEWS.read_text(encoding='utf-8'))
if not views:
    raise ValueError('game/views.json 尚无机位')
unknown=[key for key in requested if key not in views]
if unknown:
    raise ValueError('未知机位 '+', '.join(unknown)+'。可选机位 '+', '.join(views))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='皇朝录像厅 · 一九九七年秋'
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.cycles.max_bounces=6
scene.cycles.diffuse_bounces=4
scene.cycles.glossy_bounces=3
scene.cycles.transparent_max_bounces=16
scene.cycles.transmission_bounces=4
scene.cycles.sample_clamp_indirect=6.
scene.cycles.seed=1997
scene.render.resolution_x=960
scene.render.resolution_y=540
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.42
scene.render.use_file_extension=True

# Original vertices and split normals stay intact. No joined monolith or baked frames.
bpy.ops.import_scene.gltf(filepath=str(MODEL),merge_vertices=False)
bpy.context.view_layer.update()
meshes=[o for o in scene.objects if o.type=='MESH']
if not meshes:
    raise RuntimeError('没有读到录像厅网格')
def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent if parent is not None else scene.collection).children.link(c)
    return c
architecture=collection('01　建筑与楼梯')
street=collection('02　门廊与对街')
front=collection('03　门厅与售票')
auditorium=collection('04　放映厅')
loft=collection('05　楼上住所')
rig=collection('06　摄影照明')
cameras=collection('07　参考机位')
zones={
 'frame':collection('壳体 · 楼板 · 墙裙',architecture),
 'stairs':collection('楼梯 · 栏杆 · 吊灯',architecture),
 'outside':collection('檐下 · 对街 · 自行车',street),
 'entry':collection('入口 · 玻璃门 · 茶水',front),
 'sale':collection('售票柜 · 租带架',front),
 'seats':collection('长椅 · 折椅 · 地面杂物',auditorium),
 'cloth':collection('幕帘 · 侧帘 · 吊扇',auditorium),
 'tv':collection('播放架 · 显像管 · 声箱',auditorium),
 'library':collection('后墙 · 片库 · 收录机',auditorium),
 'doors':collection('放映厅双扇门',auditorium),
 'bed':collection('床铺 · 窗帘 · 暖气',loft),
 'room':collection('起居 · 收纳 · 书桌',loft),
 'sun':collection('室外天光与门窗',rig),
 'hall':collection('放映厅灯管与幕缝',rig),
 'house':collection('门厅与楼上灯具',rig),
 'crt':collection('显像管返光',rig)
}
def zone(n):
    if n.startswith('vshop_'):return 'sale'
    if n.startswith(('DoorFront','Front_Entrance','Tea')):return 'entry'
    if n.startswith('Door'):return 'doors'
    if n.startswith(('Porch','Roadster','Distant_')):return 'outside'
    if n.startswith(('Slatted_','Bench_','Concessions_')):return 'seats'
    if n.startswith(('Fan','Blades','Fluted_','Curtain_')):return 'cloth'
    if n.startswith(('Falls_','Playback_','Phosphor','Power_')):return 'tv'
    if n.startswith('Tape_'):return 'library'
    if n.startswith('Balustrade'):return 'stairs'
    if n.startswith('Loft_') and n!='Loft_shell':
        k=n.split('_')[1]
        return 'bed' if k.isdigit() and int(k)<=6 else 'room'
    return 'frame'
for ob in meshes:
    target=zones[zone(ob.name)]
    original=list(ob.users_collection)
    target.objects.link(ob)
    for c in original:c.objects.unlink(ob)
    ob['生成组名']=ob.name
    ob['来源']='game/models/hall.gltf'
bpy.ops.object.select_all(action='DESELECT')

def seaside_frame():
    """Original 4:3 lighthouse study made from geometry and waves in linear light.
    Build a PNG in a disposable folder, then pack the image before the folder closes.
    """
    w,h=720,540
    y,x=np.mgrid[0:h,0:w].astype('float32')
    y=1.-y/(h-1);x/=w-1
    def C(rgb):return np.asarray(rgb,dtype=np.float32)
    def ramp(v):return np.clip(v,0,1)[...,None]
    def mix(a,b,t):return a+(b-a)*ramp(t)
    def gauss(x0,y0,rx,ry):
        return np.exp(-((x-x0)/rx)**2-((y-y0)/ry)**2)
    sky=mix(C([.42,.60,.66]),C([.026,.091,.19]),(y-.449)*1.81)
    sky+=gauss(.69,.50,.43,.144)[...,None]*C([.24,.084,.026])
    sky+=gauss(.215,.699,.042,.055)[...,None]*C([.96,.83,.57])
    for k in range(4):
        m=.618+.074*k+.009*np.sin(x*18+k*5)+.008*np.cos(x*27-k*2)
        sky*=1.-.135*gauss(.31+k*.131,m,.44,.019)[...,None]
    # A low distant ridge and a much closer rocky headland.
    ridge=.462+.023*np.sin(x*11+2)+.018*np.cos(21*x)+.007*np.sin(x*97)
    sky=mix(sky,C([.105,.206,.266]),(ridge-y)*400)
    q=np.clip((.452-y)/.452,0,1)
    sea=mix(C([.078,.211,.249]),C([.009,.033,.062]),q**.56)
    wind=x*28+q*19
    swell=q*78+np.cos(wind)*1.23+1.45*np.sin(x*13+3*q)+.48*np.sin(86*x-13*q)
    ripples=np.sin(swell*2.23)+.41*np.sin(13*swell+np.cos(x*139))+np.cos(swell*.89+x*21)
    sea+=np.maximum(0,ripples-1.18)[...,None]*C([.087,.187,.208])
    sparkle=gauss(.22,.30,.067,.25)*np.maximum(0.,ripples+.02)
    sea+=sparkle[...,None]*C([.34,.28,.18])
    frame=mix(sky,sea,(.45-y)*680)
    rocks=.285+.206*np.exp(-((x-.77)/.192)**2)+.017*np.sin(48*x)+.007*np.sin(201*x)
    land=(x>.52)&(y<rocks)&(y>.256-.18*(x-.52)+.018*np.sin(28*x))
    frame[land]=C([.018,.037,.055])
    # Painted masonry, shadow side, lantern house, handrail and light.
    a=x-.732
    r=.031-(y-.43)*.04
    tower=(np.abs(a)<r)&(y>.437)&(y<.719)
    frame[tower]=C([.62,.63,.53])
    frame[tower&(a>.001)]=C([.21,.281,.292])
    frame[tower&(y>.604)&(y<.653)]=C([.43,.096,.047])
    frame[(abs(a)<.034)&(y>.705)&(y<.718)]=C([.019,.036,.045])
    frame[(abs(a)<.022)&(y>.718)&(y<.765)]=C([.021,.044,.054])
    frame[(abs(a)<.016)&(y>.726)&(y<.755)]=C([1.,.81,.30])
    frame[(y>.762)&(y<.803-abs(a)*1.33)]=C([.13,.039,.03])
    frame[(abs(a)<.0016)&(y>.798)&(y<.834)]=C([.04,.044,.05])
    for h0 in [.509,.58,.68]:
        frame[(abs(a+.006)<.0036)&(abs(y-h0)<.009)]=C([.018,.029,.032])
    frame+=gauss(.732,.743,.041,.034)[...,None]*C([.81,.379,.093])
    beam=np.clip(1.-abs(y-.742+.115*a)/(.006+np.abs(a)*.118),0,1)
    frame+=(beam*(a<0)*np.exp(4.97*a))[...,None]*C([.34,.22,.079])
    frame*=1.-.28*((x-.5)**2+(y-.5)**2)[...,None]
    frame*=.93+.07*np.cos(y*2*np.pi*218)[...,None]
    # Encode from scene linear to the standard sRGB transfer curve.
    linear=np.clip(frame,0,1)
    srgb=np.where(linear<.0031308,linear*12.92,1.055*linear**(1/2.4)-.055)
    px=np.asarray(srgb*255+.5,dtype='uint8')
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    stream=b''.join(bytes([0])+row.tobytes() for row in px)
    header=bytes([137,80,78,71,13,10,26,10])
    payload=header+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(stream,5))+chunk(b'IEND',b'')
    with tempfile.TemporaryDirectory(prefix='hc_frame_') as temp:
        path=Path(temp)/'HC_seaside_4x3.png'
        path.write_bytes(payload)
        image=bpy.data.images.load(str(path),check_existing=False)
        image.name='潮声 · 灯塔与浪花 · 离线画面'
        image.pack()
        image.filepath_raw='//HC_seaside_4x3.png'
    return image

def shader(mat):
    mat.use_nodes=True
    return next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def socket(n,key,value):
    if key in n.inputs:n.inputs[key].default_value=value
def glow(name,rgb,power,rough):
    m=bpy.data.materials.get(name)
    if m is None:return
    p=shader(m)
    socket(p,'Emission Color',(*rgb,1))
    socket(p,'Emission Strength',power)
    socket(p,'Roughness',rough)
    # Analytic lights below sample the fixtures. Keep high-energy tiny bulbs
    # out of direct mesh-light sampling to stabilise eight-sample references.
    if hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):
        m.cycles.emission_sampling='NONE'
def display(mat,image,level,uv=''):
    p=shader(mat);nt=mat.node_tree
    n=nt.nodes.new('ShaderNodeTexImage')
    n.image=image;n.label='原创离线静帧 · 潮声';n.extension='EXTEND'
    n.location=(p.location.x-435,p.location.y-160)
    if uv:
        coord=nt.nodes.new('ShaderNodeUVMap');coord.uv_map=uv
        coord.location=(n.location.x-230,n.location.y)
        nt.links.new(coord.outputs[0],n.inputs['Vector'])
    nt.links.new(n.outputs['Color'],p.inputs['Emission Color'])
    socket(p,'Emission Strength',level)
    socket(p,'Base Color',(.008,.013,.015,1))
    socket(p,'Metallic',.03);socket(p,'Roughness',.214)
    socket(p,'Coat Weight',.21);socket(p,'Coat Roughness',.142)

frame=seaside_frame()
display(bpy.data.materials['CRTimage'],frame,2.82)
# The same CRTsmall material also occurs on distant windows. Only give the
# back-of-house monitor its own projected UV and copy of the emissive shader.
for ob in meshes:
    if not ob.name.startswith('Tape_libraries'):continue
    me=ob.data
    for slot in list(ob.material_slots):
        if slot.material is None or slot.material.name!='CRTsmall':continue
        monitor=slot.material.copy();monitor.name='CRTsmall · 片库监视器'
        idx=slot.slot_index if hasattr(slot,'slot_index') else next(i for i,m in enumerate(me.materials) if m==slot.material)
        me.materials[idx]=monitor
        uv=me.uv_layers.new(name='MonitorUV')
        for poly in me.polygons:
            if poly.material_index!=idx:continue
            for j in poly.loop_indices:
                wpos=ob.matrix_world@me.vertices[me.loops[j].vertex_index].co
                uv.data[j].uv=(.5-(wpos.x-5.911)/.349,.5+(wpos.z-2.283)/.267)
        me.uv_layers.active_index=0
        me.uv_layers[0].active_render=True
        display(monitor,frame,1.29,uv.name)
glow('orangebulb',(1.,.543,.197),5.9,.54)
glow('lampTube',(.748,.89,1.),3.64,.48)
glow('LED',(1.,.087,.015),2.77,.32)
glow('amber',(1.,.462,.104),.39,.64)
if 'sign5' in bpy.data.materials:
    sign=shader(bpy.data.materials['sign5'])
    # Backlit print keeps the lettering and red background legible.
    base=sign.inputs['Base Color']
    if base.is_linked:
        sign.id_data.links.new(base.links[0].from_socket,sign.inputs['Emission Color'])
        socket(sign,'Emission Strength',.86)


# Permit light through thin sheet glazing with a restrained reflection.
for name,opacity in [('smokeglass',.084),('vshop_glass',.092),('vshop_thick',.155)]:
    m=bpy.data.materials.get(name)
    if not m:continue
    p=shader(m)
    socket(p,'Alpha',opacity)
    socket(p,'Roughness',.148)
    socket(p,'Specular IOR Level',.33)
for name,factor in [('drape',.19),('loft_window',.22)]:
    m=bpy.data.materials.get(name)
    if not m:continue
    p=shader(m);nt=m.node_tree
    output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    trans=nt.nodes.new('ShaderNodeBsdfTranslucent')
    trans.location=(p.location.x+32,p.location.y-590)
    color=p.inputs['Base Color']
    if color.is_linked:nt.links.new(color.links[0].from_socket,trans.inputs['Color'])
    else:trans.inputs['Color'].default_value=color.default_value
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.location=(p.location.x+340,p.location.y-210)
    mix.inputs[0].default_value=factor
    nt.links.new(p.outputs['BSDF'],mix.inputs[1])
    nt.links.new(trans.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],output.inputs['Surface'])
    output.location=(mix.location.x+260,mix.location.y)

world=scene.world=bpy.data.worlds.new('秋日下午 · 漫射天光')
world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(.41,.614,.87,1)
bg.inputs['Strength'].default_value=.56

def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(cat,name,pos,kind,energy,rgb):
    data=bpy.data.lights.new(name,kind)
    ob=bpy.data.objects.new(name,data)
    zones[cat].objects.link(ob);ob.location=pos
    data.energy=energy;data.color=rgb
    return ob
def area(cat,name,pos,target,width,height,energy,rgb):
    ob=light(cat,name,pos,'AREA',energy,rgb)
    ob.data.shape='RECTANGLE';ob.data.size=width;ob.data.size_y=height
    aim(ob,target)
    return ob
def bulb(cat,name,pos,power,tint,radius):
    ob=light(cat,name,pos,'POINT',power,tint)
    ob.data.shadow_soft_size=radius
    return ob

sun=light('sun','斜阳 · 南窗',(-5,-12,16),'SUN',3.62,(1.,.726,.432))
sun.rotation_euler=Vector((.39,1.,-.529)).to_track_quat('-Z','Y').to_euler()
sun.data.angle=.026
area('sun','门外 · 午后天光',(4.07,-.37,1.43),(3.27,2.36,1.02),1.17,1.56,94,(1.,.725,.417))
area('sun','楼上 · 南窗天光',(2.915,-.268,5.1),(2.76,2.9,4.45),3.49,1.46,101,(.76,.848,1.))
# These soft sources fit between each solid side wall and the actual cloth.
# Their longitudinal centres align with the two breaks in the curtain meshes.
for label,x,sign in [('西',.159,1),('东',7.841,-1)]:
    for i,(y,power) in enumerate([(10.022,42.),(11.877,36.)]):
        area('hall',label+'侧 · 帘缝 '+str(i+1),(x,y,2.13),(x+sign*2.8,y+.039,.79),
             .089,2.31,power*(1. if sign==1 else .77),(1.,.548,.175))
    for i,y in enumerate([8.88,11.018,12.983]):
        area('hall',label+'侧 · 布面透光 '+str(i+1),(x,y,1.964),(x+sign*1.4,y,1.763),
             1.35,2.44,17.4,(1.,.625,.257))
# Place the analytic tube lights just below the real fittings.
for i,y in enumerate([7.02,10.34,13.26]):
    h=2.79 if y<7.6 else 3.27
    for j,x in enumerate([2.02,5.69]):
        area('hall','冷白管 %d · %d'%(i+1,j+1),(x,y,h-.108),(x,y,.35),1.14,.064,
             [23.8,16.7,11.6][i],[ (.716,.888,1.),(.81,.959,.975) ][j])
area('hall','放映厅 · 门楣余光',(3.77,5.522,2.46),(3.73,7.75,1.29),1.34,.31,19.3,(1.,.614,.284))
area('hall','放映厅 · 顶面漫反射',(3.97,10.41,4.366),(4.,10.78,.55),4.36,4.12,18.,(.871,.803,.687))
area('crt','主屏 · 青蓝返光',(3.83,13.56,1.206),(3.83,11.4,1.051),.765,.516,5.52,(.274,.612,1.))
area('crt','片库 · 监视器返光',(5.91,6.02,2.282),(5.87,7.71,1.476),.291,.225,1.72,(.378,.641,1.))
for name,x,y,h,power in [('门厅',3.72,2.64,2.737,48.),('楼上过道',5.027,6.603,5.911,32.),
                         ('居室',2.52,2.64,5.84,31.),('楼梯',7.06,4.4,5.14,32.)]:
    bulb('house',name+' · 吊灯',(x,y,h-.222),power,(1.,.604,.309),.096)
bulb('house','檐下 · 灯泡',(4.,-1.75,2.735),21.,(1.,.639,.323),.138)
area('house','门厅 · 顶面漫反射',(2.41,2.684,3.061),(1.11,2.406,1.129),2.06,2.34,16.2,(1.,.83,.625))

camera_map={}
for key,(eye,look) in views.items():
    data=bpy.data.cameras.new('View_'+key)
    data.sensor_fit='VERTICAL';data.sensor_height=24.
    data.lens=12./math.tan(math.radians(29.))
    data.clip_start=.045;data.clip_end=410.
    data.display_size=.17;data.dof.use_dof=False
    cam=bpy.data.objects.new('View_'+key,data)
    cameras.objects.link(cam);cam.location=eye;aim(cam,look)
    cam['注视点 Z向上']=[float(v) for v in look]
    camera_map[key]=cam
scene.camera=camera_map.get('hall',next(iter(camera_map.values())))
for screen in bpy.data.screens:
    if screen.name=='Layout':
        for a in screen.areas:
            if a.type!='VIEW_3D':continue
            space=a.spaces.active
            space.clip_start=.025
            space.overlay.show_extras=False
            space.shading.type='SOLID';space.shading.color_type='TEXTURE'
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=8
notes=bpy.data.texts.new('请先读我 · 皇朝录像厅')
notes.write('''皇朝录像厅 · 参考场景

坐标单位为米，Z 轴向上。机位按 game/views.json 建立，垂直视场 58°。
在场景属性切换活动相机，再进入相机视图。初始视口采用实体预览，F12 可检查灯光。
室内使用暖色门厅灯、幕帘透光与较冷的管灯。灯具按区域收在「06　摄影照明」中。
两台电视使用脚本生成的原创灯塔海面静帧，供离线检查玻璃、亮度及空间反光。
所有网格来自 game/models/hall.gltf。离线灯光和贴图独立于漫游程序的交互与实时播放。
手修请另存工作副本，下次执行 src/scene.py 会覆盖生成的同名文件。
''')
DEST.parent.mkdir(parents=True,exist_ok=True);QA.mkdir(parents=True,exist_ok=True)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
# Avoid silently delivering externally referenced maps if packing failed.
unpacked=[im.name for im in bpy.data.images if im.source=='FILE' and im.users>0 and not im.packed_file]
if unpacked:raise RuntimeError('未能内嵌图像 '+', '.join(unpacked))
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True)
print('Saved',DEST,len(meshes),'meshes',len(camera_map),'cameras',flush=True)
for key in requested:
    scene.camera=camera_map[key]
    scene.render.filepath=str(QA/('cycles_'+key+'.png'))
    bpy.ops.render.render(write_still=True)
