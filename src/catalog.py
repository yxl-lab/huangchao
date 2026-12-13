"""Build the editor's lookup from the current, untransformed craft.py glTF.
No scene import, texture decoding, binary scan or game launch is involved.
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "qa"
MODEL = ROOT / "game/models/hall.gltf"

# Entries follow the Blender collection routing in scene.zone(). Function
# names are verified against the source before a new index is written.
INDEX = {
"01 建筑与楼梯": [
("Foundation", "一层地坪", "hall.structure", "floorMain 由地面着色器替换，范围关联阴影图和通行边界"),
("Paint_and_lime", "外墙、蓝绿墙裙、放映厅隔墙、门框和上亮窗", "hall.structure hall.wall", "隔墙矩形在 hall.bounds，门轴、门洞与遮挡体一起改"),
("Swimming_pool_structure", "放映厅屋顶、横梁、柱、管灯、吊线与配管", "hall.structure", "灯的位置和发光材质见 lighting.setup，离线灯见 scene.py"),
("Loft_shell", "二层楼板与楼梯洞、窗框、房门洞、走廊百叶", "hall.structure hall.window", "隔墙矩形在 hall.main，另查楼梯边界和楼板遮挡体"),
("Balustrade", "踏步主体、两侧栏杆、梯下隔板、门厅与楼上吊灯", "hall.structure", "改坡度时联动 Stairwell、层切换、视高和吊灯光源"),
("Stairwell", "梯段海报、踏步磨损、靠墙扶手、上层走廊布告和杂物间门", "patina.build", "随梯段和走廊移动，走廊杂物间门固定"),
("old_sockets", "两层的明线开关、接线盒和管夹", "patina.build", "跨层合组，移动墙体时分区选择"),
("Wear", "墙裙剥落、压条与售票柜后小凳", "patina.build", "凳子有单独的 block，墙面磨损没有"),
],
"02 门廊与对街": [
("Porch", "檐下地面、梁柱、灯泡、格栅与栏杆", "hall.porch", "柱脚在 hall.bounds，廊前可行走边界见 allowed"),
("Roadster_672_-60_2", "停在门右侧的自行车", "hall.porch bikes.bicycle", "位置影响生成组名，同改 hall.bounds 的车身矩形"),
("Distant_streets", "对街楼房、道路、电杆、架线、行道树", "hall.porch", "远景延伸至通行范围以外，不提供街区碰撞"),
],
"03 门厅与售票": [
("Front_Entrance", "街门门框、固定边窗、门楣和告示", "hall.structure", "两侧墙体在 hall.bounds，活动扇另列"),
("DoorFront0", "街门靠小 X 侧的活动扇，含拉手和贴纸", "hall.structure", "街门第 0 扇，向门廊开"),
("DoorFront1", "街门靠大 X 侧的活动扇，含拉手", "hall.structure", "街门第 1 扇，向门廊开"),
("vshop_counter", "售票柜、票据、印章、账本、散带、糖罐和饮料", "vshop.carpentry vshop.top_goods vshop.notebook vshop.tickets", "柜体在 hall.bounds，另查售票交互点和柜内遮挡体"),
("vshop_rental_shelves", "售票者身后的租带架、纸盒与商品", "vshop.shelves", "货架矩形在 hall.bounds，保留与柜台间的通道"),
("Tea", "梯下茶水柜、热水瓶、搪瓷杯、托盘和墙牌", "hall.details hall.mug hall.thermos", "柜体矩形在 details，杯垫在 Tea_used"),
("Tea_used", "茶水柜上的茶罐、勺、纸片及两处柜面的杯垫", "used.tea", "跨门厅和放映厅，移茶具时按位置选取对应垫片"),
],
"04 放映厅": [
("Door0", "内门靠小 X 侧的活动扇和门上宣传画", "hall.structure", "内门第 0 扇，向放映厅开"),
("Door1", "内门靠大 X 侧的活动扇和门上宣传画", "hall.structure", "内门第 1 扇，向放映厅开"),
("Tape_libraries", "三座带柜、带盒、收录机、小电视、水瓶和后墙海报", "hall.archives tapelib.cases hall.smalltv", "三柜各有 block，另查带柜交互点与摆件锚点"),
("Fluted_side_drapes", "两侧褶帘、挂环和缝边", "hall.seating hall.curtain", "两条长矩形在 hall.bounds，光源另见 lighting.setup"),
("Curtain_wings", "后排左右短帘", "hall.seating", "两条短矩形在 hall.bounds"),
("Slatted_benches", "八张长凳与六把红色折椅", "hall.seating", "逐张设 block，前八个矩形用于坐下判定"),
("Concessions_left_behind", "座位区地面的纸片与瓜子壳", "hall.seating", "无独立碰撞，落点跟随座位区"),
("Bench_life", "椅面上的折报、票纸与提袋", "patina.build", "座椅移动时按坐标跟移"),
("Falls_wall", "电视后方的瀑布画、背板和拼缝", "hall.television", "贴墙固定，图案来自 falls 材质"),
("Playback_station", "电视柜、录像机、主电视外壳、杯和暖瓶", "hall.television", "柜与音箱共用一个 block，联动显像管、操控件、声源和交互点"),
("Phosphor", "主电视的弧面显像管", "hall.television", "保留 CRTimage 和 UV，实时画面见 film.gdshader"),
("Power_cords", "电源线、插座和电视柜两侧音箱", "hall.television", "音箱与柜体共用 television 末尾的 block"),
("Playback_media", "柜顶开盒录像带、备用带、遥控器和纸签", "used.build used.open_case used.cassette used.remote", "跟随柜面，Local 的相对长度用毫米"),
("Playback_controls", "电视铭牌、录像机按键、指示窗和面板标签", "used.hardware", "与 Playback_station 机身位置对应"),
("Fan", "两台吊扇的固定吊杆与电机", "hall.details", "叶片另列，调整轴心后检查上方横梁净距"),
("Blades9", "后排上方三片扇叶", "hall.details", "三片共用一根轴，保留组名"),
("Blades12", "前排上方三片扇叶", "hall.details", "三片共用一根轴，保留组名"),
],
"05 楼上住所": [
("Loft_01_curtains", "窗帘、帘杆和暖气片", "loft.curtains", "窗边矩形还封住床后及脸盆架后的狭缝"),
("Loft_03_bedframe", "床架、被褥、枕头、拖鞋、床头柜与灯", "loft.bed", "床、鞋和床头柜分别登记碰撞"),
("Loft_07_desk", "写字台、椅子、书信、闹钟、笔筒与乐谱", "loft.writing loft.chair", "桌椅各有矩形，收音机单列"),
("Loft_08_radio", "收音机与桌上磁带", "loft.radio", "依托书桌，联动收音机交互点与声源"),
("Loft_09_supper", "餐桌、座椅、碗筷、饭菜和热水瓶", "loft.supper loft.chair", "桌椅分别登记，留出到床与书桌的路径"),
("Loft_10_washstand", "盆架、搪瓷盆、毛巾与水桶", "loft.wash", "盆架和桶分别登记"),
("Loft_12_hooks", "墙钩、外套、挎包与鞋", "loft.outerwear", "沿墙共用一条窄矩形"),
("Loft_14_wardrobe", "衣柜、旅行箱、抽屉柜和柜上小件", "loft.wardrobe", "两处柜体分别登记"),
("Loft_17_calendar", "挂历、衣箱、叠被与床头墙上的乐谱框", "loft.wardrobe", "三处分散摆放，各有矩形，避免整组平移"),
]}

def collect(g):
    """POSITION bounds are local to one primitive. craft emits identity nodes."""
    nodes = g["nodes"]
    if (len(nodes) != len(g["meshes"]) or
        sorted(n.get("mesh", -1) for n in nodes) != list(range(len(nodes))) or
        any(set(n) & {"matrix","translation","rotation","scale","children"} for n in nodes)):
        raise ValueError("当前索引只支持 craft.py 生成的一层、无变换、单实例网格")
    rows = {}
    for node in nodes:
        mesh = g["meshes"][node["mesh"]]
        name = mesh["name"]
        if name in rows or name != node["name"]:
            raise ValueError("节点名与网格名需要一一对应")
        materials = []
        low, high = [], []
        triangles = 0
        for p in mesh["primitives"]:
            if p.get("mode", 4) != 4:
                raise ValueError("需按新图元模式更新统计")
            acc = g["accessors"][p["attributes"]["POSITION"]]
            count = g["accessors"][p["indices"]]["count"] if "indices" in p else acc["count"]
            if count % 3:
                raise ValueError("三角形索引长度有误")
            triangles += count // 3
            a, b = acc["min"], acc["max"]
            low.append((a[0], -b[2], a[1]))
            high.append((b[0], -a[2], b[1]))
            materials.append(g["materials"][p["material"]]["name"])
        rows[name] = (node["mesh"], triangles, tuple(map(min, zip(*low))),
                      tuple(map(max, zip(*high))), list(dict.fromkeys(materials)))
    keys = [row[0] for zone in INDEX.values() for row in zone]
    if len(set(keys)) != len(keys) or set(keys) != set(rows):
        raise ValueError("请先更新 INDEX 分组说明 " + str(set(keys) ^ set(rows)))
    return rows


def entries():
    result = {}
    for zone in INDEX.values():
        for _, _, calls, _ in zone:
            for call in calls.split():
                module, func = call.split(".")
                path = "src/" + module + ".py"
                lines = (ROOT/path).read_text(encoding="utf-8").splitlines()
                number = next(i for i,s in enumerate(lines,1) if re.match(r"def "+func+r"\(", s))
                result[call] = "[" + call + "](../" + path + "#L" + str(number) + ")"
    return result


def xyz(values):
    return "(" + ", ".join(format(t, ".3f") if abs(t) >= .0005 else "0.000" for t in values) + ")"


def main():
    g = json.loads(MODEL.read_text(encoding="utf-8"))
    rows, links = collect(g), entries()
    total = sum(r[1] for r in rows.values())
    by_material = defaultdict(list)
    for name, row in rows.items():
        for material in row[4]:
            by_material[material].append(name)
    count = lambda k: len(json.loads((ROOT / "game" / (k+".json")).read_text(encoding="utf-8")))
    md = [f"""# 皇朝录像厅 · 模型索引

