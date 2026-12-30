import json,statistics,hashlib
from pathlib import Path
out=Path('out')
def read(key):return json.loads((out/(key+'.json')).read_text(encoding='utf8'))
def show(v):return ', '.join(f'{x:.3f}' for x in v)
ids=['S04-C18-P3','S05-C07-P1']
m,b=[read(i+'.memory') for i in ids]
assert hashlib.sha256(Path('../../_tools/c3_wm/ep01_previs_data.py').read_bytes()).hexdigest()==read('inputs')['sha256']['_ledger/_tools/c3_wm/ep01_previs_data.py']
def row(sid):
    d=read(sid)
    a=read(sid+'.memory')
    n=len(d['frames'])
    assert n==dict(zip(ids,[24,96]))[sid] and a['peak_working_set_MiB']>0
    return f"|{sid}|{n}|{a['wall_s']:.2f}|{a['wall_s']/n:.3f}|{a['first_s']:.2f}|{a['steady_s']:.3f}（{show(a['steady_range'])}）|{a['peak_working_set_MiB']:.0f}|"+'、'.join(k[4:6] for k,v in d['frustum_objects'].items() if v)+'|'
def tab(x):
    return f"|{x['name']}|{x['lens']}|{show(x['cam'])}|{x['aim']:.3f}|{x['gap']:.3f}|{show(x['bbox_uv'])}|{x['width']:.1%}|{x['above_table_m']:.3f}|{x['visible_height_px']}|"
rows=read('candidates')['rows']
t,u=m['steady_s'],b['steady_s']
outside=1168*t+1156*u+1240*(t+u)/2
cold=20*(32.85-48*.365)+852*.365+outside+25*(m['wall_s']-24*t)+21*(b['wall_s']-96*u)+21*((m['wall_s']-24*t)+(b['wall_s']-96*u))/2
link='codex_routeA_p3_pilot_20261230/out/'
report=f"""---
approved_by: null
credits: 0
---

# 路线 A · P3a 白模 v3 试点

## 8 fps 单机实测

|镜号|帧|墙钟 s|墙钟/帧 s|首帧 s|稳态均值（最小、最大）s|峰值 MiB|保留单元|
|---|---:|---:|---:|---:|---|---:|---|
|S01-C01-P1|48|32.85|0.684|沿用未另取|0.31–0.42 范围|1172|INT_04|
{row(ids[0])}
{row(ids[1])}

S01 沿用上一轮。外景按固定相机六平面与物体包围盒相交保守筛选，对视锥外物体和无交集单元设置 hide_render=True。保留被遮挡但可能入锥的物体。Workbench 关闭 cavity、高光和抗锯齿（5.2.2 使用 OFF，NONE 无效）。墙钟含 Blender 启动、载入、裁剪、人偶导入、PNG 写出及退出。峰值为 Blender 进程峰值工作集。稳态为第 2 帧至末帧，含姿态、投影及写盘。含编码总计分别为 {m['with_encode_s']:.2f}、{b['with_encode_s']:.2f} s。S04 首帧原值 25.2 s。

[外景首尾核对]({link}check.png) · [S04 视频]({link}{ids[0]}.mp4) · [S05 视频]({link}{ids[1]}.mp4)。同目录镜号 .json 含逐帧耗时与投影，.memory.json 含峰值，.opt.log 为复测日志。原日志与原试帧保留。

## 4416 帧预算

S01 室内 852 帧，稳态 {852*.31/60:.1f}–{852*.42/60:.1f} 分钟。室外 3564 帧约 {outside/60:.1f} 分钟，其中 S04 的 1168 帧和 S05 的 1156 帧各用本镜稳态，未测的 S02、S03 共 1240 帧按两镜均值估。合计稳态 {(outside+852*.31)/60:.1f}–{(outside+852*.42)/60:.1f} 分钟。若 87 段逐段冷启，按各样本墙钟减稳态成本估每段固定开销，室内用区间中点，约 {cold/60:.1f} 分钟，不含编码。全 4416 帧若均按室内稳态为 22.8–30.9 分钟，均按外景双镜均值为 {4416*(t+u)/120:.1f} 分钟。不同资产、运动机位和机器负载会改变耗时。

## 构图与站位

既有闸门三镜六端点共 5 项 REVIEW、0 FAIL。S01 首尾 c4 顶部留白 0.343。S04 首尾 c1 主体横坐标 0.23、−0.02，尾 c2 左留白 −8.3%（要求 ≥25%）。S05 无复核项。全片既有统计 FAIL 8、REVIEW 39。

S04 按预演，崔莺莺在前、红娘在后。首帧水平距机 3.42、4.02 m。实测末帧人偶横向范围分别为 −0.072～0.042、−0.197～−0.092，莺莺仅余画左一角，红娘已出画。请总控确认出画节奏。未调整机位、锚点或站位。

## S01 首帧比例候选

|组|mm|相机 xyz m|目标 z m|座案差 m|bbox_uv|占宽|超案高度 m|露出高 px|
|---|---:|---|---:|---:|---|---:|---:|---:|
{chr(10).join(map(tab,rows))}

[候选对照图]({link}S01_candidates.png)。沿用 1.62 m 人偶、座顶 0.744 m 和坐姿，内存中同步抬案与盏，目标 xy 固定 (0, 3.17)。bbox_uv 为变形后全身顶点投影，左上为原点，未截断或扣遮挡。超案高度取最高点减案面，实际露出高度由同机位显示与隐藏人偶的像素差纵向跨度测得（{rows[0]['resolution'][0]}×{rows[0]['resolution'][1]}）。原案面 0.960 m，差 0.216 m，占宽 13.5%。

RECOMMEND

## 性能建议

外景未达到稳态 ≤1 s/帧。建议下轮只在临时显示层将远景屋瓦、花木、门饰换成低面轮廓，合并同材质静态物体。保留近景门墙、地面、柱体和人物遮挡边缘。固定机位可另测静态背景与深度缓存，首尾遮挡逐像素复核后再推广。

仅本地试算。数据脚本 SHA-256 前缀 00b64faef7d6 已复核。未保存场景或回写上游，候选待总控裁定。
"""
Path('../CODEX_路线A_P3_白模v3试点_回报_v1.md').write_text(report.replace('RECOMMEND',__import__('sys').argv[1]),encoding='utf8')
print(report.split('## 4416')[1].split('## 构图')[0])
