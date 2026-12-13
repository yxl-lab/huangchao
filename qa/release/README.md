# 皇朝录像厅 1.0.2 发行验证

2026 年 12 月 13 日，构建号 11。验证机器为 Apple M1、16 GiB、macOS 15.7.3，Godot 4.5.1，Metal Forward+。本目录记录公开版本的结果。上一级目录的 [1.0.1 验收](../迭代与验收.md)和 [1.0.0 的局部截图](../v100/)保留作比较。

## 菜单文字

同机重建 1.0.1 时，发行包资源摘要与[旧记录](../release.sha256)一致，但部分中文字在暂停菜单消失。1.0.2 随包嵌入两个 Noto 简体中文字体子集。下图为两次实测，点击图片可以放大查看。

| 1.0.1 本次复现 | 1.0.2 发布版 |
|:--|:--|
| ![按钮文字缺失](menu-old.png) | ![暂停菜单、按钮和设置值](menu.png) |

## 功能和画面

- [模拟输入](inputs.log)的 14 个断言全部通过。用无窗口引擎注入按键与鼠标事件，覆盖走动、打断导览、楼梯、正门碰撞、起身与画质切换。
- [打包版动作](actions.log)检查暂停、落座、灯光、门、收音机、电视、售票提示和复位。加速走完两圈，结束位置可通行。
- [14 个站立机位](render.log)均在合法区域，发布版按 1920 × 1080 [重新截帧](stills/)。引擎报告 Metal 不支持采样器 LOD bias，日志中保留该警告。
- [资产清单](../../licenses/assets.csv)共 152 项，已用 [ledger.py](../../src/ledger.py) 校验，详见[输出](ledger.log)。日志中的个人目录已替换成相对路径。

## 实时性能

使用应用的自动路线，在同一台日常使用的 Mac 上依次运行。最小化窗口、Dummy 音频驱动、禁止 IP 外连，内部视口 1920 × 1080。流畅档三维渲染线性比例为 0.713。按帧间隔总时长计算平均 FPS，最慢 1% 的帧取平均耗时后换算为 1% low。每次测试独立启动，含其他进程的资源竞争。这里没有进行前台手动游玩的帧率或外放音质测评。

| 档位与明细 | 时长 | 完整圈数 | 帧数 | 平均 FPS | 1% low | P95 帧耗时 |
|:--|--:|--:|--:|--:|--:|--:|
| [高画质初测](public.csv) · [日志](public.log) | 95.13 s | 0 | 847 | 8.90 | 2.21 | 207.72 ms |
| [高画质复测](release_high.csv) · [日志](release_high.log) | 123.02 s | 1 | 1,202 | 9.77 | 2.30 | 201.64 ms |
| [流畅](release_fast.csv) · [日志](release_fast.log) | 119.01 s | 1 | 2,892 | 24.30 | 5.62 | 85.10 ms |

高画质初测在第 29 号路点附近结束，延长测量后两个档位都返回了起点。两档均未达到先前设定的目标。M1 上建议先将画质切换到流畅。早期版本的长测数据与本次差距较大，未控制系统负载等变量，无法把差异归因于某一项改动。

在仓库根目录复算已有数据可运行下面的命令。

```sh
python3 src/diagnostics.py release/public
python3 src/diagnostics.py release/release_high
python3 src/diagnostics.py release/release_fast
```

要自行采样，将解压后的应用放至 dist 目录，分别执行 `bash src/probe.sh local_high 123` 和 `bash src/probe.sh local_fast 119 fast`。用上面的脚本传入 local_high 或 local_fast 复算。脚本需要 macOS 的命令行工具。

## 分发

[发行包](https://github.com/yxl-lab/huangchao/releases/tag/v1.0.2)使用本地 ad hoc 签名，未经 Apple 公证。已通过 ZIP 完整性、解压后签名和资源文件比对。下载后按 [BUILD.md](../../BUILD.md) 校验 [ZIP 的 SHA-256](APP-SHA256.txt)。包中 Huangchao.pck 的 SHA-256 为 `d9b637ae6771c8c1b6e6db927348b191518d021f11cb311e71c37116b4bc2a6f`。

## 全新源码副本的导入验证

在没有 Godot 缓存的独立克隆上，Godot 4.5.1 第一次并行导入两个动态字体时曾在 ResourceImporterDynamicFont 崩溃。主分支已将 `game/project.godot` 的 `editor/import/use_multiple_threads` 设为 false。用空缓存重新导入后，资源校验、14 项模拟输入、导出、签名和打包版两圈动作测试均通过。

这是编辑器导入设置的修正。与 v1.0.2 发行包对照，重建的 PCK 共 201 个条目，200 个内容摘要匹配，差异仅在记录设置的 project.binary。已下载的 Mac 应用不需要此修改。使用旧标签源码时，可在首次导入前按 [构建说明](../../BUILD.md#从源码制作发行包)调整。
