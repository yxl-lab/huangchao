"""Summarise both modes after the last release and capture are complete."""
import json,csv,math,re
from pathlib import Path
r=Path(__file__).resolve().parents[1]
qa=r/'qa'
new=json.loads((qa/'summary.json').read_text())
a=new['endurance']
b=new['smooth']
prev=json.loads((qa/'v100/summary.json').read_text())['endurance']
note=(qa/'recording.txt').read_text().strip()
slow=a['slow_frames'][0]
fps=[a['levels'][str(i)]['fps'] for i in range(3)]
first=a['first29'];early=new['art/before']
places=['首层','梯段','二层']
def thermal(m):
    t=m['thermal_states']
    if not t:return '未取到热状态样本'
    if list(t)==['0']:return f"热状态 {t['0']} 次采样均为 0"
    return '热状态原始值与次数 '+str(t)
def status(d):
    return '已达到' if d['pass'] else '未达到'
def row(name,m,f=lambda n:str(n)):
    return '| '+name+' | '+f(a[m])+' | '+f(b[m])+' |'
table='\n'.join([
    row('3D 尺寸倍率','scale',lambda x:f'{x:.3f}'),
    row('记录时长','elapsed_s',lambda x:f'{x:.2f} 秒'),
    row('渲染帧','frames',lambda x:f'{x:,}'),row('完整闭环','cycles'),
    row('平均帧率','fps',lambda x:f'{x:.2f}'),
    row('最慢 1% 帧折算帧率','low1',lambda x:f'{x:.2f}'),
    *[row(title,key,lambda x:f'{x:.2f} ms') for title,key in [('帧时中位数','median_ms'),('第 95 百分位','p95_ms'),('第 99 百分位','p99_ms'),('最长帧','max_ms')]],
    row('超过 100 ms 的帧数','over100'),row('平均每帧绘制调用','calls'),
    row('峰值内存占用','peak_MiB',lambda x:f'{x:,.2f} MiB'),row('最大常驻集','max_rss_MiB',lambda x:f'{x:,.2f} MiB')])
