from basis import *
from datetime import datetime
from verify import verify
dest=root/'_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_v2_回报_v1.md'
def stamp(t):return datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M:%S')
def names(items):return '、'.join(items) or '无'
def format_xyz(v):return '('+', '.join(f'{x:.2f}' for x in v)+')'
def intervals(pairs):return '、'.join(str(i) if i==j else f'{i}–{j}' for i,j in pairs)
a=json.loads(read(out/'audit.json'))
assert a['script_sha256']=={p.name:sha(p) for p in here.glob('*.py')}
structure=json.loads(read(out/'structure.json'))['scenes']
lines=[]
for scene,tests in structure.items():
    for test,rows in tests.items():
        for row in rows:
            note={'head_blocked':'头骨中心射线','torso_ray':'躯干估计点射线','surface_above_root_m':'表面高于根位'}[test]
            if 'delta' in row:note+=f" {row['delta']:.3f} m"
            lines.append(f"| {row['id']} | {row['char']} | {intervals(row['frames'])} | {row['mesh']} | {note} |")
times=a['timing']
start=(out/'S01.log').stat().st_ctime
last=times['S05']['end']
timings='\n'.join(f"| {s} | {t['shots']} | {groups[s][0]['start']}–{groups[s][-1]['end']} | {t['frames']} | {t['frames']/8:.3f} | {t['seconds']:.2f} |" for s,t in times.items())
anchors='\n'.join(f"| {n} | {format_xyz(x['cam'])} → {format_xyz(x['tgt'])} | {x['lens']} | {x['frames']} | {names(x['ids'])} |" for n,x in a['cameras'].items())
scripts='\n'.join(f"{h}  {name}" for name,h in a['script_sha256'].items())
moves=a['moves']
traces=a['actual_blender']
off='\n'.join(f"| {k} | {intervals(v)} |" for t in traces.values() for k,v in t['head_center_outside'].items())
errors={key:max(t['max_error'][key] for t in traces.values()) for key in traces['S01']['max_error']}
mae=a['s02_min_non_continuation']
comp=a['pixel_comparison']
flags=Counter(x[0] for x in a['non_whitebox_flags'])
fingerprints='\n'.join(f"| {d['id']} | {d['first']} | {d['last']} | {d['unique_pixels']} |" for d in a['shots'] if d['id'] in a['reference_comparison']['v1_differences'])
review=read(here/'review.txt')
material=[source,here.parent/'quat_proxy.py',here.parent/'b3_composition_check.py',here.parent/'composition_gate_autorun.py',here.parent/'pixel_fp.py',*base.parent.glob('C3_T4_*v3*.blend'),*base.parent.glob('C3_T6_*v2.blend')]
material.extend(sorted(p for p in (root/'_ledger/_assets').rglob('*.glb') if p.name in ('UAL1_Standard.glb','UAL2_Standard.glb','Mannequin_F.glb') and 'Unreal-Godot' in p.parts))
inputs='\n'.join(f"{sha(p)}  {p.relative_to(root).as_posix()}" for p in material)
manifest=out/'SHA256.txt'
files=sorted([f for f in out.rglob('*') if f.is_file() and f!=manifest]+list(here.glob('*.py'))+[here/'review.txt'])
put(manifest,'\n'.join(f'{sha(f)}  {f.stat().st_size}  {f.relative_to(root).as_posix()}' for f in files)+'\n')
deliveries=sorted(out.glob('*.mp4'))+sorted(out.glob('*.jpg'))+[out/'_shots_codex.json',out/'audit.json',out/'structure.json',manifest]
hashes='\n'.join(f"{sha(f)}  {f.stat().st_size}  {f.name}" for f in deliveries)
text=f"""---
model: {a['model']}
codex_cli: {a['cli']}
approved_by: null
status: draft
role: spatial_refs
generation_credits: 0
source_of_truth_sha256: {digest}
script_sha256: {a['script_sha256']['render_ep01.py']}
---

# 西厢记 EP01 白模动态预演 v2 执行回报

**87 段已按指定 DATA 全量重渲，交付参数与白模构图硬闸门通过。** S02、S03 的 11 条非白模告警保留。出框、遮挡、地面穿插和代理动作局限见下文，签批权在用户。

产物位于 `{out.relative_to(root).as_posix()}/`。主片为 `{full.name}`。分场 5 条，`clips/` 单镜 87 条，4 页联系表按顺序覆盖 22、22、22、21 段，金色镜号标记相对 v1 调整的段。静音结构参考，只供空间、尺度、动作和调度核验，不进 approved/、D1 首尾帧或视频模型。全程本机离线，生图、生成视频、联网 API 与积分消耗均为 0。未运行本地生成模型或 Gemini 盲判。未改工作流、静帧、清单、账本及源资产。

## 一、硬验收与证据

| 核查 | 实测 |
|---|---|
| DATA 与 _shots_codex.json | 直接 import ep01_previs_data as DATA，序列化后回读，87/87 段逐项核对 13 个源字段及人物嵌套字段。附加首尾帧号、帧数和人数 |
| 实际渲染 | Blender 保存日志与逐帧相机轨迹 4416/4416，人物采样 {sum(t['verified_actor_frames'] for t in traces.values())} 人帧。{a['segments_with_actors']} 段有人物列表，{87-a['segments_with_actors']} 段为空镜或手部代理 |
| 图像 | PNG 4416/4416，0001–4416 连续，缺帧 0。逐张 CRC 校验、RGB 完整解码、像素与文件 SHA-256 分别计算 |
| 全片 | ffprobe -count_frames 读出 {a['videos'][-1]['nb_read_frames']} 帧，{float(a['videos'][-1]['duration']):.3f} 秒，8 fps，640×360，H.264，yuv420p |
| 1＋5＋87 条视频 | 93/93 逐条核对解码帧数、流帧数、时长、尺寸、两种帧率、编码和像素格式。逐包显示时间从 0 起每帧 0.125 秒。按显示顺序逐包比对哈希，单镜 → 分场 → 全片一致 |
| 运镜 | 固定 {moves['fixed']} 段，横移 {moves['drift_y']} 段，缓推 {moves['dolly_eye']+moves['dolly_push']} 段 |
| 像素指纹 | 原 T4/T6 30/30 匹配。v2 全部 PNG 以 sha256(640x360: ＋ RGB) 计算，首尾再用 pixel_fp.pixel_sha 核对。与 v1 对照，调整镜首尾均变化 {len(comp['adjusted_both_different'])}/24，未调镜首尾均相同 {len(comp['unadjusted_both_equal'])}/63 |
| 只读交叉检查 | B3 轴线、进出和 B4 运镜均覆盖 5 场。D2 v1、D3 提示词包、摄影总表各命中 87/87 编号。摄影总表中起止机位、目标起点、焦段、时长已核对 |
| 构图 | 每场渲后及最终调用原 composition_gate_autorun，未开启放行。6 份全量结果一致。白模 S01/S04/S05 告警 0，STATUS=PASS。非白模 {names(f'{k} 共 {v} 条' for k,v in flags.items())}，其中 G1 REVIEW 2、G3 FAIL 6、G4 REVIEW 3。未补机位，未消警 |

`S0N.log`、`S0N.jsonl`、`S0N.pixels.json` 分别给出保存记录、相机及人物骨架实测值、逐帧哈希和逐镜统计。最大偏差为相机位置 {errors['cam_m']:.3g} m、目标点 {errors['target_m']:.3g} m、光轴单位向量差范数 {errors['axis_vector']:.3g}、人物根位 {errors['actor_m']:.3g} m、朝向 {errors['yaw_deg']:.3g}°。构图闸门按 DATA 做投影，动态画面问题另行记录。

## 二、调机位核对

10 组共 24 段、{a['changed_frames']} 帧。通过 DATA 源内调用关系区分坐标相同的 CAM_D、E、F。对每段核对绑定常量和 Blender 每帧的相机位置、光轴、目标及焦段。未另制分镜表。

| 机位 | 起点 → 目标（m） | mm | 帧 | 片段 |
|---|---|---:|---:|---|
{anchors}

S05-C06-P1 的 cam_end 为 (3.80, −1.49, 2.96)，目标不变。摄影总表运镜栏和 B0 §7.7 仍有旧值 0.25 m，采用 DATA 坐标，实测 {traces['S05']['dolly_m']['S05-C06-P1']:.6f} m，按两位小数为 0.70 m。S04-C18-P2 依 DATA 沿 +X 移动 {traces['S04']['dolly_m']['S04-C18-P2']:.3f} m，保留四个回眸角度键。S04-C18-P3 直接使用独立机位及两人原始轨迹，站位次序交用户另案裁定。S05-C16 两段按当前清单无人，C17 恢复双人。

## 三、画面复核与限制

{review}

### 出框区间

按 Blender 已求值的 Head 骨骼中点作透视投影。区间含首尾，反映头骨中心越界，边缘裁切可能更早开始。对话反打中的陪衬人物也计入，不能据此一律判废。

| 片段与人物 | 全片帧号 |
|---|---|
{off}

### 静态结构诊断

只读加载 T4/T6 的可渲染建筑网格，排除原人偶和标记。对头骨中心在画内的角色，从镜头向头骨中心和根至头骨 62% 处发射射线。另从非坐姿根位上方 0.90 m 向下测表面高差，绝对值超过 1 cm 才列出。根位是站位基准，不能直接等同于实际鞋底。诊断不覆盖全部肢体、动态角色互挡或 S02/S03 的简化场景。

| 片段 | 人物 | 帧号 | 构件 | 读数 |
|---|---|---|---|---|
{chr(10).join(lines)}

RGB 全段完全一致的镜头为 {names(a['static'])}。逐帧照常渲染。微小像素变化不代表有调度动作。S02 的 13 个首帧两两比较 78 对，剔除 C02/C03 同机位续组内部的 6 对，其余最低 RGB MAE 为 {mae['mae']:.4f}（{mae['a']} 与 {mae['b']}，B0 §7.5 阈值 8）。`differences.json` 另列全片 86 对相邻首帧差异。

## 四、运行记录

Codex {a['model']}，CLI {a['cli']}（本次会话元数据与 CLI 版本核对）。Blender 5.2.2 LTS Workbench，Python 3.12.10，ffmpeg / ffprobe 7.0.2。以 v1 自写脚本为基线，v2 独立目录执行。Blender 单进程按场串行、4 线程，渲染区间 {stamp(start)} 至 {stamp(last)}，墙钟 {last-start:.1f} 秒。自首场启动至合成核验 {stamp(a['verification_finished'])} 共 {a['verification_finished']-start:.1f} 秒，涵盖并行编码与校验，不含后续回报、清单复验。分场用时按脚本内部计时，单位秒。

| 场 | 段 | 全片帧号 | 帧数 | 片长 | 渲染耗时 |
|---|---:|---|---:|---:|---:|
{timings}

- T4 v3 与 T6 v2 只读打开，隐藏旧人偶与标记。复用 v1 手盏、街道、马和桥的几何脚本，S02 也重新渲染。UAL1/2 与 Mannequin_F 经原 quat_proxy 导入。动作以 30 fps 源时钟采样，循环曲线，不叠关节偏角。原生走路相位不与世界位移逐步锁定，可能滑步。
- 36 mm 水平传感器，STUDIO / MATERIAL、FXAA。横移沿 +Y 每帧 0.01875 m，延续 v1 右开时间区间，末帧距理论段界差一步。缓推以平滑起止曲线包含首尾。光向文字保留于 JSON，白模不模拟成片光色、微表情、口型或精细道具。
- S02 的 p0/p1 为占位，沿用 v1 和 B0 §7.3，以 DATA.S02_V3 的 X 区间控制人马，代理朝 −X 用 −90°，与 DATA 中经 qyaw 得到的占位角 +90° 分开留痕。琴童在马侧 (x−0.88, −0.78, 0.69)，骑手根高按 1.52 m 鞍面扣除骨盆高度。C07 前 3 秒停住，琴童从 Idle 切至 Walk。源 JSON 完整保留 DATA 字段，实际值见轨迹。
- 复现顺序为在空 v2 目标中启动 render_ep01.py 分场任务（Blender -b --factory-startup --offline-mode -t 4 --python-exit-code 1 -P 脚本 -- 场号），Python 3.12 -B 分别执行 encode.py、pixels.py 等待分场标记。每镜以 libx264 CRF 20 编码一次，分场及全片直接拼接码流。渲完后以 Blender 后台执行 structure.py，再以 Python 运行 assemble_ep01.py、report.py（含 verify.py）。临时目录指向本次产物，禁写 Python 字节码。

## 五、变更镜首尾像素指纹

| 片段 | 首帧 | 尾帧 | 不同像素帧数 |
|---|---|---|---:|
{fingerprints}

## 六、文件核验

产物清单 `SHA256.txt` 共 {len(files)} 项，字段为 SHA-256、字节数、相对工作区路径。覆盖视频、联系表、PNG、日志、审计、v2 脚本与复核文字。清单自身与本回报不计入。主文件如下。

~~~
{hashes}
~~~

### v2 脚本 SHA-256

目录 `{here.relative_to(root).as_posix()}/`

~~~
{scripts}
~~~

### 只读输入 SHA-256

~~~
{inputs}
~~~
"""
put(dest,text)
verify()