"""Consolidate verified source hashes, Cycles metadata, and review notes."""
from verify import *
import datetime
base=reviews/'raw_research_20261228_temple_assets_gpt63'
baseout=base/'out'
proj=root/'00_全剧/drafts/C3_场景与道具'
draft=root/'EP01/drafts'
data=read('几何复测.json')
anchors=read('锚点回写表.json')
cameras=read('EP01_87段机位重对表.json')
geo=data['bounds_min_max_m']
assert abs(geo['INT_01']['素木灵柩'][0][1]-3.349)<.001
assert data['lines']['便门扉'] and data['lines']['开闩后同射线']==None
assert not data['lines']['门心'] and not data['lines']['相望']
assert data['lines']['冲槐'][0].startswith('槐')
assert len([o for o in geo['INT_05'] if o.startswith('信物')])==6
sources=[*sorted((baseout/'assets').glob('*.blend')),*sorted((baseout/'scripts').glob('*.py')),*baseout.glob('*.md'),baseout/'manifest.json',*sorted((base/'00_BRIEF').glob('0[12]*.md')),root/'_ledger/_tools/c3_wm/ep01_previs_data.py',proj/'previz_EP01/EP01_全片白模动态预演/EP01_摄影运镜调度总表.md',proj/'T0_build_pujuesi_massing.py',proj/'C3_全寺空间与调度需求总表_v2.md',*(proj/('C3_场景锚点_'+i+'.md') for i in ['崔寓_v2','佛殿_v3','法堂_v1','西厢连通院_v1']),draft/'D2_两级分镜转换表_v1.md',draft/'B3_调度_v1.md',draft/'B4_摄影_v1.md',*sorted(draft.glob('D3_提示词包*.md')),reviews/'路线A裁定_Codex普救寺新总设计为唯一总纲_20261230_v1.md',reviews/'普救寺全寺3D资产_gpt63自设计_原著与剧情双向审查_总控裁定_v1.md']
inputs={p.relative_to(root).as_posix():h(p) for p in sources}
initial=['572735bf','15b9ccfa','546406fe','9b044184','ebcb2f65','264b98d0']
assert [v[:8] for v in list(inputs.values())[:6]]==initial
srcs='\n'.join('|'+Path(k).name+'|'+v+'|' for k,v in inputs.items() if k.endswith('.blend'))
assets={}
for k,stats in data['assets'].items():
 file='pujuesi_'+k+'.blend'
 assets[file]=dict(**stats,sha256=h(out/file),bytes=(out/file).stat().st_size)
shots=[];prev=read('manifest.json')['shots'] if (out/'manifest.json').exists() else []
for p in sorted((out/'renders').glob('*.png')):
 q=out/'tmp'/(p.stem+'.json')
 row=json.loads(q.read_text(encoding='utf8')) if q.exists() else next(x for x in prev if x['id']==p.stem)
 with Image.open(p) as im:
  row.update(file=p.relative_to(out).as_posix(),pixel_sha256=hashlib.sha256(im.tobytes()).hexdigest(),sha256=h(p),resolution=list(im.size),engine='CYCLES',unit=p.stem[:6].replace('_','-'))
 shots.append(row)
units=[]
for u in json.loads((baseout/'manifest.json').read_text(encoding='utf8'))['units']:
 unit=u['id'];asset='pujuesi_'+('master' if unit.startswith('EXT') else 'interiors')+'_P3.blend'
 units.append(dict(id=unit,name=u['name'],blend=asset,collection=u['collection'],objects=data['assets'][Path(asset).stem[8:]]['units'][u['collection']],anchors=[r['key'] for gr in anchors['groups'] for r in gr['rows'] if r['unit']==unit],images=[v['file'] for v in shots if v['unit']==unit],approved_by=None))
