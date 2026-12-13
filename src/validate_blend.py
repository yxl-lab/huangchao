import bpy
s=bpy.context.scene
m=[o for o in s.objects if o.type=='MESH']
c=[o for o in s.objects if o.type=='CAMERA']
l=[o for o in s.objects if o.type=='LIGHT']
unpacked=[i.name for i in bpy.data.images if i.users>0 and i.source=='FILE' and not i.packed_file]
print('Readback:',len(m),'meshes',len(c),'cameras',len(l),'lights',sum(len(o.data.polygons) for o in m),'polygons')
print('Active camera:',s.camera.name,'maps missing:',unpacked)
assert len(m)==44 and len(c)==14 and len(l)>=10 and not unpacked