**{len(rows)} 个网格　{total:,} 个三角面　{len(by_material)} 种材质**  
[可编辑工程](../blender/皇朝录像厅.blend)　·　[网格清单 CSV](网格清单.csv)　·　[上下层平面](上下层平面.svg)　·　[实时模型](../game/models/hall.gltf)

## 从要改的东西找起

1. 在本页搜索道具名，复制同一行的英文网格名，在 Blender 的大纲视图中搜索。选中对象后按小键盘句点键聚焦，也可以在“视图”菜单里找 Frame Selected。对象自定义属性 `生成组名` 记录了导入时的名称。
2. 同一组内通常有多件道具。以售票柜上的登记簿为例，选中 `vshop_counter` 后进入编辑模式，取消全选，在材质槽中选择 `vshop_ledger` 对应的面即可定位纸页。要挪整本簿子，还要选中封底、纸叠和笔。可在正交侧视和顶视下开启 X-Ray 穿透选择并框选，再用“按选择分离”拆出对象。
3. 本工程导入时保留了拆分顶点。按相连关系选取有时只能选到一个面。需要复现整件移动时，直接改 [vshop.top_goods](../src/vshop.py) 里的 `notebook(1.609, 1.746, z)` 调用最稳妥。只移动柜面小件通常可沿用柜体碰撞。
4. 若要换带脊，先区分售票处货架和放映厅后墙带柜。两处共用 [vshop_art.py](../src/vshop_art.py) 生成的图集。单改后墙某层的排列可去 [tapelib.cases](../src/tapelib.py) 找 `cabinet` 和 `level`。局部改色前先复制共享材质，避免整厅同色物件一起改变。