head=(r/'src/report_head.md').read_text()
if a['pass'] or b['pass']:head=head.replace('电影级写实和帧率两项未通过。','尚未达到电影级写实。帧率分档见下表。')
report=f'''## 三、性能

实测 Apple M1、16 GiB、macOS 15.7.3、Godot 4.5.1、Metal 3.2 Forward+。最小化启动，窗口请求 704 × 396，实际视口 1920 × 1080，音频驱动为 Dummy。两档均预热 45 帧，每次渲染结束以微秒时钟记录间隔。两轮合计强制补绘 {a['forced_draws']+b['forced_draws']} 帧。测试机非独占，系统中另有程序运行。前台交互、M4 实机及实体扬声器均未验证。

| 指标 | 高画质 | 流畅 |
|---|---:|---:|
{table}

高画质{status(a)}平均 30、低帧 24 的目标，流畅档{status(b)}平均 60 的目标。首层、楼梯、二层高画质平均分别为 {fps[0]:.2f}、{fps[1]:.2f}、{fps[2]:.2f} FPS。最慢一帧在第 {float(slow['elapsed_s']):.2f} 秒，{places[int(slow['level'])]}的 X = {slow['x']}，Y = {slow['y']} 米，正朝第 {int(slow['waypoint'])+1} 个路点移动或停留。高画质{thermal(a)}，流畅档{thermal(b)}。0 表示系统报告正常，不能换算为芯片温度。两档结束时程序仍在漫游，日志中未出现 BLOCKED。

早期引擎样板前约 29 秒的平均每帧绘制调用为 {early['calls']:,}，平均 {early['fps']:.2f} FPS。修改后发行版前约 29 秒为 {first['calls']} 次、{first['fps']:.2f} FPS。引擎构建和系统负载有差异。下轮优先检查前厅和放映厅的多材质细件、阴影及间接光，保留近看时的纹理与几何。

[上一个构建](v100/summary.json)也运行了 {prev['elapsed_s']:.2f} 秒，平均 {prev['fps']:.2f} FPS，1% low {prev['low1']:.2f} FPS。当时采样脚本在引擎退出后复制日志时遇到错误，补存日志并分开完成剩余测试。随后修正楼梯隔墙及自动检查的音频退出时序。上表仅列重新打包后的 1.0.1。Metal 警告采样器不支持 LOD 偏差，已保留在日志中。

[长测帧表](endurance.csv) · [引擎与系统日志](endurance.log) · [热状态](endurance_thermal.csv) · [流畅帧表](smooth.csv) · [统计数据](summary.json) · [分析脚本](../src/diagnostics.py)。平均帧率由总帧数除以记录秒数。1% low 取最慢的 1% 帧，数量向上取整，用 1000 除以其平均毫秒数。

## 四、录制与工程

{note}

[原始计时和位置](capture.csv)用于[审片页](皇朝录像厅·审片.html)的楼层指示、红点和地点跳转。录制使用发行应用，采集开销会降低帧率。镜头不切换，自动步速提高 24%，驻留时间不变。使用录音总线，不经过麦克风。录音按总长校时，个别脚步与画面可能存在局部偏移。自动路线经过前厅和两层，未走到门廊，正门进出另有输入检查。

[Blender 重开](readback.log)核对到 44 组网格、14 台相机、29 盏灯、291,726 个三角形，文件贴图均已内嵌。[资产表](../licenses/assets.csv)收录 150 条记录，含来源和摘要。相关几何与生成脚本参阅[模型索引](模型索引.md)。[独立目录复建](rebuild.log)对比导入模型二进制、glTF 和楼层碰撞表，随后另行打包并执行控制器检查。工具链由本机提供，未在全新系统上安装测试。

## 五、样板自评

这是方便复核的制作评分，不替代亲自体验。

| 项目 | 分数 | 依据与扣分 |
|---|---:|---|
| 剧集辨识 | 10 / 15 | 前后陈设和门脸有直接图片，二层和开间缺少确证 |
| 年代 | 7 / 10 | [物件依据](../research/录像厅考据.md)与节目年代分开处理，票价、封套、设备型号仍靠设计 |
| 写实 | 12 / 20 | [近景](Final_glass.png)与[离线光照](cycles_hall.png)能分辨多种材料，木漆重复、光影偏直白、反射不足 |
| 连续空间 | 13 / 15 | [路线](check_path.txt)连接两层。门外、走廊尽头为明确边界 |
| 生活与沉浸 | 10 / 15 | 间接声、饭桌和放映动态形成生活痕迹，缺人声活动、长时间变化和更细的织物 |
| 交互 | 13 / 15 | [操作补测](inputs.log)通过。折椅、柜内物件等没有逐件操作，未做前台真人长测 |
| 工程运行 | 7 / 10 | [本地签名验证](verify.log)和源码复建，性能见上表，目标 M4 未验证 |
| 合计 | **72 / 100** | **可用的室内样板，保留终验缺项** |
'''
(qa/'迭代与验收.md').write_text(head+report)
(r/'STATUS.md').write_text(f'''# 皇朝录像厅　·　2026 年 12 月 13 日

**可玩样板 1.0.1**。本轮独立存放在 video_hall，原有街区版保留。已完成两层连续空间、三维建模、实机画面修订、实时声画和本地打包。楼上属推演，未经原始图纸核实。未认定第三层。

- [实测](qa/迭代与验收.md)显示签名应用在本机运行 {a['elapsed_s']:.2f} 秒，走完 {a['cycles']} 圈，14 个站立机位及自动路线均可达。
- 高画质平均 {a['fps']:.2f} FPS，1% low {a['low1']:.2f}，{status(a)}基准。流畅档平均 {b['fps']:.2f} FPS，{status(b)}目标。M4、前台真人长时间操作和扬声器输出尚未验证。
- [可见缺陷](qa/iteration_log.md)集中在架上重复片盒、木漆与布料磨损、反射及间接光。暂不通过电影级写实终验。

[开始漫游](README.md)　·　[实机审片](qa/皇朝录像厅·审片.html)　·　[证据记录](research/录像厅考据.md)
''')
print('QA report written for',new['pack_sha256'][:16])
