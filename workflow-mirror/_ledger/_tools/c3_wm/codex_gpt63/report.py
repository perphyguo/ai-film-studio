from assemble_ep01 import *
from collections import Counter
from datetime import datetime
a=json.loads(read(out/'audit.json'))
assert len(a['videos'])==93
assert len(list(out.rglob('*.mp4')))==93
assert len(list(out.glob('*.jpg')))==4
times=[list(map(float,read(out/(s+'.time')).split())) for s in scenes]
t0=(out/'S01.log').stat().st_ctime
t1=times[-1][-1]
def stamp(t):return datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M:%S')
def entry(f,rel):return f'{sha(f)}  {f.stat().st_size}  {f.relative_to(rel).as_posix()}'
files=sorted(out.glob('*.mp4'))+sorted(out.glob('*.jpg'))+[out/'_shots_codex.json',out/'audit.json']
more=sorted((out/'clips').glob('*.mp4'))+sorted((out/'_frames').glob('*.png'))
idx=out/'SHA256.txt'
if not idx.exists():put(idx,'\n'.join(entry(f,root) for f in files+more+sorted(here.glob('*.py'))+sorted(out.glob('*.png'))+[here/'review.txt']))
files.append(idx)
def names(items):return '、'.join(items)
def items(seq):return '\n'.join(entry(f,out) for f in seq)
def classify(s):
    lines=[line for line in docs['D3'].splitlines() if s in line and line.startswith('|')]
    if any('机位续' in l or '同机位' in l for l in lines):return '是，D3 同机位续'
    if s=='S01-C08-P1':return '同一手盏特写锚点，C08 为动作镜，非明示 OS 续'
    return '未找到明确同机位续标记，需复核'
