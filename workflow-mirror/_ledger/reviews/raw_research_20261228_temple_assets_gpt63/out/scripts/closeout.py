from catalog import *
import os
m=read('logs/final_shots.json')
m['contact_order']=read('logs/final_order.json')
m['approved_by']=None
for a in m['assets'].values():a['approved_by']=None
for r in m['shots']:
    if r['render'].endswith('_补光.png'):r['camera_override']='scripts/reframe.py · 重置机位、焦距及两侧补光，工程保留基础机位'
    if r['render'].endswith('_案焦.png'):r['camera_override']='scripts/focus.py · 机位增量 (0.0274,-0.031,0.0053)，f/1.84，焦点 3.804 m'
    if r['key']=='window':r['notes']='南窗补片默认隐藏，五机位中交付破窗与夜琴，七弦按独立弦线建模。'
    if r['render'] in m['rejects']:r['notes']='首轮镜头陷在树冠内。保留追溯，不用于制作。'
m['generated']=stamp()
m['notes']='EXT-00 是整场总数。不同工程复用同一单元，不能直接按行相加。首轮和 P3 各自独立。全表路径相对 out。'
q=m['stats'];audit=m['assets']
assert len(m['units'])==28 and len(set(u['id'] for u in m['units']))==28
assert len(m['shots'])==len(list((root/'renders').rglob('*.png')))
assert len(set(r['render'] for r in m['shots']))==q['frames']
for u in m['units']:
    assert all(u[k] for k in ('id','name','collection','type','objects','faces','materials','render','blend','novel_refs','plot_refs','notes','dims_m'))
    assert u['status']=='done' and (root/u['render']).exists() and (root/u['blend']).exists()
    assert u['render'] not in m['rejects']
for name in m['contacts']:
    a=(root/name).read_bytes();assert a.startswith(b'\xff\xd8') and a.endswith(b'\xff\xd9')
for fam,paths in m['contact_order'].items():
    assert all(p not in m['rejects'] and (root/p).exists() for p in paths)
for name in ('EXT','INT'):
    print(name,len([r for r in m['shots'] if r['id'].startswith(name)]))
elapsed=(datetime.datetime.now()-datetime.datetime(2026,12,28,20,0)).total_seconds()
timing=q['by_family']
def tabrow(*cols):return '|'+'|'.join(str(v) for v in cols)+'|'
def dur(sec):
    return f'{int(sec//60)} 分 {sec%60:05.2f} 秒'
def text_file(name,s):
    with (root/name).open('x',encoding='utf8') as f:f.write(s)
assert not (root/'REPORT_建模报告.md').exists()
old=read('manifest.json')
assert len(old['units'])==28 and all(u['status']=='planned' for u in old['units'])
save('logs/manifest_P0.json',old)
# Explicit P4 task exception for the skeleton generated during P0
save('logs/manifest_staged.json',m)
os.replace(root/'logs/manifest_staged.json',root/'manifest.json')
assert read('manifest.json')==m
report=f"""# 普救寺建模与镜头核验　｜　2026-12-28
approved_by = null　·　本地评审版　·　{m['generated']}

## 交付判定
单元 28/28。全寺总图 1 组、室外 15 组、室内 12 组，主图均可定位。renders 内有 {q['frames']} 张无字 16:9 PNG，保留 1 张已知废片，余 {q['valid_frames']} 张含多个版本和备用机位，不能按独立场景计。6 个独立 Blender 工程，6 张联系表含初版和两轮选片。无人物或动画。审美验收仍待制片方。

- 先看 [室外选片](renders/CONTACT_EXT_FINAL.jpg) 和 [室内选片](renders/CONTACT_INT_FINAL.jpg)。按行对应 logs/final_order.json，镜头定位见 [manifest](manifest.json)。推荐 [书院闲阶](renders/P3/EXT_11_西厢崔寓_书院闲阶.png)、[夹道](renders/P3/EXT_11_西厢崔寓_后窗夹道_补光.png)、[窥窗](renders/INT_07_张生书院_润纸窥窗_案焦.png)。
- 初版 renders/EXT_11_西厢崔寓_书院闲阶.png 被树冠遮挡，标 reject，保留旧文件。重拍在 renders/P3/ 同名路径。初版两个总图能看见远山边缘，采用 P3 俯视和鸟瞰。最初的 CONTACT_EXT、CONTACT_INT 追溯用，亮度也与原 PNG 有差异。
- 使用 [资产说明](README_资产使用.md) 中的顺序复现。全部操作限本地 Blender 5.2.2、Python，无生成或网络服务。场景内容仅据 01 摘录和 02 需求。外景构件来自 03 明列的工程和脚本。未接触全剧 drafts 或其他评审报告。

## 工程实数
面数为原始 mesh 多边形，展开面按对象重复计，独立面按网格数据块去重。材质为场景实际引用数。灯光与相机按对象计。构建时间含保存，不计程序启动。各文件为不同版本或补景，禁止跨版本累加当作模型总量。

|工程|MiB|对象|网格|展开面|独立面|材质|灯|机位|构建秒|出图数|渲染秒|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""
for k,a in audit.items():
    t=a['total'];r=timing[k]
    report+=tabrow(a['filename'],round(a['bytes']/1048576,2),*[t[n] for n in ('objects','meshes','faces','faces_unique','materials','lights','cameras')],a['build_s'],r['count'],r['seconds'])+'\n'
report+=f"""
累计正式 PNG 渲染用时 **{dur(q['seconds'])}**，含旧片与补拍，计时为逐次 render 调用至写图结束之和。初次局部测光连构建约 35.52 秒，另计。按 20:00 起读至本报告耗时约 {elapsed/60:.1f} 分钟，包含断流和重启，不推算有效工时。首轮室外在 20:30 完成。因中断，未达两小时完整 v1 节点；续跑后约 22:17 完成室内首轮，之后补拍。以 PROGRESS.md 与 logs 的时间记录为准。