rows="""R1|INT-01|五尊分座，胁侍加冠及环光、弟子剃发。承座与主坛衔接，外侧让柱|INT_01_EP01
R2|INT-07 / EXT-11|东北中心不变，三间缩为一间，外5.8×5.2、内5.4×4.8。撤书架及钉门，留旧屏、藤箱、矮席|INT_07_study、EXT_11_study
R3|EXT-13|东墙(−26,98.8)真开洞至寺夹道，插闩独立可藏。关门射线击扉，移闩开扇后同线畅通|EXT_13_gate
R7|INT-04|移除剧场弧幕及悬环，竹屏移西露出中门|INT_04_main
R8|全寺|撤绛纱宫灯及八角石灯，佛殿和法堂各留一对八棱素纸灯。八室重复挂画清零，以素墙为主。常规屋面抬角参数上限0.145，去兽列，大殿降翼角并压低兽饰，塔楼减翘|EXT_03_front、EXT_04_front
R9|柱门与额枋|木构旧化遮罩压至原权重约5.5%，细凹凸强度0.105。室内沿用精修木纹|EXT_11_run、EXT_05_court
P6|INT-04|主位台0.20，后门居中改素木轻扉，EP15_灵位整组默认隐藏，保留高坐|INT_04_main、INT_04_EP15
P8|EXT-05 / EXT-02|北横廊南移4.60，檐北界91.225至阶足93.797净余2.572|EXT_05_court
P9|INT-05|移除六彩盒，包袱布上六件独立实体按原序横排，瑶琴复用window弦徽几何|INT_05_tokens、INT_05_detail
P10|EXT-11|横廊退至东侧短段，恢复柱截面。阶下(−56,59.95)朝槐树胸高射线先中树干(−61.258,57.638)|EXT_11_run
P12|EXT-03|保留铜炉铸件与灰床，旧密香清除。晨态空炉，月态三支|EXT_03_EP01、EXT_03_EP04
P5|EXT-12|台明至扁石前缘2.335，石顶0.37与0.205，墙帽2.465，素木角门框洞1.08，开1.663弧度时含拉环最窄1.028|EXT_12_gate、EXT_12_path
P7|INT-02|中案、文具和烛灯移到EP06_修书中案，默认关。老夫人阶上东席，东西高窗台3.35，保留三级0.54法台|INT_02_main、INT_02_EP06
R10|INT-11|两侧各八。改举掌、垂手、双手姿态，叠加头身倾角、身量与朝向变化，沿用共同面部基础|INT_11_rows、INT_11_east
R11|INT-01|西廊增悬云板架、金刚铃杵，合并旧鼓铎木鱼钹磬，仅法会显示|INT_01_EP04_west
R4|INT-07 / EXT-11|前后淡朱纸；南窗东叶补景保留窥孔及封孔片|INT_07_study、EXT_12_path"""
repairs=[]
for ln in rows.splitlines():
 code,where,what,pics=ln.split('|')
 imgs=['renders/'+i+'.png' for i in pics.split('、')]
 assert all((out/i).is_file() for i in imgs)
 repairs.append(dict(id=code,unit=where,result=what,status='已落实，待审',evidence=imgs,approved_by=None))
