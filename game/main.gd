extends Node3D
# Movement uses the model's X,Y plan in metres. Render coordinates are X,Z,-Y.
var town
var lighting=preload("res://lighting.gd").new()
var sound=preload("res://sound.gd").new()
var hud=preload("res://overlay.gd").new()
var cam=Camera3D.new()
var params=OS.get_cmdline_user_args()
var views=read("views")
var path=read("tour")
var obstacles=[[],[],[]]
var pos=Vector2.ZERO
var yaw=0.
var pitch=0.
var side=0
var high=true
var bob=false
var sensitivity=37.
var volume=74.
var pace=0.
var phase=0.
var step_num=0
var sitting=false
var seat=Vector3.ZERO
var opening=[false,false]
var angles=[0.,0.]
var msg=""
var remaining=0.
var seek_delay=0.
var playing=true
var leaving=false
var testing=false
var stills=false
var checking=false
var touring=false
var turn=0
var dwell=0.
var stalled=0.
var loops=0
var presented=0
var logging=false
var log_start=0
var last_time=0
var frames=0
var writing=false
var timer_limit=0.
var wave
var csv
var last_capture=-1
var outfile=""
var blocked_draw=false
const R=.205
func read(k):
 return JSON.parse_string(FileAccess.get_file_as_string("res://"+k+".json"))
func xyz(p):return Vector3(p[0],p[2],-p[1])
func _ready():
 get_tree().auto_accept_quit=false
 process_mode=Node.PROCESS_MODE_ALWAYS
 town=load("res://models/hall.gltf").instantiate()
 add_child(town)
 add_child(lighting)
 lighting.setup(town)
 add_child(cam)
 cam.fov=58.
 cam.near=.034
 cam.far=82
 add_child(sound)
 sound.process_mode=Node.PROCESS_MODE_PAUSABLE
 if not params.has("shots"):sound.setup()
 sound_level(volume)
 add_child(hud)
 hud.setup(self)
 for level in [0,2]:
  for a in read("upper" if level else "hall_data"):
   var sz=Vector2(a[2],a[3])
   obstacles[level].append(Rect2(Vector2(a[0],a[1])-sz/2,sz))
 quality_mode(not params.has("fast"))
 jump("hall")
 stills=params.has("shots")
 checking=params.has("check")
 writing=params.has("capture")
 testing=stills or checking or writing or params.has("bench")
 print("BOOT ",RenderingServer.get_video_adapter_name()," ",get_viewport().get_texture().get_size()," scale ",get_viewport().scaling_3d_scale," ",params)
 if not testing:
  Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
  return
 hud.visible=checking
 hud.title.hide()
 hud.title.modulate.a=0.
 RenderingServer.frame_post_draw.connect(postdraw)
 if stills:shots()
 elif checking:selfcheck()
 else:
  var j=params.find("capture" if writing else "bench")
  outfile=params[j+1]
  timer_limit=float(params[j+2])
  prime()
func quality_mode(h):
 high=h
 get_viewport().scaling_3d_scale=1.0 if h else .713
 lighting.set_quality(h)
func sound_level(v):
 volume=v
 AudioServer.set_bus_volume_db(0,linear_to_db(maxf(.00001,v/100.)))
func jump(key):
 sitting=false
 touring=false
 var eye=xyz(views[key][0])
 pos=Vector2(eye.x,-eye.z)
 side=2 if eye.y>4.8 else 0
 cam.position=eye
 cam.look_at(xyz(views[key][1]))
 yaw=cam.rotation.y
 pitch=cam.rotation.x
 pace=0.
 phase=0.
func pause_game(state):
 get_tree().paused=state
 hud.sheet.visible=state
 hud.refresh()
 Input.mouse_mode=Input.MOUSE_MODE_VISIBLE if state or testing else Input.MOUSE_MODE_CAPTURED
func finish():
 if leaving:return
 leaving=true
 logging=false
 Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
 get_tree().paused=true
 sound.stop_all()
 await get_tree().create_timer(.65,true,false,true).timeout
 get_tree().quit()
func _notification(what):
 if what==NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
  finish()
 elif what==NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready() and not testing:pause_game(true)
