extends SceneTree
# 独立抽查入口。沿用游戏的视口、镜头、碰撞、楼梯高度、灯光与门扇状态。
# 启动参数放在 -- 后面，依次为输出目录和十进制随机种子。

class AuditPlayer:
    extends "res://main.gd"

    # 保留主场景 shots 模式的无界面、无输入和最小化补绘逻辑。
    # 拍摄顺序与退出时机由外部 SceneTree 负责。
    func shots():
        pass

var player
var rng = RandomNumberGenerator.new()
var out_dir = ""
var finished = false
var captured = 0

func _initialize():
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    call_deferred("_run")

func _abort(reason):
    if finished:
        return
    finished = true
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    push_error("ANGLES_FAIL " + str(reason))
    quit(1)

func _timeout():
    _abort("180 秒内未完成拍摄，已保存 %d 张" % captured)

func _reachable(origin: Vector2, point: Vector2, level: int) -> bool:
    # 每次从同区导览路点出发，沿直线按不超过 3 cm 的步长检测碰撞。
    var steps = maxi(1, ceili(origin.distance_to(point) / 0.03))
    for i in range(steps + 1):
        var p = origin.lerp(point, float(i) / steps)
        if not player.allowed(p, level):
            return false
    return true

func _shoot(spec):
    var label = spec[0]
    var layer = spec[1]
    var waypoint = player.path[spec[2]]
    var origin = Vector2(waypoint[0], waypoint[1])
    var area: Rect2 = spec[3]
    var center: Vector3 = spec[4]
    var jitter: Vector3 = spec[5]
    player.side = layer
    player.pos = origin
    var tries = 0
    var found = false
    for attempt in range(128):
        tries = attempt + 1
        var candidate = Vector2(rng.randf_range(area.position.x, area.end.x),
                                rng.randf_range(area.position.y, area.end.y))
        if _reachable(origin, candidate, layer):
            player.pos = candidate
            found = true
            break
    if not found:
        _abort("%s 从导览点 %d 未能抽到可通行位置" % [label, spec[2]])
        return
    var aim = center + Vector3(rng.randf_range(-jitter.x, jitter.x),
                               rng.randf_range(-jitter.y, jitter.y),
                               rng.randf_range(-jitter.z, jitter.z))
    player.cam.position = player.eye()
    player.cam.look_at(player.xyz(aim), Vector3.UP)
    player.yaw = player.cam.rotation.y
    player.pitch = clampf(player.cam.rotation.x, -1.49, 1.49)
    player.cam.rotation = Vector3(player.pitch, player.yaw, 0.0)
    player.lighting.update(0.035, player.angles, player.cam.position)
    for i in range(12):
        await RenderingServer.frame_post_draw
    if finished:
        return
    if not player.allowed(player.pos, layer) or not player.cam.position.is_equal_approx(player.eye()):
        _abort("%s 机位不符合玩家碰撞或视高" % label)
        return
    if Input.mouse_mode != Input.MOUSE_MODE_VISIBLE:
        _abort("%s 鼠标状态异常" % label)
        return
    var image = root.get_texture().get_image()
    if image == null or image.is_empty():
        _abort("%s 视口图为空" % label)
        return
    var file = out_dir.path_join(label + ".png")
    var result = image.save_png(file)
    if result != OK:
        _abort("写入失败 %s %s" % [file, error_string(result)])
        return
    captured += 1
    var eye = Vector3(player.pos.x, player.pos.y, player.cam.position.y)
    print("ANGLE ", label, " layer=", layer, " anchor=", spec[2], " attempts=", tries,
          " eye_xyz=", eye, " aim_xyz=", aim, " yaw_deg=", rad_to_deg(player.yaw),
          " pitch_deg=", rad_to_deg(player.pitch), " fov_deg=", player.cam.fov,
          " pixels=", image.get_size(), " legal=true")

func _run():
    create_timer(180.0, true, false, true).timeout.connect(_timeout)
    var args = OS.get_cmdline_user_args()
    if args.size() != 2 or not args[1].is_valid_int():
        _abort("请传入输出目录和整数种子")
        return
    out_dir = args[0]
    rng.seed = args[1].to_int()
    print("ANGLES_BEGIN seed=", rng.seed, " coordinates=Blender_XYZ_m output=", out_dir)
    player = AuditPlayer.new()
    player.params = PackedStringArray(["shots", out_dir])
    player.testing = true
    root.add_child(player)
    if not player.stills or not player.cam.is_inside_tree():
        _abort("主场景初始化未完成")
        return
    # 编号、楼层、tour.json 起点、XY 抽样矩形、视线目标及其各轴偏移上限。
    # 目标以场景坐标表示。楼梯两端的站位均处于梯段中部，分别向上、向下看。
    var specs = [
        ["01_hall_chairs", 0, 3, Rect2(3.17, 10.45, 1.47, 2.46), Vector3(5.85, 9.49, 0.85), Vector3(0.44, 0.61, 0.23)],
        ["02_hall_shelves", 0, 7, Rect2(5.94, 6.39, 0.85, 0.73), Vector3(5.54, 5.88, 1.48), Vector3(0.21, 0.07, 0.26)],
        ["03_stairs_up", 1, 14, Rect2(6.56, 2.31, 0.68, 1.02), Vector3(7.46, 6.11, 4.29), Vector3(0.29, 0.27, 0.34)],
        ["04_stairs_down", 1, 14, Rect2(7.07, 3.57, 0.47, 0.91), Vector3(6.57, 1.21, 0.81), Vector3(0.23, 0.27, 0.19)],
        ["05_foyer_counter", 0, 10, Rect2(2.08, 1.09, 0.57, 0.95), Vector3(1.56, 2.66, 1.11), Vector3(0.12, 0.31, 0.14)],
        ["06_foyer_doors", 0, 9, Rect2(4.42, 2.15, 0.91, 1.65), Vector3(3.08, 0.03, 1.35), Vector3(0.57, 0.08, 0.36)],
        ["07_loft_desk", 2, 20, Rect2(2.25, 1.78, 0.84, 0.97), Vector3(3.42, 0.62, 4.31), Vector3(0.31, 0.13, 0.17)],
        ["08_loft_table", 2, 18, Rect2(4.36, 3.23, 0.95, 1.19), Vector3(3.86, 2.46, 4.23), Vector3(0.29, 0.22, 0.14)]
    ]
    for spec in specs:
        await _shoot(spec)
        if finished:
            return
    finished = true
    print("ANGLES_END count=", captured, " seed=", rng.seed)
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    player.finish()

