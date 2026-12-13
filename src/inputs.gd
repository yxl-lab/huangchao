extends SceneTree
# Additional integration checks. No system input, clicks, mouse grab or user desktop access.
class TestPlayer:
    extends "res://main.gd"
    func selfcheck():
        pass

var p
var failed=false
func _initialize():
    call_deferred("run")
func expect(condition,title):
    print("PASS " if condition else "FAIL ",title)
    if not condition:failed=true
func key(code,down):
    var e=InputEventKey.new()
    e.keycode=code
    e.physical_keycode=code
    e.pressed=down
    Input.parse_input_event(e)
    Input.flush_buffered_events()
func hold(code,n):
    key(code,true)
    p.testing=false
    p.checking=false
    for i in range(n):p._process(.025)
    p.checking=true
    p.testing=true
    key(code,false)
func mouse(delta):
    var e=InputEventMouseMotion.new()
    e.relative=delta
    e.screen_relative=delta
    p._input(e)
func run():
    p=TestPlayer.new()
    p.params=PackedStringArray(["check","input"])
    root.add_child(p)
    await process_frame
    var start=p.pos
    hold(KEY_W,16)
    expect(p.pos.y>start.y+.49,"W advances, displacement "+str(p.pos-start))
    hold(KEY_S,16)
    expect(p.pos.distance_to(start)<.013,"S returns")
    hold(KEY_D,7)
    expect(p.pos.x>start.x+.209,"D strafe")
    hold(KEY_A,7)
    expect(p.pos.distance_to(start)<.013,"A returns")
    p.start_tour()
    var old=p.yaw
    mouse(Vector2(65,80))
    expect(not p.touring and p.yaw<old-.05 and p.pitch<-.09,"mouse interrupts tour and turns view")
    p.jump('stairs')
    p.yaw=0
    hold(KEY_W,250)
    expect(p.side==2 and p.pos.y>=6.48 and p.eye().y>4.95,"stairs up "+str(p.pos))
    hold(KEY_S,250)
    expect(p.side==0 and p.pos.y<.8,"stairs down "+str(p.pos))
    p.jump('entrance')
    p.yaw=0
    hold(KEY_W,96)
    expect(p.pos.y<-.27,"closed shopfront blocks motion")
    p.key_press(KEY_E)
    expect(not p.opening[1],"do not swing door through visitor")
    hold(KEY_S,38)
    p.key_press(KEY_E)
    for i in 50:p.mechanics(.024)
    expect(p.opening[1] and p.angles[1]>1.55,"front door opens after stepping back")
    hold(KEY_W,78)
    expect(p.pos.y>.67 and p.side==0,"walk in from porch "+str(p.pos))
    p.key_press(KEY_R)
    p.key_press(KEY_SPACE)
    hold(KEY_W,5)
    expect(not p.sitting,"movement stands up")
    p.quality_mode(false)
    expect(not p.high and p.get_viewport().scaling_3d_scale<.72,"fast mode")
    p.quality_mode(true)
    expect(p.high and p.get_viewport().scaling_3d_scale==1,"quality mode")
    print("INPUTS_END failed=",failed)
    await create_timer(.65,true,false,true).timeout
    p.finish()
