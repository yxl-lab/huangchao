extends Node3D
var env=Environment.new()
var film=ShaderMaterial.new()
var fans=[]
var leaves=[]
var fill=[]
var tubes=[]
var screen
var upper
var sun
var lamp
var tea
var warm=false
var show=true
var high=true
var day=false
var shadows=[]
var upper_meshes=[]
var lower_meshes=[]
var previous=[]
var stair_light
var t=0.
var halllights=[]
var roomlights=[]
var movie_mesh
var shader_list={}
func omni(p,e,r,c,shadow=false):
 var n=OmniLight3D.new()
 add_child(n)
 n.position=Vector3(p[0],p[2],-p[1])
 n.light_color=Color(c)
 n.light_energy=e
 n.omni_range=r
 n.omni_attenuation=1.39
 n.shadow_enabled=shadow
 n.shadow_bias=.035
 n.shadow_normal_bias=.54
 n.shadow_blur=2.1
 n.light_size=.03
 n.light_specular=.4
 n.light_volumetric_fog_energy=1.
 if p[1]>7:halllights.append(n)
 elif p[2]>3.4:roomlights.append(n)
 return n
func floor_skin(upper_level):
 var m=ShaderMaterial.new()
 m.shader=preload("res://tile.gdshader")
 var key="floor" if upper_level else "concrete"
 for a in [["surface",""],["bump","_n"],["wear","_r"]]:
  m.set_shader_parameter(a[0],load("res://models/"+key+a[1]+".jpg"))
 m.set_shader_parameter("baked",load("res://models/"+("uppershade" if upper_level else "groundshade")+".png"))
 m.set_shader_parameter("depth",7.65 if upper_level else 14.5)
 return m
func setup(town):
 dust()
 sections(town)
 var world=WorldEnvironment.new()
 add_child(world)
 world.environment=env
 env.background_mode=Environment.BG_SKY
 env.sky=Sky.new()
 var sky=ProceduralSkyMaterial.new()
 sky.sky_top_color=Color("3b5b81")
 sky.sky_horizon_color=Color("f0b582")
 sky.ground_horizon_color=Color("b3917a")
 sky.ground_bottom_color=Color("51453b")
 env.sky.sky_material=sky
 env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
 env.ambient_light_color=Color("c8d7df")
 env.ambient_light_energy=.192
 env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
 env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
 env.tonemap_white=4.0
 env.tonemap_exposure=1.13
 env.ssao_enabled=true
 env.ssao_radius=.77
 env.ssao_intensity=3.95
 env.ssao_power=1.67
 env.ssao_light_affect=.52
 env.ssao_ao_channel_affect=.48
 env.glow_enabled=true
 env.glow_intensity=.335
 env.glow_bloom=.034
 env.glow_hdr_threshold=1.03
 env.glow_strength=.83
 env.fog_enabled=true
 env.fog_density=.0045
 env.fog_light_color=Color("967965")
 env.fog_light_energy=.53
 sun=DirectionalLight3D.new()
 add_child(sun)
 sun.look_at(Vector3(-.35,-.342,-1.),Vector3.UP)
 sun.light_color=Color("ffcd93")
 sun.light_energy=1.8
 sun.shadow_enabled=true
 sun.shadow_bias=.021
 sun.shadow_normal_bias=.61
 sun.directional_shadow_max_distance=27
 sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
 sun.directional_shadow_blend_splits=true
 sun.shadow_blur=1.36
 screen=omni([3.825,13.26,1.35],.738,3.16,"81ccf5")
 screen.light_specular=.08
 for y in [7.02,10.34,13.26]:
  for x in [2.02,5.69]:
   var b=omni([x,y,2.46 if y<7.5 else 2.96],.619,4.03,"d3edf6")
   b.light_specular=.043
   tubes.append(b)
 fill=[omni([1.17,10.08,2.054],2.25,5.76,"ff9742",true),omni([6.896,11.81,1.68],2.04,4.48,"ff823e",true),omni([6.343,7.77,1.946],1.472,4.3,"ff8741"),omni([1.65,6.9,1.71],.52,3.38,"ffc271")]
 for b in fill:b.light_specular=.092
 var practical=omni([5.45,6.61,2.527],1.23,2.57,"ffa04d")
 practical.light_specular=.071
 var kicker=omni([3.566,13.104,1.579],.237,2.947,"a6cbff")
 kicker.light_specular=.043
 lamp=omni([3.734,2.64,2.422],2.39,4.82,"ffbc6d",true)
 tea=omni([2.044,2.426,1.862],.73,2.67,"ffd59e")
 tea.light_specular=.071
 lamp.light_specular=.13
 omni([3.485,.491,1.97],.82,3.54,"f8ddab")
 omni([3.947,-1.74,2.578],1.26,4.83,"ffac62")
 stair_light=omni([7.04,3.663,4.67],1.85,4.69,"ffc282")
 var step_fill=omni([7.141,1.57,2.56],1.356,3.88,"ffc478")
 step_fill.light_specular=.025
 omni([5.07,6.387,5.58],1.12,3.58,"ffbb6c")
 upper=omni([2.483,2.676,5.437],1.78,4.96,"ffc272",true)
 var desk=omni([2.91,.554,4.893],.92,4.76,"b9d5e4")
 desk.light_specular=0.
 upper.light_specular=.024
 film.shader=preload("res://film.gdshader")
 var floors=[floor_skin(false),floor_skin(true)]
 shadows=floors
 for n in town.get_children():
  if not n is MeshInstance3D:continue
  var id=String(n.name)
  if id.begins_with("Door"):
   var front=id.begins_with("DoorFront")
   var s=1 if id.ends_with("0") else -1
   var pivot=Vector3(3.74-s*.82,0,.035) if front else Vector3(3.77-s*.738,0,-5.42)
   leaves.append([n,n.transform,pivot,s,1 if front else 0])
  if id.begins_with("Blades"):fans.append([n,n.transform,Vector3(3.771,3.2,-8.83 if id=="Blades9" else -11.893)])
  for j in n.mesh.get_surface_count():
   var m=n.mesh.surface_get_material(j)
   if not m is BaseMaterial3D:continue
   var key=String(m.resource_name)
   m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
   if key=="CRTimage":
    n.set_surface_override_material(j,film)
    movie_mesh=n
   if key=="floorUp" or key=="floorMain":n.set_surface_override_material(j,floors[int(key=="floorUp")])
   if key=="lampTube" or key=="amber" or key=="orangebulb" or key=="LED" or key=="sign5":
    m.emission_enabled=true
    m.emission=Color("d8f0f9") if key=="lampTube" else Color("ff8228") if key!="sign5" else Color("690a01")
    m.emission_energy_multiplier=3.43 if key=="lampTube" else 2.88 if key=="orangebulb" else 1.58
    shader_list[key]=m
   if key in ["smokeglass","bottle"]:
    m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
    m.metallic_specular=.005
   if key=="smokeglass":m.albedo_color=Color(.68,.75,.72,.115)
 print("LIGHTS screen=",movie_mesh!=null," fans=",fans.size()," doors=",leaves.size()," emissive=",shader_list.keys())