func _input(e):
 if leaving or (testing and not checking):return
 if e is InputEventKey and e.pressed and not e.echo:
  if e.keycode==KEY_ESCAPE:
   pause_game(not get_tree().paused)
   return
  if get_tree().paused:return
  match e.keycode:
   KEY_T:start_tour()
   KEY_R:jump("hall")
   KEY_L:lighting.mode(not lighting.warm)
   KEY_ENTER,KEY_E:action(target())
   KEY_SPACE:toggle_seat()
 if get_tree().paused:return
 if e is InputEventMouseMotion and (Input.mouse_mode==Input.MOUSE_MODE_CAPTURED or checking):
  if e.screen_relative.length()>.99:touring=false
  yaw-=e.screen_relative.x*.000049*sensitivity
  pitch=clampf(pitch-e.screen_relative.y*.000049*sensitivity,-1.49,1.49)
 if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT and not testing:
  if Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
  else:action(target())
func door_gap(p,k,a):
 var result=99.
 for s in [-1.,1.]:
  var center=Vector2(3.74,-.035) if k==1 else Vector2(3.77,5.42)
  var half=.82 if k==1 else .738
  var start=center+Vector2(-s*half,0)
  var end=start+Vector2(s*cos(a),sin(a)*(-1 if k else 1))*half
  result=minf(result,p.distance_to(Geometry2D.get_closest_point_to_segment(p,start,end)))
 return result
func swing(k):
 var to=0. if opening[k] else PI*.5
 if side==0:
  for j in 21:
   if door_gap(pos,k,lerpf(angles[k],to,j*.05))<R+.068:
    msg="让开门扇，稍后再试"
    remaining=1.45
    return
 opening[k]=not opening[k]
 sound.cue("door",Vector3(3.74,1.02,.04 if k==1 else -5.42),-7.,1.06 if opening[k] else .951)
func layer_at(p):
 if side==1:
  if p.y<.815:return 0
  if p.y>6.04:return 2
 elif p.x>=6.47:
  if side==0 and pos.y<.815 and p.y>=.815:return 1
  if side==2 and pos.y>6.04 and p.y<=6.04:return 1
 return side
func allowed(p,k):
 if p.x<R or p.x>8.-R:return false
 if k==1:return p.x>=6.47 and p.x<=7.64 and p.y>=.815 and p.y<=6.04
 var on_steps=p.x>=6.47 and p.x<=7.64
 if k==2:
  if p.y<R or p.y>7.285:return false
  if p.x>5.81 and p.y<6.259 and not (on_steps and p.y>=6.04):return false
 else:
  if p.y< -2.765 or p.y>14.295:return false
  if p.x>5.85 and p.y>.606 and p.y<5.73 and not (on_steps and p.y<=.815):return false
  if abs(p.x-3.75)<1.39:
   for j in 2:
    if door_gap(p,j,angles[j])<R+.062:return false
 for a in obstacles[k]:
  if absf(p.x-a.position.x-a.size.x*.5)>a.size.x*.5+R:continue
  if p.distance_squared_to(p.clamp(a.position,a.end))<R*R:return false
 return true
func move(delta):
 var old=pos
 var n=maxi(1,ceili(delta.length()/.037))
 var d=delta/n
 for i in n:
  for v in [Vector2(d.x,0),Vector2(0,d.y)]:
   var k=layer_at(pos+v)
   if allowed(pos+v,k):
    side=k
    pos+=v
 var dist=pos.distance_to(old)
 phase+=dist*5.49
 pace+=dist
 var stride=.349 if side==1 else .658
 if pace>stride:
  pace=0.
  step_num=(step_num+1)%4
  sound.cue(["step","step3","step4","step2"][step_num],cam.position-Vector3(0,1.34,0),-13.,randf_range(.87,1.08))
 return dist
func eye():
 var y=3.4 if side==2 else (3.4*clampf((pos.y-.815)/5.225,0.,1.) if side==1 else 0.)
 return Vector3(pos.x,y+1.58+(.015*sin(phase*2.) if bob else 0.),-pos.y)
func toggle_seat():
 touring=false
 if sitting:
  sitting=false
  return
 if side!=0 or pos.y<6.95 or pos.y>12.62:
  msg="走到放映厅长凳旁再坐下"
  remaining=1.2
  return
 var near=1e5
 for b in obstacles[0].slice(0,8):
  var center=b.get_center()
  var d=pos.distance_to(center)
  if d<near:
   near=d
   seat=Vector3(center.x+clampf(pos.x-center.x,-.661,.661),1.158,-center.y-.056)
 if near>2.1:
  msg="请靠近长凳"
  remaining=1.35
  return
 sitting=true
 var dir=Vector3(3.83,1.204,-13.635)-seat
 yaw=atan2(-dir.x,-dir.z)
 pitch=.005
