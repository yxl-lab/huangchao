extends CanvasLayer
# One canvas for the near-object prompt and the pause sheet.
var host
var sheet:=Control.new()
var cue:Label
var title:Label
var settings:VBoxContainer
var tour_button:Button
var daylight:Button
var quality:Button
var serif:Font=preload("res://fonts/HallSerif.ttf")
var sans:Font=preload("res://fonts/HallSans.ttf")
var seconds=0.0
const CREAM=Color("f3ebd4")
const GOLD=Color("edc377")
const MUTED=Color("bac6b5")
func boxstyle(col:Color,stroke=false):
	var s=StyleBoxFlat.new()
	s.bg_color=col
	s.set_corner_radius_all(5)
	if stroke:
		s.border_color=Color("a7b79a70")
		s.set_border_width_all(1)
	s.content_margin_left=17
	s.content_margin_right=17
	s.content_margin_top=9
	s.content_margin_bottom=9
	return s
func label(parent,txt,size,col=CREAM,song=false):
	var l=Label.new()
	l.text=txt
	l.add_theme_color_override("font_color",col)
	l.add_theme_font_size_override("font_size",size)
	l.add_theme_font_override("font",serif if song else sans)
	parent.add_child(l)
	return l
func button(parent,txt,fn):
	var b=Button.new()
	b.text=txt
	b.focus_mode=Control.FOCUS_NONE
	b.add_theme_font_override("font",sans)
	b.add_theme_font_size_override("font_size",23)
	b.add_theme_color_override("font_color",CREAM)
	b.add_theme_color_override("font_hover_color",GOLD)
	b.add_theme_stylebox_override("normal",boxstyle(Color("21332ef0"),true))
	b.add_theme_stylebox_override("hover",boxstyle(Color("425343"),true))
	b.add_theme_stylebox_override("pressed",boxstyle(Color("415347"),true))
	b.pressed.connect(fn)
	b.custom_minimum_size.y=56
	b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	parent.add_child(b)
	return b
func hrow(parent):
	var h=HBoxContainer.new()
	h.add_theme_constant_override("separation",13)
	parent.add_child(h)
	return h
func slider(key,lo,hi,initial,fn):
	var h=hrow(settings)
	label(h,key,22,MUTED).custom_minimum_size.x=114
	var s=HSlider.new()
	s.min_value=lo
	s.max_value=hi
	s.value=initial
	s.custom_minimum_size=Vector2(290,38)
	h.add_child(s)
	var v=label(h,str(int(initial)),22)
	s.value_changed.connect(func(n): v.text=str(int(n));fn.call(n))
func setup(main):
	host=main
	cue=label(self,"",24)
	cue.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	cue.add_theme_stylebox_override("normal",boxstyle(Color("0b191bc9")))
	cue.hide()
	title=label(self,"  皇朝录像厅     /     桦林 · 一九九七年十月      ·      方向键或 WASD 行走     鼠标转头     Esc 菜单  ",24,CREAM)
	title.add_theme_stylebox_override("normal",boxstyle(Color("0b191bd5")))
	title.position=Vector2(80,940)
	add_child(sheet)
	sheet.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var veil=ColorRect.new()
	veil.color=Color("101e2373")
	sheet.add_child(veil)
	veil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var card=PanelContainer.new()
	sheet.add_child(card)
	card.position=Vector2(355,206)
	card.custom_minimum_size=Vector2(1210,668)
	card.add_theme_stylebox_override("panel",boxstyle(Color("10231ff7"),true))
	var margin=MarginContainer.new()
	for side in ["left","top","right","bottom"]:margin.add_theme_constant_override("margin_"+side,38)
	card.add_child(margin)
	var columns=hrow(margin)
	columns.add_theme_constant_override("separation",70)
	var left=VBoxContainer.new()
	left.custom_minimum_size.x=520
	left.add_theme_constant_override("separation",16)
	columns.add_child(left)
	label(left,"LOST WORLDS      /      CASE 03",19,GOLD)
	label(left,"皇朝录像厅",54,CREAM,true)
	label(left,"桦林    ·    一九九七年十月",22,MUTED)
	var actions=hrow(left)
	button(actions,"继续漫游",func():host.pause_game(false))
	tour_button=button(actions,"自动漫游",func():host.start_tour();host.pause_game(false))
	label(left,"选个位置",22,GOLD)
	var spots=GridContainer.new()
	spots.columns=3
	spots.add_theme_constant_override("h_separation",10)
	spots.add_theme_constant_override("v_separation",10)
	left.add_child(spots)
	var keys=["hall","glass","counter","entrance","stairs","loft"]
	for i in range(6):
		var key=keys[i]
		button(spots,["放映厅","电视前","柜 台","门 外","楼梯口","楼 上"][i],func():host.jump(key);host.pause_game(false))
	label(left,"WASD 或方向键行走     Shift 快走     E 交互\nT 自动漫游     R 回厅内     Esc 暂停或继续",21,MUTED)
	settings=VBoxContainer.new()
	settings.add_theme_constant_override("separation",19)
	settings.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	columns.add_child(settings)
	label(settings,"视听设置",31,CREAM,true)
	slider("转头速度",1,100,host.sensitivity,func(v):host.sensitivity=v)
	slider("垂直视角",43,80,host.cam.fov,func(v):host.cam.fov=v)
	slider("环境音量",0,100,host.volume,func(v):host.sound_level(v))
	var h=hrow(settings)
	daylight=button(h,"开场灯",func():host.lighting.mode(not host.lighting.warm);refresh())
	quality=button(h,"高画质",func():host.quality_mode(not host.high);refresh())
	var bob=button(settings,"",func():host.bob=not host.bob;refresh())
	bob.name="Bobbing"
	label(settings,"鼠标或移动键可以随时接管漫游。\n空格坐下或起身　L 调灯　E 开门或操作设备。",20,MUTED)
	var foot=hrow(settings)
	button(foot,"切换全屏",func(): DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN))
	button(foot,"退出",func():host.finish())
	sheet.hide()
	refresh()
func refresh():
	daylight.text="观影灯" if host.lighting.warm else "开场灯"
	quality.text="高画质" if host.high else "流畅"
	settings.get_node("Bobbing").text="步行起伏    "+("开启" if host.bob else "关闭")
	tour_button.text="结束漫游" if host.touring else "自动漫游"
func update_view(dt,txt):
	seconds+=dt
	title.modulate.a=clampf(6.4-seconds,0,1)
	title.visible=seconds<6.4
	cue.visible=txt!=""
	if cue.visible:
		cue.text="  E     "+txt+"  "
		cue.reset_size()
		cue.position=Vector2(960-cue.size.x*.5,840)