## 交付层次与复用
1. 主场优先使用 [室外 P3](assets/pujuesi_master_P3.blend) 和 [室内 P3](assets/pujuesi_interiors_P3.blend)。前者有总平面与 15 组室外，后者 12 组共用局部坐标，按 collection 单独显示。原名 master、interiors 是可打开的首轮全量版本。INT-01、11 推荐 [法会近景](assets/pujuesi_ritual.blend)，INT-07 另附 [纸窗特写](assets/pujuesi_window.blend)。
2. 用去重复底版的木作、庑殿瓦面、台阶石栏、炉、斗栱、绛灯与石灯，排除旧地面、远山塔和旧机位。大殿按 1.55 倍安置，转碧釉并减少前檐灯、压低日间灯绢自发光。craft.py 抽自先前 procedural 脚本的批量网格、木石噪声、线脚与几何函数。新建其余主次房屋、七层方塔、悬钟、两厢廊、多院墙门、花木与室内。湖石由隐式场减孔后取面，香桌整件可移。
3. 暮春花木按树干分叉、叶簇与颜色分种；闺房、书院、正厅区别榻、镜、衣桁、琴案与宾主位。佛殿有素木无字灵柩、供案三炷、幡、鼓、钹、木鱼、磬形器与蒲团。法会补景收袖、修手势，补莲座和透明轻烟。罗汉堂为 15 尊变色、转向及手势变体，原文 L32 只言数罗汉。
4. 正厅北门、书院后窗和廊脚避让在 P3 外景修订。INT-10 两个实体内景分镜，厨房横移 32 米供取景。六栋僧房选一间详装。下房兼耳房，内室与后堂合一；南轩为开敞廊屋。塔、钟楼、山门为外观加简构，未设塔内连续登梯与各层精装。其他次屋没有逐栋做内外无缝套合。

## 相对 P0 的实作变更与调度检查
- P3 正厅中心由 (−56,69) 改为 (−56,67.7)，后堂改为 (−56,79.42)，进深收为 5.35。主廊中心 (−45,71.6)，南北长 28；书院支廊改至 (−40.54,80.52)，长 5.38；闺房一侧留短接廊。房前最后数米为露天铺地。移开横廊后能正看闲阶，院内槐树仍可绕到。室内后堂依旧按独立 9.6×5.6 布景拍。
- 南门前列阵、两侧绕殿、西厢东门至耳房和书院、闺房至法堂均有路径。书房后墙 y=93.6，隔墙中心 y=96，中心距 2.4 米。扣除台明 1.235 与半墙厚 0.19，墙根低处净余约 0.98 米，蹬石处更窄，适合单人。隔墙主体 2.48，加瓦帽约 2.85 米，蹬石顶约 0.6，仍需借柳与上肢。翻墙点 (−37,96)，落点 (−37,97)，离香桌中心约 4.24 米，湖石在西侧；角门中心 (−29.5,96)，门洞约 1.51 米，竖向抬桌通过宜以 0.75 米短边入门。未做人形碰撞与动态翻越测试。
- 山门和角门双扉带独立转轴；山门扉在通洞内，其他外景一般门面有后衬。EP10 南窗在 window 补景中有真实孔洞与可切换纸补片。夜琴为独立七根弦、十三徽；无音轨。窗纸破口轮廓在无景深版本偏硬，案焦版实拍对焦桌面。
- 天光、窗内面光与烛灯共同照明。日、夜为单独渲染状态，镜头间没有动画过渡。reframe.py 重设三处补光机位，focus.py 覆盖窥窗景深，见 shots 的脚本字段。直接打开 blend 可见基础机位，夜色按说明重放。