func mode(value):
 warm=value
 for b in tubes:b.light_energy=.118 if warm else .619
 if shader_list.has("lampTube"):shader_list["lampTube"].emission_energy_multiplier=.13 if warm else 3.43
func set_quality(v):
 high=v
 env.ssao_enabled=v
 env.glow_enabled=v
 sun.shadow_enabled=v
 fill[0].shadow_enabled=v
 fill[1].shadow_enabled=false
 lamp.shadow_enabled=v
 upper.shadow_enabled=v
func pivot(a,angle):
 var r=Basis(Vector3.UP,angle)
 var o=a[1]
 a[0].transform=Transform3D(r*o.basis,a[2]+r*(o.origin-a[2]))
func update(dt,angles,eye):
 t+=dt
 for a in leaves:pivot(a,angles[a[4]]*a[3]*(-1 if a[4]==1 else 1))
 for a in fans:pivot(a,t*2.4)
 zones(eye)
 screen.light_energy=(.777+.052*sin(t*3.22)+.033*sin(t*11.66)) if show else 0.
 film.set_shader_parameter("on",1. if show else 0.)
func dust():
 var q=QuadMesh.new()
 q.size=Vector2(.016,.016)
 var a=ShaderMaterial.new()
 a.shader=preload("res://speck.gdshader")
 q.material=a
 for x in [1.71,5.78]:
  var dust=CPUParticles3D.new()
  add_child(dust)
  dust.mesh=q
  dust.amount=127
  dust.lifetime=22.
  dust.preprocess=16.
  dust.emission_shape=CPUParticles3D.EMISSION_SHAPE_BOX
  dust.emission_box_extents=Vector3(1.38,1.47,2.35)
  dust.gravity=Vector3(0,-.003,0)
  dust.initial_velocity_min=.018
  dust.initial_velocity_max=.069
  dust.spread=155.
  dust.position=Vector3(x,2.16,-10.22)
  dust.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func hide_block(p,size):
 var blocker=OccluderInstance3D.new()
 var shape=BoxOccluder3D.new()
 blocker.occluder=shape
 shape.size=size
 blocker.position=p
 add_child(blocker)
func sections(town):
 hide_block(Vector3(3,3.27,-3.81),Vector3(5.96,.123,7.571))
 hide_block(Vector3(1.428,1.55,-5.42),Vector3(2.824,3.052,.12))
 hide_block(Vector3(5.34,1.55,-5.42),Vector3(1.433,3.051,.12))
 hide_block(Vector3(6.1,1.53,-4.126),Vector3(.063,3.01,2.46))
 hide_block(Vector3(6.07,4.926,-2.788),Vector3(.096,2.933,5.51))
 hide_block(Vector3(2.225,4.926,-5.5),Vector3(4.423,2.995,.102))
 hide_block(Vector3(1.511,.362,-2.432),Vector3(.53,.547,2.77))
 for n in town.get_children():
  if not n is MeshInstance3D:continue
  var k=String(n.name)
  if k.begins_with("Loft_") and k!="Loft_shell":upper_meshes.append(n)
  elif k in ["Slatted_benches","Concessions_left_behind","Tape_libraries","Tea","Tea_used","Playback_controls","Playback_media","Playback_station","Phosphor","Power_cords","Falls_wall","Fluted_side_drapes","Curtain_wings","Bench_life","Blades9","Blades12","Fan","vshop_counter","vshop_rental_shelves"]:lower_meshes.append(n)
  if k in ["Tape_libraries","old_sockets","Playback_media","Playback_controls","vshop_rental_shelves","Distant_streets","Loft_17_calendar","Concessions_left_behind","Blades9","Blades12","Tea_used","Wear"]:n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func zones(eye):
 var above=eye.y>2.8
 var below=eye.y<3.62
 if previous==[above,below]:return
 previous=[above,below]
 for n in lower_meshes:n.visible=below
 for n in upper_meshes:n.visible=above
 for light in halllights:light.visible=below
 for light in roomlights:light.visible=above or light==stair_light
 lamp.visible=below
 tea.visible=below