summary='\n'.join('|'+v+'|' for v in rows.splitlines())
model='Codex（GPT-6 系列）。任务指定 gpt-6.3-astra，本会话未提供可独立核验的后端子型号，按任务标签登记。'
versions={'codex-cli':'0.180.0-alpha.5.1','Blender':'5.2.2 LTS d13f752e3b9c','Python':sys.version.split()[0]}
manifest=dict(approved_by=None,status='draft',route='A',phase='P1',credits=0,model=model,versions=versions,inputs=inputs,assets=assets,units=units,shots=shots,repairs=repairs,tables={'锚点回写表':{'groups':5,'items':anchors['count']},'EP01_87段机位重对表':{'segments':87,'duration_s':552,'sample_stats':cameras['sample_stats']}},contact_sheets=['INT_联系表.jpg','EXT_联系表.jpg'],hashes='SHA256.txt')
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
print(len(inputs),'input fingerprints')
log="""# P1 返修日志与打开方式
草稿　approved_by: null　｜　2026-12-30　｜　0 credits

## 复核顺序
1. 先读两张联系表，再查同编号 renders 原图。master_P3 为外景，interiors_P3 为内景，均默认晨态。去掉 _P3 的两份为同一返修几何的法会开启版，不再作为首轮旧工程使用。ritual 含佛殿与罗汉堂近景，window 为独立窥窗景。均已保存为本地自包含工程。
2. 在 EXT_03 与 INT_01 下对调 STATE_EP01 和 STATE_EP04 的视口、渲染开关，内外景须同步。每次只开一个内景父集合并换同组相机。也可在 Blender 文本编辑器打开 ../scripts/switch.py，选择 ROOM 和 EPISODE 后运行，仅改变内存。窗纸补片默认隐藏，显示可还原完整纸面。
3. 法堂 EP06_修书中案 和正厅 EP15_灵位平时双关。门扇按对象属性 closed_Z 与 open_Z 切欧拉Z弧度。开东便门前先隐藏门闩。外景屋身用于外景切镜，室内不自动套装。

tmp 保存验证过程记录、分镜中间数据、逐帧参数及一次失败的 Blender 回溯。该目录仅供复查，不作为回写来源，以 out 根目录两表及 renders 成片为准。

## 执行与返工
- 指定旧表开工哈希与任务书一致。原外景由 master_P3 集合追加到空场，沿用原树木、水石、殿体与铺地。室内用12-28原生成脚本在内存重放精修，取近景袈裟和断纹琴，另建状态、门窗、供物与信物。未在原目录运行写盘函数。
- 最初西排坐垫侵入灵柩后脚区，已将两廊列位外移，柩案北退，弟子座避柱。另补法会俯图及灵柩近图。角门拉环曾缩窄通行，改开角后按顶点极值重测。张生与莺莺视线、厅前跑线、东便门启闭另作静态射线抽验。
- 内景跨场缓存曾产生黑砖，已关闭持久数据重出受影响镜头。外景整寺批渲曾有两帧 OIDN 内存不足，重试中有一次 Blender 退出，随后按近景剔除远处无关集合并分批重出，角门和通寺门均已替换。外廊、后窗和园景按前景遮挡改机。EXT_11_roofs 为隔离检查图，邻区不完整，用 EXT_00_overview 看全寺。最终联系表仅编入现存帧。室内外验证为 Cycles、AgX、1024×576、最高12采样，无角色动画。
- 静态抽检首轮发现在厅门外无支撑，另有前廊脚点落缝，已把离场切在槛内、微调错身位。最终 66 段各5时点，465 组眼点及支撑，足下射线均有命中。保留 S04-C18-P3 出幅提示，红娘越出左缘后两次射线遇柱。

## 本地复核与复现
用 Python 3.12 的 -B 模式执行 ../scripts/verify.py，复验清单与上游文件。SHA256.txt 路径基于 out，覆盖回报及脚本，不自列，不接管先于任务生成的两个空启动日志。生成脚本仅供同层级新工作副本复演，直接重跑将重建该副本的交付物。
- Blender 参数为 -b --factory-startup --disable-autoexec --python-exit-code 1 -P 脚本路径 -- 参数。临时目录及 Blender 用户目录均指向工作副本 out/tmp，禁用 Python 字节码与 CUDA 磁盘缓存。
- 在副本依次执行 build.py 的 int、ritual、window、ext 四种参数，每种独立进程。再执行一次 finish_master.py fix。plates.py 支持 int 或 ext 后接逗号分隔帧名，低显存建议每进程1至3帧。验证镜头参数在 manifest.json 的 shots，受限集合见 plates.py。渲染可按实际耗时变动。
- Python 执行 cameras.py，Blender 执行 survey.py all，再用 Python 执行 anchors.py、export_cameras.py、sheet.py 540、publish.py 与 verify.py seal。旧数据只读，脚本不做任何上游提交。
"""
(out/'返修日志.md').write_text(log,encoding='utf8')

