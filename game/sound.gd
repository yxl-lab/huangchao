extends Node3D
var sources={}
var sounds={}
var base_db={}
var player
var music
var motor
var running=true
var radio=false
var room_mix=0.
var time=0.
var voices=[]
var num=0
var lp=AudioEffectLowPassFilter.new()
var rev=AudioEffectReverb.new()
func bus(tag,fx):
 AudioServer.add_bus()
 var i=AudioServer.bus_count-1
 AudioServer.set_bus_name(i,tag)
 AudioServer.add_bus_effect(i,fx)
 return tag
func speaker(pos,name,db,near,track,bus_name):
 var p=AudioStreamPlayer3D.new()
 add_child(p)
 p.position=Vector3(pos[0],pos[2],-pos[1])
 p.attenuation_model=AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
 p.attenuation_filter_cutoff_hz=13500
 p.unit_size=near
 p.panning_strength=.73
 p.volume_db=-70.
 p.bus=bus_name
 var wav=load("res://audio/"+track+".wav")
 wav.loop_begin=0
 wav.loop_end=roundi(wav.get_length()*wav.mix_rate)
 wav.loop_mode=AudioStreamWAV.LOOP_FORWARD
 p.stream=wav
 sources[name]=p
 base_db[name]=db
 p.play()
 return p
func setup():
 for s in ['tape','door','click','step','step2','step3','step4']:
  sounds[s]=load('res://audio/'+s+'.wav')
 lp.cutoff_hz=11000.
 rev.wet=.119
 rev.room_size=.44
 rev.damping=.71
 rev.predelay_msec=12.
 var auditorium=bus("放映声",lp)
 var room=bus("厅堂",rev)
 player=speaker([3.83,13.576,1.2],"feature",-5.9,2.81,"feature",auditorium)
 motor=speaker([3.77,10.96,3.14],"hall",-12.,3.78,"hall",auditorium)
 music=speaker([3.51,.73,4.26],"radio",-7.,1.96,"radio",room)
 speaker([3.66,-2.09,1.61],"wind",-7.,3.12,"wind",room)
 speaker([2.87,-9.14,1.58],"rail",-11.,7.36,"rail",room)
 for j in range(6):
  var p=AudioStreamPlayer3D.new()
  add_child(p)
  p.unit_size=2.1
  p.bus=room
  p.panning_strength=.66
  voices.append(p)
func cue(id,where,db=-6.,pitch=1.0):
 var p=voices[num%voices.size()]
 num+=1
 p.stop()
 p.position=where
 p.stream=sounds[id]
 p.pitch_scale=pitch
 p.volume_db=db
 p.play()
func mix_frame(dt,camera,open):
 time+=dt
 var room=clampf((camera.y-2.)/2.376,0.,1.)
 var v=clampf((camera.z+5.64)/1.146,0.,1.)
 room_mix=lerpf(room_mix,clampf(v*(1.-.48*open)+room,0.,1.),1.-exp(-dt*5.82))
 lp.cutoff_hz=14840.*pow(.059,room_mix)
 for k in sources:
  var goal=base_db[k]+linear_to_db(clampf(time*.79,.001,1.))
  if k=="feature" or k=="hall":
   goal-=room_mix*14.
   if k=="feature" and not running:goal=-80.
  if k=="radio":goal=goal-16.*(1.-room) if radio else -80.
  if k in ["rail","wind"]:goal-=7.6*(1.-v)+4.*room
  var p=sources[k]
  p.volume_db=lerpf(p.volume_db,goal,1.-exp(-dt*13.4))
func stop_all():
 for p in get_children():
  p.stop()
  p.stream=null
