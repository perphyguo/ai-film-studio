# 普救寺建模与镜头核验　｜　2026-12-28
approved_by = null　·　本地评审版　·　2026-12-28T22:46:12

## 交付判定
单元 28/28。全寺总图 1 组、室外 15 组、室内 12 组，主图均可定位。renders 内有 73 张无字 16:9 PNG，保留 1 张已知废片，余 72 张含多个版本和备用机位，不能按独立场景计。6 个独立 Blender 工程，6 张联系表含初版和两轮选片。无人物或动画。审美验收仍待制片方。

- 先看 [室外选片](renders/CONTACT_EXT_FINAL.jpg) 和 [室内选片](renders/CONTACT_INT_FINAL.jpg)。按行对应 logs/final_order.json，镜头定位见 [manifest](manifest.json)。推荐 [书院闲阶](renders/P3/EXT_11_西厢崔寓_书院闲阶.png)、[夹道](renders/P3/EXT_11_西厢崔寓_后窗夹道_补光.png)、[窥窗](renders/INT_07_张生书院_润纸窥窗_案焦.png)。
- 初版 renders/EXT_11_西厢崔寓_书院闲阶.png 被树冠遮挡，标 reject，保留旧文件。重拍在 renders/P3/ 同名路径。初版两个总图能看见远山边缘，采用 P3 俯视和鸟瞰。最初的 CONTACT_EXT、CONTACT_INT 追溯用，亮度也与原 PNG 有差异。
- 使用 [资产说明](README_资产使用.md) 中的顺序复现。全部操作限本地 Blender 5.2.2、Python，无生成或网络服务。场景内容仅据 01 摘录和 02 需求。外景构件来自 03 明列的工程和脚本。未接触全剧 drafts 或其他评审报告。

## 工程实数
面数为原始 mesh 多边形，展开面按对象重复计，独立面按网格数据块去重。材质为场景实际引用数。灯光与相机按对象计。构建时间含保存，不计程序启动。各文件为不同版本或补景，禁止跨版本累加当作模型总量。

|工程|MiB|对象|网格|展开面|独立面|材质|灯|机位|构建秒|出图数|渲染秒|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|assets/pujuesi_master.blend|74.93|9718|458|6954220|2994077|82|4|22|25.07|22|898.11|
|assets/pujuesi_interiors.blend|9.25|388|285|576538|576538|47|85|18|7.4|16|404.78|
|assets/pujuesi_master_P3.blend|77.22|15754|539|8254305|3085360|82|6|27|52.31|13|628.13|
|assets/pujuesi_interiors_P3.blend|9.9|425|309|631370|631370|58|98|18|4.86|15|392.22|
|assets/pujuesi_ritual.blend|6.55|88|61|326548|326548|39|23|4|9.17|4|111.15|
|assets/pujuesi_window.blend|1.21|40|27|43882|43882|43|8|5|1.32|3|75.75|