func target():
 if sitting:return "起身"
 var options=[]
 if side==2:options.append(["收音机",Vector3(3.51,4.26,-.73)])
 if side==0:
  options=[["内门",Vector3(3.77,1.24,-5.42)],["正门",Vector3(3.74,1.24,.035)],["电视",Vector3(3.83,1.13,-13.591)],["带柜",Vector3(5.63,1.57,-5.993)],["售票",Vector3(1.66,1.01,-2.21)]]
 var best=.61
 var key=""
 for a in options:
  var d=a[1]-cam.position
  if d.length()>1.99:continue
  var amount=d.normalized().dot(-cam.basis.z)
  if amount>best:
   best=amount
   key=a[0]
 return key
func action(key):
 if key!="":touring=false
 match key:
  "起身":sitting=false
  "内门":swing(0)
  "正门":swing(1)
  "电视":
   playing=not playing
   sound.running=false
   lighting.show=false
   sound.cue("tape",Vector3(3.83,.5,-13.54),-8.)
   seek_delay=1.46 if playing else 0.
  "收音机":
   sound.radio=not sound.radio
   sound.cue("click",Vector3(3.51,4.26,-.73),-5.)
  "带柜":
   lighting.mode(not lighting.warm)
   sound.cue("click",cam.position,-9.)
  "售票":
   msg="皇朝录像厅　　晚场  六点　　《夜渡》　　每场贰元"
   remaining=4.
func hint():
 if remaining>0.:return msg
 match target():
  "起身":return "起身"
  "正门":return "关上正门" if opening[1] else "推开正门"
  "内门":return "关上厅门" if opening[0] else "打开厅门"
  "电视":return "停止放映" if playing else "放映《潮声》"
  "收音机":return "关收音机" if sound.radio else "开收音机"
  "带柜":return "开顶灯" if lighting.warm else "调暗顶灯"
  "售票":return "看晚场票"
 return ""
func start_tour():
 if touring:
  touring=false
  return
 jump("hall")
 touring=true
 turn=0
 dwell=0.
 stalled=0.
func tour(dt):
 var w=path[turn]
 var dest=Vector2(w[0],w[1])
 var v=Vector3(w[2],w[4],-w[3])-cam.position
 var f=1.-exp(-dt*2.51)
 yaw=lerp_angle(yaw,atan2(-v.x,-v.z),f)
 pitch=lerpf(pitch,asin(clampf(v.normalized().y,-1.,1.)),f)
 var dist=pos.distance_to(dest)
 if dist<.025:
  if dwell==0:
   print("WAY ",turn," zone ",side," ",pos)
   if (turn==8 or turn==28) and not opening[0]:swing(0)
   if turn==10 and opening[0]:swing(0)
   if turn==20 and not sound.radio:sound.radio=true
   if turn==22:sound.radio=false
  dwell+=dt
  if dwell>=w[5]:
   dwell=0.
   turn=(turn+1)%path.size()
   if turn==0:loops+=1
  return
 var speed=1.28 if side!=1 else .88
 if writing:speed*=1.24
 var traveled=move((dest-pos).normalized()*minf(dist,speed*dt))
 stalled=stalled+dt if traveled<.04*dt else 0.
 if stalled>1.65:
  print("BLOCKED ",turn," zone ",side," ",pos)
  touring=false
func mechanics(dt):
 for i in 2:
  var a=move_toward(angles[i],PI*.5 if opening[i] else 0.,dt*2.179)
  if side!=0 or door_gap(pos,i,a)>=R+.061:angles[i]=a
 if seek_delay>0:
  seek_delay-=dt
  if seek_delay<=0 and playing:
   sound.player.play()
   sound.running=true
   lighting.show=true
 remaining=maxf(0.,remaining-dt)
func _process(dt):
 if leaving:return
 if testing:
  blocked_draw=not DisplayServer.window_can_draw()
  if blocked_draw:RenderingServer.force_draw(false,dt)
 if get_tree().paused or stills or checking:return
 dt=minf(dt,.129)
 if not testing:
  var x=float(Input.is_physical_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))-float(Input.is_physical_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
  var z=float(Input.is_physical_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN))-float(Input.is_physical_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP))
  if x!=0 or z!=0:
   touring=false
   if not sitting:
    var h=Vector2(x,z).normalized().rotated(-yaw)
    move(Vector2(h.x,-h.y)*dt*(1.997 if Input.is_key_pressed(KEY_SHIFT) else (1.01 if side==1 else 1.36)))
   sitting=false
 if touring:tour(dt)
 mechanics(dt)
 cam.position=cam.position.lerp(seat if sitting else eye(),1.-exp(-dt*(9.82 if sitting else 28.)))
 cam.rotation=Vector3(pitch,yaw,0)
 lighting.update(dt,angles,cam.position)
 sound.mix_frame(dt,cam.position,1. if opening[0] else 0.)
 hud.update_view(dt,hint())