## 自查冲突与未做／折中
- L32 的“厨房近西，法堂北，钟楼前面”按沿途所见解释。厨在东路斋堂之西，钟楼在法堂东南。若要求整座厨房在全寺西侧，或采用另一种断句，方位需重审。塔影以西南斜日让其过西廊，未按蒲州日期验算正午，未保证庭心出现圆影。
- L39 高墙与 L78 踮看存在张力，闭墙以隔声源、遮视线为主，窥视需借门缝或抬高机位。东墙按 02 作东西向北界。L46 对门是愿望，未让各门严格对望。L338 “楼上晚妆”未造第二层。七层塔、厅家具、帷色、客堂独立均为自定。未另建崔府、亭阁水榭、假山溪湖、荷池及集外场地。
- 为拍摄拆开外景与内景，墙厚、窗数、内净高、廊柱、台阶和后堂净深不保证可无缝拼装。外景佛殿侧墙沿原构，东高窗只在内景成立。外景侧墙与内景切换、后门穿行建议切镜。没有独立枯木堂、军阵或角色。六件信物用六色包匣占位；无纸面文字、法事逐项道具动画、烛灭复明、烧纸及烟流体模拟。睡鸭为静态，未逐项表现鸦燕蝶等动物意象。
- 放大抽检重点图，并以联系表检查全组。叶簇近看为片状，部分树叶穿墙，局部檐廊交接、阶边有深色线。门钉、金饰、细棂及鼓架等细处有简化；局部桌脚与地毯轻叠，织物折纹、枕被与香烟仍有程序造型感。佛像指节、颈肩和罗汉造型未到手工雕刻特写精度。灯下暗部、夹道与前景遮挡见补光版。未对所有网格作水密性或逐顶点穿插排查。

## 逐帧实测
GTX 1650 Ti / CUDA，Cycles、AgX、RGB PNG、OpenImageDenoise、自适应。表中 spp 为采样上限。角色 primary 为推荐主图，alternate 为补图或早期版本，reject 为已排除旧片。秒数以秒表保留至百分位。

|相对路径|规格|spp|秒|工程后缀|用途|
|---|---|---:|---:|---|---|
"""
for r in m['shots']:
    report+=tabrow(r['render'],str(r['width'])+'×'+str(r['height']),r['spp'],format(r['seconds'],'.2f'),r['key'],r['grade'])+'\n'
report+="""
## 验收记录
六个工程逐个独立复开，比对场景对象、网格、面数、灯、相机、集合名称与对象变换，未发现依赖外部库或外部贴图。逐张核对 PNG CRC、像素尺寸、解压长度、对应相机及日志。总图引用全场统计，单个 collection 不含相邻布景。初版脚本中的阶段编号在补景复用时会重复，以本报告及最终 manifest 的路径、数量和用途为准。
"""
text_file('REPORT_建模报告.md',report)
progress('P4 收尾。manifest.json 已回填，REPORT_建模报告.md、README_资产使用.md 与 renders/CONTACT_EXT_FINAL.jpg、renders/CONTACT_INT_FINAL.jpg 已写。共 '+str(q['frames'])+' 张 PNG，排除 1 张旧废片。逐文件清单见 FILES.txt。')
files=['DESIGN_普救寺总设计_v1.md','README_资产使用.md','manifest.json','PROGRESS.md','REPORT_建模报告.md','FILES.txt']
for d in ('assets','scripts','renders'):
    files+=sorted(p.relative_to(root).as_posix() for p in (root/d).rglob('*') if p.is_file())
files+=sorted(f.relative_to(root).as_posix() for f in (root/'logs').glob('*') if f.suffix in ('.log','.json') and f.name.startswith(('EXT_','INT_','P3_','master','interiors','ritual','window','final_','asset_','manifest_','v1_coverage','verified_shots','p3_')))
text_file('FILES.txt','\n'.join(files)+'\n')
for f in files:assert (root/f).stat().st_size>0
print('OUTPUT',root)
for f in files:
    if not f.startswith('logs/'):print(f)
print('UNITS AND FRAMES',q)
for k,a in audit.items():print(k,a['total'])
print('Partial: tower stairs, seamless interiors, six token placeholders. Check L32 kitchen, L41 tower shadow, L78 sightline.')