累计正式 PNG 渲染用时 **41 分 50.14 秒**，含旧片与补拍，计时为逐次 render 调用至写图结束之和。初次局部测光连构建约 35.52 秒，另计。按 20:00 起读至本报告耗时约 166.2 分钟，包含断流和重启，不推算有效工时。首轮室外在 20:30 完成。因中断，未达两小时完整 v1 节点；续跑后约 22:17 完成室内首轮，之后补拍。以 PROGRESS.md 与 logs 的时间记录为准。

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
|renders/EXT_00_总平面_俯视.png|1600×900|24|35.47|master|alternate|
|renders/EXT_00_总平面_鸟瞰.png|1600×900|24|30.78|master|alternate|
|renders/EXT_01_山门与阵前.png|1600×900|24|33.26|master|primary|
|renders/EXT_02_中轴甬道与两廊.png|1600×900|24|37.08|master|alternate|
|renders/EXT_03_上方佛殿.png|1600×900|24|40.40|master|primary|
|renders/EXT_04_法堂.png|1600×900|24|42.08|master|primary|
|renders/EXT_05_方丈与客堂.png|1600×900|24|45.45|master|primary|
|renders/EXT_05_方丈与客堂_廊下.png|1600×900|24|44.58|master|alternate|
|renders/EXT_06_钟楼.png|1600×900|24|34.96|master|primary|
|renders/EXT_07_罗汉堂.png|1600×900|24|42.89|master|primary|
|renders/EXT_08_香积厨.png|1600×900|24|57.85|master|primary|
|renders/EXT_09_下方僧院.png|1600×900|24|48.93|master|primary|
|renders/EXT_10_斋堂.png|1600×900|24|46.63|master|primary|
|renders/EXT_11_西厢崔寓.png|1600×900|24|34.31|master|alternate|
|renders/EXT_11_西厢崔寓_书院闲阶.png|1600×900|24|44.35|master|reject|
|renders/EXT_11_西厢崔寓_厅前.png|1600×900|24|35.18|master|alternate|
|renders/EXT_12_东墙角门与夹道.png|1600×900|24|38.25|master|primary|
|renders/EXT_13_梨花深院.png|1600×900|24|43.85|master|alternate|
|renders/EXT_13_梨花深院_三愿.png|1600×900|24|36.72|master|alternate|
|renders/EXT_13_梨花深院_池塘.png|1600×900|24|46.33|master|alternate|
|renders/EXT_14_塔院与舍利塔.png|1600×900|24|31.81|master|primary|
|renders/EXT_15_寺墙与南轩.png|1600×900|24|46.95|master|primary|
|renders/INT_01_佛殿内.png|1600×900|24|37.11|interiors|alternate|
|renders/INT_01_佛殿内_夜课.png|1600×900|28|25.48|interiors_P3|alternate|
|renders/INT_01_佛殿内_夜课_法会.png|1600×900|32|25.33|ritual|alternate|
|renders/INT_01_佛殿内_法会.png|1600×900|32|29.49|ritual|primary|
|renders/INT_01_佛殿内_精修.png|1600×900|28|29.55|interiors_P3|alternate|
|renders/INT_01_佛殿内_香烟_法会.png|1600×900|32|29.86|ritual|alternate|
|renders/INT_02_法堂内.png|1600×900|24|27.43|interiors|alternate|
|renders/INT_02_法堂内_精修.png|1600×900|28|24.99|interiors_P3|primary|
|renders/INT_03_方丈内.png|1600×900|24|23.97|interiors|alternate|
|renders/INT_03_方丈内_精修.png|1600×900|28|22.93|interiors_P3|primary|
|renders/INT_04_西厢正厅.png|1600×900|24|25.03|interiors|alternate|
|renders/INT_04_西厢正厅_把盏.png|1600×900|24|25.86|interiors|alternate|
|renders/INT_04_西厢正厅_精修.png|1600×900|28|27.37|interiors_P3|primary|
|renders/INT_05_内室后堂.png|1600×900|24|22.44|interiors|alternate|
|renders/INT_05_内室后堂_精修.png|1600×900|28|23.20|interiors_P3|primary|
|renders/INT_06_莺莺闺房.png|1600×900|24|28.00|interiors|alternate|
|renders/INT_06_莺莺闺房_帘下.png|1600×900|24|24.07|interiors|alternate|
|renders/INT_06_莺莺闺房_精修.png|1600×900|28|25.89|interiors_P3|primary|
|renders/INT_07_张生书院.png|1600×900|24|23.96|interiors|alternate|
|renders/INT_07_张生书院_七弦夜窗.png|1600×900|32|25.01|window|alternate|
|renders/INT_07_张生书院_前窗.png|1600×900|24|24.47|interiors|alternate|
|renders/INT_07_张生书院_润纸窥窗.png|1600×900|32|28.09|window|alternate|
|renders/INT_07_张生书院_润纸窥窗_案焦.png|1600×900|32|22.65|window|alternate|
|renders/INT_07_张生书院_理琴.png|1600×900|28|29.22|interiors_P3|alternate|
|renders/INT_07_张生书院_精修.png|1600×900|28|29.75|interiors_P3|primary|
|renders/INT_08_下房.png|1600×900|24|22.27|interiors|alternate|
|renders/INT_08_下房_精修.png|1600×900|28|22.91|interiors_P3|primary|
|renders/INT_09_僧房.png|1600×900|24|22.08|interiors|alternate|
|renders/INT_09_僧房_精修.png|1600×900|28|23.10|interiors_P3|primary|
|renders/INT_10_斋堂与香积厨.png|1600×900|24|22.68|interiors|alternate|
|renders/INT_10_斋堂与香积厨_厨.png|1600×900|24|24.77|interiors|alternate|
|renders/INT_10_斋堂与香积厨_厨_精修.png|1600×900|28|27.63|interiors_P3|alternate|
|renders/INT_10_斋堂与香积厨_精修.png|1600×900|28|23.43|interiors_P3|primary|
|renders/INT_11_罗汉堂内.png|1600×900|24|26.17|interiors|alternate|
|renders/INT_11_罗汉堂内_法会.png|1600×900|32|26.47|ritual|primary|
|renders/INT_11_罗汉堂内_精修.png|1600×900|28|34.04|interiors_P3|alternate|
|renders/INT_12_客堂.png|1600×900|24|24.47|interiors|alternate|
|renders/INT_12_客堂_精修.png|1600×900|28|22.73|interiors_P3|primary|
|renders/P3/EXT_00_总平面_俯视.png|1600×900|26|50.26|master_P3|primary|
|renders/P3/EXT_00_总平面_鸟瞰.png|1600×900|26|42.65|master_P3|alternate|
|renders/P3/EXT_02_中轴甬道与两廊_晨钟.png|1600×900|26|49.51|master_P3|primary|
|renders/P3/EXT_11_西厢崔寓.png|1600×900|26|50.16|master_P3|primary|
|renders/P3/EXT_11_西厢崔寓_书院外.png|1600×900|26|42.88|master_P3|alternate|
|renders/P3/EXT_11_西厢崔寓_书院闲阶.png|1600×900|26|51.27|master_P3|alternate|
|renders/P3/EXT_11_西厢崔寓_厅前.png|1600×900|26|53.18|master_P3|alternate|
|renders/P3/EXT_11_西厢崔寓_厅前_补光.png|1600×900|26|40.63|master_P3|alternate|
|renders/P3/EXT_11_西厢崔寓_后窗夹道.png|1600×900|26|49.67|master_P3|alternate|
|renders/P3/EXT_11_西厢崔寓_后窗夹道_补光.png|1600×900|26|44.21|master_P3|alternate|
|renders/P3/EXT_13_梨花深院_月下香案.png|1600×900|26|55.64|master_P3|alternate|
|renders/P3/EXT_13_梨花深院_花阴.png|1600×900|26|47.80|master_P3|alternate|
|renders/P3/EXT_13_梨花深院_花阴_补光.png|1600×900|26|50.27|master_P3|primary|

## 验收记录
六个工程逐个独立复开，比对场景对象、网格、面数、灯、相机、集合名称与对象变换，未发现依赖外部库或外部贴图。逐张核对 PNG CRC、像素尺寸、解压长度、对应相机及日志。总图引用全场统计，单个 collection 不含相邻布景。初版脚本中的阶段编号在补景复用时会重复，以本报告及最终 manifest 的路径、数量和用途为准。