### 坐标与尺寸

从街门向放映厅走是 **+Y**，朝这个方向时右手是 **+X**，高度为 **+Z**，单位米。一层地面为 0，二层为 3.40。`loft.py` 的家具高度相对二层地面填写，`P()` 加上楼高。`used.py` 的 `Local` 原点用米，局部细节用毫米。

下表按 Blender 收藏分区。包围盒给出静止网格的最小角和最大角，按 XYZ 排列，取到毫米。CSV 保留原始精度和逐组材质名称。跨楼层、同组多件、门扇转动都可能让包围盒和实际占地差很多。**碰撞矩形单独登记。**

"""]
    table = []
    for zone, objects in INDEX.items():
        subtotal = sum(rows[o[0]][1] for o in objects)
        md.append(f"## {zone}\n\n{len(objects)} 组，共 {subtotal:,} 个三角面。\n\n")
        md.append("|网格与内容|三角面 / 材质数|最小角 → 最大角（米）|建模入口与联动|\n|---|---:|---|---|\n")
        for name, detail, calls, note in objects:
            idx, tri, lo, hi, mats = rows[name]
            entry = " · ".join(links[c] for c in calls.split())
            md.append(f"|`{name}`<br>{detail}|{tri:,} / {len(mats)}|{xyz(lo)}<br>→ {xyz(hi)}|{entry}<br>{note}|\n")
            table.append([idx,name,zone,detail,tri,len(mats),*lo,*hi," / ".join(mats),calls,note])
        md.append("\n")
    md.append(f"""## 枢轴与交互

