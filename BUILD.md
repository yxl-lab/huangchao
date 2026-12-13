# 皇朝录像厅　｜　桦林，一九九七

**独立室内样板，Apple Silicon 版**　·　[1.0.2 验证](qa/release/README.md)　·　[官网](https://yxl-lab.github.io/huangchao/)　·　[连续实机录像](qa/皇朝录像厅_实机漫游.mp4)　·　[考据](research/录像厅考据.md)　·　[1.0.1 存档](qa/迭代与验收.md)

### 第一次来

将 [发行包](https://github.com/yxl-lab/huangchao/releases/latest/download/Huangchao-macOS-arm64.zip) 解压，在 Finder 双击 Huangchao.app。启动时会准备材质和着色器，请等标题画面结束。无需账号、网络、Godot 或 Blender。应用退出后不保存进度，重新进来仍站在最后一排附近。

[审片页](qa/皇朝录像厅·审片.html)包含十四个站姿机位和一个坐姿画面。“两层平面”可按图上位置调出实机图，“连续漫游”可选地点跳转，红点会与录像同步。

先在过道边按一次空格，坐下后按 **L**。等电视的冷光亮起来，再回头看门上的海报。按空格起身，向门走近，稍微退开门扇的转动范围，按 **E** 开门。经过玻璃柜台，走到正门内侧的台阶前，顺着扶手上楼。走到窗前打开收音机，再下楼听声音怎么变。随时可以按 **T** 让镜头自己走完这一圈。

| 操作 | 效果 |
|---|---|
| 鼠标、WASD 或方向键、Shift | 转头、移动、快走。方向键左右为横移。 |
| E、回车或鼠标左键 | 走到物品约 2 米内并看向它，操作两处双扇门、电视、柜旁开关、楼上收音机，或查看票价。 |
| 空格 | 长凳附近坐下，再按或移动起身。红色折椅为陈设。 |
| L | 切换开场灯与观影灯。 |
| T、R | 开始或停止自动漫游，回到放映厅。走动或转头也可以接管。 |
| Esc | 暂停与继续，跳到六处起点，调转头速度、视场、音量、画质、步行起伏和全屏，或退出。切换到其他应用会暂停。 |

默认高画质以 1920 × 1080 渲染。若机器负载较高，按 Esc 点击「高画质」切换至「流畅」。流畅档保留原模型，3D 线性尺寸缩至 71.3%，关闭部分动态阴影、屏幕空间环境遮蔽和辉光。要看桌面小字，可调小垂直视角。

本机实测 macOS 15.7.3、Apple M1、16 GiB。应用只含 arm64，最低系统声明为 13，未逐版验证。使用本地 ad hoc 签名，未做开发者公证。跨机器传输后系统可能询问来源。从发布页一并下载 APP-SHA256.txt 后，可在下载目录执行 `shasum -a 256 -c APP-SHA256.txt` 与 `codesign --verify --deep --strict Huangchao.app`。仅在信任来源且校验通过时使用系统对单个应用的打开选项。无需关闭系统安全防护。

### 这栋楼的依据

[公开画面与访谈](research/录像厅考据.md)支持一间平地放映厅、两端陈设和门脸。取景地原有泳池。这里用约 8 × 14.5 米的房子容纳放映、售票、租带和茶水，保留后半部的高顶。前厅上方是走廊和住处，沿 19 级楼梯步行到达。二层、楼梯走向、前厅尺度与连接都是推演，未确认第三层。平面图标的是本项目模型尺寸。

录像厅设为秋日下午正在营业。这个营业状态、节目时间、带名、两元票价和楼上物件位置都是创作选择。门廊和窗外只延伸到支撑室内视线所需的位置。泳池、厕所、街区和走廊尽头的门没有开放。无剧中演员或剧情复演。电视上的《潮声》、海报、响声由本项目制作。研究链接、模型素材和程序许可分别见[时代背景](research/时代背景.md)、[来源](licenses/出处.md)与[资产清单](licenses/assets.csv)。

### 编辑和重建

- [从道具名查找模型](qa/模型索引.md)。逐组列出包围盒、材质、建模入口、旋转轴和碰撞关联，也可筛选[网格清单](qa/网格清单.csv)。
- [Blender 工程](blender/皇朝录像厅.blend)含打包贴图、分组网格、灯具和 14 台相机。使用 Blender 5.3.1 打开，切换相机检查构图，F12 检查参考光照。网格按功能分组，进入编辑模式可按材质或透视框选定位零件。部分面按硬边拆分了顶点。离线显示器使用独立静帧。
- [Godot 源工程](game/project.godot)使用 4.5.1。双击「打开工程.command」，F5 运行主场景。场景加载逻辑位于 game/main.gd，启动时才实例化 game/models/hall.gltf。在文件系统面板打开该 glTF 可查看模型。也可直接双击「源码漫游.command」运行。
- [几何生成](src/hall.py)采用米制、Z 向上，转入 Godot 使用 X、Z、−Y。src/craft.py 写 glTF，vshop、loft、patina、tapelib、used 分别管前厅、卧室、旧痕、片库和桌面道具。src/groundlight.py 写接地阴影。改道具时一并调整对应阻挡范围。game/views.json 为相机，tour.json 为路线，game/lighting.gd 和 sound.gd 管实时灯光与声场。
- 工程的共同源是生成脚本和 glTF。Blender 可独立编辑，改动不会自动回传实时工程。手修请另存副本，导回时保留节点名、原点、材质名、坐标和各门扇的独立网格，并更新碰撞数据。重新执行生成脚本会覆盖对应产物。

### 从源码制作发行包

推荐使用 [main 分支](https://github.com/yxl-lab/huangchao/archive/refs/heads/main.zip)。本分支已关闭编辑器并行资源导入，防止首次同时导入两个字体时发生崩溃。使用 GitHub 自动生成的 v1.0.2 标签快照时，在首次打开前把下面两行加入 game/project.godot 末尾。

```ini
[editor]
import/use_multiple_threads=false
```

常规开发只需 Godot 4.5.1。用编辑器导入 game/project.godot，等待导入完成即可按 F5。macOS 打包还要有 lipo、codesign、unzip 和匹配的模板。命令行工具、编辑器与导出模板不会自动安装。

GitHub 发行页自动提供源码压缩包，不含已签名应用、编辑器、缓存和商业剧集画面。已带导入用全部模型与贴图，可以从导入步骤开始。在独立目录下可放在本级 tools，也可指定 GD、TEMPLATE、PY、BL、FF 的完整路径。工具来源为 [Godot 4.5.1 官方发布](https://github.com/godotengine/godot/releases/tag/4.5.1-stable)。使用 macOS universal 编辑器和同版导出包内 templates/macos.zip。核验文件见 tools。导出只使用发行版 arm64 部分。

在仓库根目录打开 Bash，推荐 Python 3.12。制作印刷物另需 macOS 宋体、黑体和 iconutil。源 PNG、已有 WAV、金属和木材等纹理请保留。工具脚本不会联网下载素材。

```bash
source env.sh
"$PY" -m pip install -r src/requirements.txt  # 仅在独立虚拟环境缺库时
mkdir -p tmp qa dist
bash src/import.sh                       # 从附带的 glTF 导入
bash src/build.sh pack                   # 生成并本地签名
bash src/archive.sh                      # 打包、解压、验证签名及内容
```

如需从生成脚本重做，可在副本运行以下命令。仅重新打包可省略第一、二、四步。离线参考渲染不进入实时程序。

```bash
bash src/build.sh art
bash src/build.sh model
bash src/build.sh pack
bash src/build.sh blender hall reverse loft
"$PY" src/floorplan.py
"$PY" src/catalog.py
"$PY" src/ledger.py
"$PY" qa/check_path.py
```

### 复验

将应用放到仓库的 dist 目录后，「实机复测.command」以新名称记录高画质、流畅两轮数据。历史实测及算法见[验收记录](qa/迭代与验收.md)。完整制作复验应在副本运行，下面的命令会替换同名测试输出。实录需 FFmpeg，压测用 macOS 自带的 sandbox-exec 阻止被测进程向外连接 IP，热状态采样需 swiftc。

```bash
source env.sh
bash src/accept.sh
"$PY" src/diagnostics.py
"$PY" src/trace.py
bash src/angles.sh
bash src/inputs.sh
"$PY" src/ledger.py --check
"$PY" src/source_archive.py
```

[计划](PLAN.md)　·　[当前状态](STATUS.md)　·　[制作选择](DECISIONS.md)　·　[分次修订](qa/iteration_log.md)

1.0.1 的历史验收和 1.0.2 的发布验证分别保留在 qa 根目录和 qa/release 目录。v100 为隔墙修正前的数据。查看审片页只需要浏览器，自动检查页面功能另需 Node、Playwright 和 Chrome。
