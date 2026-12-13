<div align="center">

**LOST WORLDS　/　CASE 03　·　桦林，一九九七年秋**

# 皇朝录像厅

[**下载 macOS 版**](https://github.com/yxl-lab/huangchao/releases/latest/download/Huangchao-macOS-arm64.zip)　·　[**产品官网**](https://yxl-lab.github.io/huangchao/)　·　[**看 86 秒实机漫游**](https://yxl-lab.github.io/huangchao/#film)　·　[**拖动比较渲染**](https://yxl-lab.github.io/huangchao/#compare)

[![从最后一排望向瀑布画、显像管电视和两侧的橙色帘子](docs/media/hall.webp)](https://yxl-lab.github.io/huangchao/#film)

*Huangchao Video Hall · A walk through a neighborhood video hall in 1997. Built with Godot and Blender for Apple Silicon.*

</div>

晚场票两元，茶水免费。坐到过道边的木长凳上，按一下 **L**。日光灯暗下去，电视里的灯塔还在转。起身穿过贴满海报的双扇门，沿着十九级楼梯往上走，放映声渐远。窗前有一台可以打开的收音机。

《皇朝录像厅》是一款离线的第一人称漫游应用，灵感来自《漫长的季节》。两层空间连在一起，可以自由行走、坐下、开门和操作设备，也可以按 **T** 跟着导览走完全程。没有任务和时间限制。

## 在 Mac 上开始

1. 下载 [Huangchao-macOS-arm64.zip](https://github.com/yxl-lab/huangchao/releases/latest/download/Huangchao-macOS-arm64.zip)（约 212 MiB），解压后打开 **Huangchao.app**。运行需要 Apple Silicon 和 macOS 13 或更新版本，无需安装开发工具。已在 macOS 15.7.3、M1、16 GiB 上验证。
2. 第一次启动会准备材质和着色器。应用使用本地 ad hoc 签名，未经 Apple 公证，系统可能提示无法验证开发者。可在[发行页](https://github.com/yxl-lab/huangchao/releases/latest)下载校验文件，按[验证步骤](BUILD.md#第一次来)核对来源。请保留系统安全防护。
3. 从放映厅开始。默认使用高画质。**M1 建议先按 Esc，点击「高画质」切换为「流畅」**。菜单还能调整视角、转头速度、音量和全屏状态。

| 操作 | 在厅里可以做什么 |
|:--|:--|
| WASD 或方向键 · 鼠标 · Shift | 走动、环顾、快走 |
| E 或回车或鼠标左键 | 靠近并看向门、电视、开关、票价牌或收音机进行交互。开门时给门扇留出空间 |
| 空格 · L | 在长凳旁坐下或起身，切换观影灯光 |
| T · R | 开启或停止自动漫游，回到放映厅起点 |
| Esc | 暂停、选择六个起点、调整设置或退出 |

## 从门面到楼上

点击下图可查看 1.0.2 的全尺寸实机截图。也可以在[官网画廊](https://yxl-lab.github.io/huangchao/#rooms)切换视角，或打开[两层平面图](https://yxl-lab.github.io/huangchao/media/plan.svg)看每个机位的位置。

| 门面 · 报纸遮着半扇窗 | 售票 · 租借簿还摊在柜台上 |
|:--|:--|
| [![木门与手写招牌](docs/media/entrance.webp)](qa/release/stills/entrance.png) | [![两元票价牌与录像带](docs/media/tickets.webp)](qa/release/stills/tickets.png) |
| **放映厅 · 过道两边的长凳** | **回望厅门 · 暖壶、片架和海报** |
| [![长凳和红折椅](docs/media/benches.webp)](qa/release/stills/benches.png) | [![从电视方向回看厅门](docs/media/reverse.webp)](qa/release/stills/reverse.png) |
| **楼梯 · 旧海报和明线** | **窗前 · 磁带、收音机和闹钟** |
| [![通向二楼的楼梯](docs/media/stairs.webp)](qa/release/stills/stairs.png) | [![窗前的书桌](docs/media/radio.webp)](qa/release/stills/radio.png) |

## 同机位渲染对照

两套渲染共用场景几何和机位。左侧的 Cycles 使用路径追踪，右侧的 Godot 使用实时灯光、地面烘焙遮蔽和屏幕空间效果。观察帘子透光、电视下方的地砖和餐桌底下的阴影。两者的曝光、反射和间接光处理有差异。

| Blender · Cycles 离线参考 | Godot · Metal 实机 |
|:--|:--|
| [![放映厅离线光照](docs/media/cycles-hall.webp)](qa/cycles_hall.png) | [![放映厅实时光照](docs/media/hall.webp)](qa/Final_hall.png) |
| [![楼上离线渲染](docs/media/cycles-loft.webp)](qa/cycles_loft.png) | [![楼上实时渲染](docs/media/loft.webp)](qa/Final_loft.png) |

### 走近之后才看得见的改动

| 早期版本 | 修订后 |
|:--|:--|
| ![早期电视柜](docs/media/glass-early.webp) | ![电视柜面补充了开盒录像带、遥控器、胶圈和杯痕](docs/media/glass.webp) |
| ![灰墙遮住片架的一端](docs/media/before.webp) | ![缩短隔墙后露出完整的三层搁板](docs/media/after.webp) |

电视柜前加了开盒录像带、遥控器、橡皮筋和杯痕。第二组图来自一次随机机位检查。从片架斜后方看，楼梯隔墙穿过了搁板。把墙端收回 62 厘米后，原机位能看到完整的三层搁板和最底下的带盒。

[官网的六组交互对照](https://yxl-lab.github.io/huangchao/#compare) · [逐次修订](qa/iteration_log.md) · [全部机位原图](qa/release/stills/) · [原始实录说明](qa/recording.txt)

## 场景依据

从公开画面可以辨认门头、平地放映厅、蓝绿色墙裙、橙帘、木长凳、红折椅及电视背后的瀑布画。现有证据无法确认内部层数。这里把前厅上方设计成住处，楼梯、票价、片单和营业时间均为创作推演。可走范围限于录像厅、门廊与楼上住处。室外街区和泳池未开放。

电视里播放的《潮声》由着色器实时绘制，配乐、脚步和设备声由程序合成。项目独立制作，未获剧方背书，未随包分发剧集片段、剧照、演员形象或原声。

[剧照与取景地考据](research/录像厅考据.md) · [年代研究](research/时代背景.md) · [证据表](research/scene_evidence.csv) · [设计取舍](DECISIONS.md)

## 从源码运行和编辑

请使用 [main 分支源码](https://github.com/yxl-lab/huangchao/archive/refs/heads/main.zip)，其中已修正 Godot 首次并行导入中文字体可能引起的崩溃。

使用 **Godot 4.5.1** 导入 `game/project.godot`，等待资源导入后按 **F5**。仓库已带模型、贴图、音频和字体，无需先生成素材。主场景启动后才会实例化 glTF。在 Mac 上将 Godot.app 放进「应用程序」后，也可在终端运行以下命令。

```bash
git clone --depth 1 https://github.com/yxl-lab/huangchao.git
cd huangchao
bash 源码漫游.command
```

| 入口 | 内容 |
|:--|:--|
| [Godot 工程](game/) | [控制与交互](game/main.gd)、[灯光](game/lighting.gd)、[空间声音](game/sound.gd)、[机位](game/views.json)和[路线](game/tour.json) |
| [Blender 工程](blender/皇朝录像厅.blend) | 用 Blender 5.3.1 打开。含打包贴图、44 组网格、14 台相机和 29 盏灯。修改不会自动回写 Godot |
| [生成脚本](src/) · [美术原图](assets/signs/) | 米制几何、印刷物、道具、片库、遮蔽贴图与声音。可按[模型索引](qa/模型索引.md)定位零件 |
| [构建说明](BUILD.md) | 从源码生成模型、打包应用、复测和校验。重新生成会覆盖对应产物，请先另存手工编辑版本 |
| [官网源码](docs/) | 静态 HTML、CSS、JavaScript 和自托管媒体。通过 GitHub Pages 从 main 分支的 docs 目录部署 |
| [验收与审片](qa/) | 下载仓库后用浏览器打开 `qa/皇朝录像厅·审片.html`，可用平面图选机位和跳转录像 |

## 版本与已知限制

1.0.2 内置中文字体，修复部分 Mac 暂停菜单文字缺失的问题。[本版测试](qa/release/README.md)记录了全部 14 项输入检查、两圈动作测试与实机截图。M1 上自动漫游复测，高画质平均 **9.77 FPS**，流畅档 **24.30 FPS**。两档均有明显帧耗时波动。片盒重复、布料磨损、镜面与间接光仍有改善空间。

官网视频和渲染对比沿用 [1.0.1 拍摄记录](qa/迭代与验收.md)。录制规格为 720p、15 fps，保留游戏声音，视频帧率不能用来推断实际运行性能。[查看新版菜单前后对比](qa/release/README.md#菜单文字)。

## 许可与署名

原创代码和可授权的原创资产采用 [MIT 许可](LICENSE)。Poly Haven 贴图使用 CC0，Noto 字体子集使用 SIL OFL 1.1。Godot 和第三方组件保留各自声明。海报图集与瀑布画由 OpenAI ImageGen 生成，附可替换的 PNG 原图。研究引用与第三方作品的权利归各自权利人。

[逐项来源与许可](licenses/出处.md) · [152 项资产清单及 SHA-256](licenses/assets.csv) · [研究引用边界](research/rights.md)