rel=here.parent.name+'/out/'
asset_table='\n'.join(f"|{k}|{v['objects']:,}|{v['faces']:,}|{v['bytes']:,}|" for k,v in assets.items())
notes=f"""# 路线 A · 普救寺 P1 返修与锚点回写提案
2026-12-30　｜　草稿　approved_by: null　｜　0 credits　｜　签批权在用户

## 交总控
16 项均已在返修资产落实，待审。6 个工程、28 个单元，30 张静态验证图与两张联系表。锚点 5 组 71 项，EP01 全 87 段、552.0 秒。未改 C3、预演数据、母版、任务包、两锁或原资产。未做动画重渲、D1 首帧、生成模型调用、联网服务、Gemini 检测或签批。

[内景联系表]({rel}INT_联系表.jpg)　·　[外景联系表]({rel}EXT_联系表.jpg)　·　[返修日志与切换]({rel}返修日志.md)　·　[清单]({rel}manifest.json)　·　[哈希]({rel}SHA256.txt)

- [锚点表]({rel}锚点回写表.md) 与 [JSON]({rel}锚点回写表.json) 按佛殿、西厢连通院、崔寓、法堂、T0 分组，列出旧值、新值、取舍与复测索引。按外景柱网与内景室心分别回写，不能把内景坐标直接当成全寺世界坐标。
- [机位表]({rel}EP01_87段机位重对表.md) 与 [JSON]({rel}EP01_87段机位重对表.json) 对应 S01–S05 各 20、13、8、25、21 段。包含起止机位、靶点、焦段、演员根位朝向、旧值与偏移。S01 按主案口沿和新椅高，S04 从南门进、绕炉西，S05 改用 Z1.984 廊面。依据指定 v1 的 87 段，S01-C07-P2 沿茶盏续镜，D3 重构的院角落花及其他新增镜不合并。S05-C06 按 Python 版推约0.70米。
- [几何复测]({rel}几何复测.json) 记录原网格包围盒、场次集合与射线。[机位抽检]({rel}机位静态抽检.json) 覆盖寺内66段，330个采样时点，465个人物眼点中427个在画幅内，画内对静态几何的遮挡命中0。余38个为反打陪体、推进裁切及离画。S04-C18-P3 红娘已离幅后两点遇廊柱，莺莺末点出幅，P3 需核对动作和衣袖。此项不替代动画构图闸门。
- 寺外21段只核对数值。S02为使B3西向东与旧里程一致，建议连桥、机位、人物一起反X，并展开旧(0,0)占位，鞍高与琴童侧距待配马复核。S03保留街面机位，重定部分问答和离店朝向。S01手替与S05苔痕仅列建议，未加表演资产。

## 工程与两态
室外从12月28日 master_P3 直接导入全寺集合，室内按同期精修脚本重建并并入近景造型。以 _P3 两份为主，默认 STATE_EP01；同名无后缀两份为法会开启版，便于直接比对。ritual、window 为对应近景。父集合内的状态开关须同步视口和渲染，两工程分别切。所有草稿均保留在 {rel}，脚本在同级 scripts。

|文件|对象|展开网格面|字节|
|---|---:|---:|---:|
{asset_table}

|集合|殿内|殿前|
|---|---|---|
|STATE_EP01|暖金，2幡，内炉只灰，无柩无法器|铜炉只灰|
|STATE_EP04|银蓝单主光，6幡，三香，左廊法器与素木柩，中央五只直径0.90，两廊各18只空蒲团|铜炉三炷|
两态共用五尊，东侧室内窗台5.50、下墙封实。受进深所限，中央蒲团净隙0.06，南门距末席约0.14，列队绕侧。外景殿门与内景门宽不同。

## 16 项返修记录
图号对应 renders 内的同名 PNG。唐式灯为美术处理，未作考古复原认证。

|编号|单元|落实与测量|证据图|
|---|---|---|---|
{summary}

## 提示项与遗留
- R5、R6 保留闺房单层，以仰角和台词交代楼意。墙帽2.465、主石顶0.37，普通视线受阻。借柳、翻越和落地需动作验证。L46 两门相向与塔院紧邻仍未按字面重排，书院到塔心约58.41米，寺侧便门解决通路。院内以廊分区，未增礼门。
- R12、R13 不抬整片地形，台差约1.534。按行经厨房以西解读，钟楼在法堂东南。R14、P14 未做正午光或移塔。方丈前望塔验证只露上部，保留塔院模型不代表允许正片启用。S05空镜的塔影尚未验证。
- P11 内外独立切景，门宽、山墙和后堂深度不完全套合，书院窗格按同一尺寸，南窗窥孔仅在window。P13 纵廊础间约1.775，未扩至3米，补拍西廊纵深。P3、P4 采用新分区和闺房东窗东榻，正厅高坐待导演复核。EP08 琴囊、酒壶与EP18 回书文房需按场换陈设。
- 验证图为12采样上限的静态结构证明，局部近景渲染关闭了无关远区。初次批渲黑砖、两帧降噪内存不足及一次异常退出，已关闭跨场缓存并分批重拍。没有逐角色骨骼、衣料、流体、动力学或全模型水密检测。

## 执行与留痕
{model} 本机 codex-cli {versions['codex-cli']}，Blender {versions['Blender']}，Python {versions['Python']}。仅本地程序建模、Cycles 和数据校验。

源资产 SHA-256 如下。指定 ep01_previs_data.py 为 `{cameras['source_sha256']}`，其余输入见 manifest.inputs。各项分镜数据、图片像素摘要、文件哈希与核验脚本均随包。

|12-28 源工程|SHA-256|
|---|---|
{srcs}

SHA256.txt 以 out 为基准，含返修脚本、两表、验证图、工程、复测、日志、manifest 与本回报。tmp 内过程记录也入清单。清单自身另报摘要，排除任务启动前已有的两个空日志。复验执行 py -3.12 -B scripts/verify.py。封存时复验清单每一条，结果见本轮 stdout。交总控审核后再决定 P2 落盘。
"""
report.write_text(notes.replace('铜炉三炷|\n两态','铜炉三炷|\n\n两态'),encoding='utf8')
checks()