Godot 使用 `(X, Z, −Y)`。以下表格已换回建模坐标，门轴沿竖直方向，表中的 Z 取轴线上的地面点。[lighting.gd](../game/lighting.gd) 的 `setup()` 按网格名登记初始变换和枢轴，`update()` 每帧调用 `pivot()`。改变 Blender 对象原点不会自动更新这些值。

|活动网格|建模空间枢轴（米）|运动|
|---|---|---|
|`Door0` / `Door1`|(3.032, 5.420, 0) / (4.508, 5.420, 0)|内门宽度每扇 0.738，向 +Y 开|
|`DoorFront0` / `DoorFront1`|(2.920, −0.035, 0) / (4.560, −0.035, 0)|街门宽度每扇 0.820，向 −Y 开|
|`Blades9` / `Blades12`|(3.771, 8.830, 3.200) / (3.771, 11.893, 3.200)|各绕竖轴旋转，每秒 2.4 弧度|

- **移门**时同步修改 [main.gd](../game/main.gd) 的 `door_gap()` 中心和半宽，核对 `allowed()` 的横向检测区、`swing()` 的扫掠范围与声音位置、`target()` 的交互点。门扇从关到全开为 90°，开合全程都要留出站位。
- **移动售票柜、带柜、电视或收音机**后更新 `target()`。主电视和收音机的定点音源在 [sound.gd](../game/sound.gd) 的 `setup()`。灯光与遮挡体分别在 `lighting.setup()` 和 `sections()`。改组名时还要查 `sections()` 和 `zones()` 的分层显隐。
- **移动显像管**时检查 `CRTimage`、[实时画面](../game/film.gdshader) 和 [离线画面](../src/scene.py) 的绑定。小电视的 `CRTsmall` 是另一种材质。

## 碰撞与回写

- [一层](../game/hall_data.json) 有 {count('hall_data')} 个矩形，[二层](../game/upper.json) 有 {count('upper')} 个。每项来自 `block(中心 X, 中心 Y, 全宽, 全深)`，玩家半径 0.205 米。柜台和租带架的矩形在 [hall.bounds](../src/hall.py)，楼上家具在 [loft.py](../src/loft.py)，上层固定隔墙在 `hall.main()`。
- 移动长凳时保持一层碰撞数组的前八项对应长凳，`toggle_seat()` 按这一顺序找座位。凳高或朝向改变还需校准坐姿眼高、偏移和朝向。
- 楼梯使用单独的通行带，X 为 6.47 至 7.64，Y 为 0.815 至 6.04。19 级踏步共升高 3.40 米。改梯段需同时检查 `layer_at()`、`allowed()`、`eye()`、上下层开口及 [导览路线](../game/tour.json)。
- 在工程副本中修改生成源。改图案后先运行 `bash src/build.sh art`，模型变动后运行 `bash src/build.sh model`，重建网格、两层碰撞、地面接触阴影并导入 Godot。再检查 [机位](../game/views.json) 和交互。按需用 `bash src/build.sh pack` 更新应用。
- Blender 手工改动只保留在自己保存的工程里。请另存副本，`bash src/build.sh blender` 会从 glTF 重建同名工程。地面阴影由 [groundlight.py](../src/groundlight.py) 从生成源网格计算，手动替换网格后应检查残留旧影。

## 统计依据

数据来自 [hall.gltf](../game/models/hall.gltf) 的网格、图元和访问器。各组按三角形索引数除以三累加，材质按名称去重。先把每个 POSITION 的上下界从 glTF 的 `(x, y, z)` 换回 `(x, −z, y)`，再取并集。统计覆盖模型本身，运行时灯光、浮尘与界面另计。

在录像厅工程根目录运行 `python3 src/catalog.py` 可刷新本页和 CSV。若改变分组、轴心或碰撞规则，请同步维护 [catalog.py](../src/catalog.py) 中的人工说明。
""")
    with (QA/"网格清单.csv").open("w",encoding="utf-8-sig",newline="") as fp:
        writer=csv.writer(fp)
        writer.writerow(["glTF网格序号_从0开始","网格名","Blender收藏分区","道具内容","三角面","材质数",
                         "最小X_米","最小Y_米","最小Z_米","最大X_米","最大Y_米","最大Z_米",
                         "材质名","建模函数","编辑联动"])
        writer.writerows(sorted(table))
    (QA/"模型索引.md").write_text("".join(md),encoding="utf-8")
    print(len(rows),"meshes",total,"triangles",len(by_material),"materials")

if __name__=="__main__":
    main()