pairs='\n'.join(f'| {x} → {y} | {m:.5f} | {classify(y)} |' for m,x,y in a['mae'])
details='\n'.join(f'| {s} | {sum(x["frames"] for x in shots if x["scene"]==s)} | {v-u:.2f} |' for s,(u,v) in zip(scenes,times))
review=read(here/'review.txt')
report=f"""model: gpt-6.3-astra (GPT-6.3-Astra)
codex_cli: 0.179.0
workdir: {root}
source_of_truth_sha256: {sha(here.parent/'ep01_previs_data.py')}
script_sha256: {sha(here/'render_ep01.py')}
output_dir: {out.relative_to(root).as_posix()}/
approved_by: null
generation_credits: 0

# EP01 白模动画独立复现 v1 ｜结构草稿

模型与 CLI 按任务包及本次执行日志 v2 头部记录。0 生图／0 视频生成 API／0 API 积分。只供运动、尺度、站位、动作节奏与遮挡对照，不进首尾帧，未作审批。

## 执行与复现

直接导入 DATA.SEGMENTS，先累加每段帧数再筛场。每段新建 QuatActor，原生动作按 30 fps 采样，段后隐藏。仅循环曲线，不叠骨骼偏角。两段缓推按平滑起止插值，回眸按四个 wm yaw 键转为代理角。横移按每帧 0.01875 m 采样右开时间区间。与 B0 §7.7 记载的原版不同，S02 也在本次脚本中从几何体重建并逐帧出图。S01、S04、S05 只读加载 T4/T6，隐藏旧人偶。STUDIO / MATERIAL，FXAA，36 mm 水平传感器。镜头结构不模拟成片光色、唱词、口型或微表情。

实际 PowerShell 命令如下，省略日志重定向。最初单跑 S01，续跑 S01 至 S02 后因脚本 BOM 中断，修正后从 S02 再起。编码进程在 S01 续跑时启动，按各场完成标记依次工作。复现须用空产物路径，渲染会跳过已有帧。

~~~powershell
$s = '_ledger/_tools/c3_wm/codex_gpt63'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:TEMP=(Resolve-Path '{out.relative_to(root).as_posix()}').Path
$env:TMP=$env:TEMP
foreach ($scene in 'S01','S02','S03','S04','S05') {{
  & 'D:/Blender Foundation/Blender 5.2/blender.exe' -b --factory-startup -t 4 --python-exit-code 1 -P "$s/render_ep01.py" -- $scene
}}
py -3.12 -B "$s/assemble_ep01.py" check
py -3.12 -B "$s/assemble_ep01.py"
py -3.12 -B "$s/projection.py"
py -3.12 -B "$s/report.py"
~~~

可用物理内存初查不足 0.5 GiB，Blender 5.2.2 单进程串行分场，4 线程。ffmpeg libx264 3 线程，CRF 20，yuv420p。首轮日志创建至最后一帧完成 {stamp(t0)} — {stamp(t1)}，墙钟 {t1-t0:.1f} 秒，含故障和重启间隔。下表为各场最终运行脚本计时，S01 单列续渲时间，首轮 48 帧另耗 44.65 秒。

| 场 | 帧 | 秒 |
|---|---:|---:|
{details}

S01 首镜采用 NLA 循环。第二镜解除动作时 Blender 在 generic_assign_action 崩溃，保留 1–48 帧，改用原绑定的 CYCLES 修饰器，从 49 帧续渲。S02 首次读取 street.py 时遇 UTF-8 BOM，清除自写脚本的 BOM 后重跑。故障日志留在产物目录。

## 核查

- D2、D3 逐个检索 87/87 编号。B3、B4 按场交叉查轴线和摄影。摄影总表命中 87/87。_shots.json 逐项比对帧区间、机位、目标、终值、焦段、运动、人物及动作。输出 JSON 重新读取后与 DATA 全字段断言 87/87。JSON 记录的是源指令，实际特例见下文。渲染代码另断言镜头位置、光轴、焦段和绑定动作。
- 4416/4416 张 PNG 逐张完整解码，640×360，缺帧 0。ffprobe 全片 {a['videos'][-1][1]} 帧，{a['videos'][-1][2]} 秒，8 fps。全片另以 ffprobe -count_frames 解码计数 4416。93/93 条 H.264 视频帧数、时长、分辨率、像素格式及帧率与预期相符。运镜 {dict(Counter(x['move'] for x in shots))}。
- 逐帧 RGB 完全静止的段为 {names(a['static']) or '无'}。静止画面仍按规定逐帧渲染。
- 请求提到 86 段原生动作，实际为 86 个库动作、77 段有人，选用 6 种主动作。无人物列表为 {names(x['id'] for x in shots if not x['actors'])}。按清单用手部代理、桥景及寺院空镜，不补人。
- S02 人马段 {names(x['id'] for x in shots if x['scene']=='S02' and x['actors'])} 的 p0/p1 为占位，按 DATA.S02_V3 的 X 区间从 15.0 非增至 1.5。原 yaw 经 qyaw 为 +90°，依 B0 §7.3 统一用 −90°。马体长 1.35 m，鞍顶 1.52 m，头顶 1.94 m，腿轴局部 0.52 m，蹄底基准 0.69 m。C07 前 3 秒停住，琴童由独立 Idle 切至 Walk，张生按 DATA 持续 Driving。原生坐姿有腿部与马体相交风险。
- S01-C07-P1/P2 手盏无调度位移（渲染像素有微差），C08-P1 两秒后移手。老夫人坐姿镜按原生动作双手放膝前，未贴盏。执花枝、点苔、勒缰等细节仅用动作库和站位示意，未绑定精细道具。

## 首尾目视与局限

{review}

## 相邻首帧差异

86 对按全画幅 RGB 绝对差平均值排序，范围 0–255，同分按时间顺序取前十。固定镜重复使用同一动作起相会产生零差，并不证明整段静止。

| 镜对 | MAE | D3 核对 |
|---|---:|---|
{pairs}

## 交付文件

下列依次为 SHA-256、字节数、相对路径。87 条 clips 和 4416 张 PNG 共 {sum(f.stat().st_size for f in more)} 字节，每项明细及脚本哈希见 SHA256.txt。

~~~
{items(files)}
~~~
"""
put(root/'_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_回报_v1.md',report)