func postdraw():
 presented+=1
 if logging:sample_frame()
func shots():
 var out=params[params.find("shots")+1]
 for k in views:
  if not params.has(k) and not params.has("all"):continue
  jump(k)
  lighting.update(.035,[0.,0.],cam.position)
  for i in 10:await RenderingServer.frame_post_draw
  get_viewport().get_texture().get_image().save_png(out+"_"+k+".png")
  print("SHOT ",k," ",get_viewport().get_texture().get_size()," legal ",allowed(pos,side))
 jump("hall")
 toggle_seat()
 cam.position=seat
 cam.rotation=Vector3(pitch,yaw,0)
 lighting.mode(true)
 lighting.update(.1,[0.,0.],seat)
 for i in 10:await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png(out+"_seated.png")
 finish()
func selfcheck():
 var out=params[params.find("check")+1]
 for i in 6:await RenderingServer.frame_post_draw
 key_press(KEY_ESCAPE)
 print("PAUSE ",get_tree().paused)
 for i in 3:await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png(out+"_menu.png")
 key_press(KEY_ESCAPE)
 print("RESUME ",not get_tree().paused)
 key_press(KEY_SPACE)
 print("SIT ",sitting)
 key_press(KEY_SPACE)
 key_press(KEY_L)
 print("DIM ",lighting.warm)
 key_press(KEY_L)
 for k in ["entrance","radio","glass","tapes","tickets"]:
  jump(k)
  if k=="entrance":
   pos=Vector2(3.74,-1.44)
   cam.position=eye()
  var id=target()
  key_press(KEY_E)
  print("ACTION ",k," ",id," ",opening," ",sound.radio," ",playing," ",lighting.warm)
  if k!="tickets":key_press(KEY_E)
 key_press(KEY_T)
 for i in 14500:
  tour(.02)
  mechanics(.02)
  cam.position=eye()
  if loops==2 or not touring:break
 print("CHECK_END ",loops," ",touring)
 key_press(KEY_R)
 print("RESET ",pos," legal ",allowed(pos,side))
 # Synthetic checks queue two tours of SFX in one frame. Give the audio thread a mix before release.
 await get_tree().create_timer(.83,true,false,true).timeout
 finish()
func key_press(k):
 var ev=InputEventKey.new()
 ev.keycode=k
 ev.pressed=true
 _input(ev)
func prime():
 for i in 45:await RenderingServer.frame_post_draw
 start_tour()
 if writing:
  wave=AudioEffectRecord.new()
  AudioServer.add_bus_effect(0,wave)
  wave.set_recording_active(true)
 csv=FileAccess.open(outfile+".csv",FileAccess.WRITE)
 csv.store_line("elapsed_s,frame_ms,x,y,waypoint,cycle,draws,primitives,covered,frame_number,level,eye_z")
 last_time=Time.get_ticks_usec()
 log_start=last_time
 logging=true
 print("START ",Time.get_datetime_string_from_system()," ",get_viewport().get_texture().get_size())
func sample_frame():
 var stamp=Time.get_ticks_usec()
 var seconds=(stamp-log_start)/1e6
 csv.store_line("%.5f,%.3f,%.3f,%.3f,%d,%d,%d,%d,%d,%d,%d,%.3f"%[seconds,(stamp-last_time)/1e3,pos.x,pos.y,turn,loops,Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),int(blocked_draw),presented,side,cam.position.y])
 last_time=stamp
 frames+=1
 if writing and floori(seconds*15)>last_capture:
  last_capture=floori(seconds*15)
  var im=get_viewport().get_texture().get_image()
  im.resize(1280,720,Image.INTERPOLATE_BILINEAR)
  im.save_jpg(outfile+"_%06d.jpg"%last_capture,.9)
 if frames%90==0:csv.flush()
 if seconds>=timer_limit or not touring:
  logging=false
  csv.close()
  if writing:
   wave.set_recording_active(false)
   wave.get_recording().save_to_wav(outfile+".wav")
  print("END ",seconds," frames ",frames," cycles ",loops," active ",touring)
  finish()
