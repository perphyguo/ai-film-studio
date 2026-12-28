# 普救寺　｜　镜头与资产使用
approved_by = null

优先看 renders/CONTACT_EXT_FINAL.jpg、renders/CONTACT_INT_FINAL.jpg。按行从左到右的源图顺序在 logs/final_order.json。manifest.json 的 units 给出 28 个单元的推荐工程和主图，shots 记录每一帧实际工程、生成器、相机和渲染秒数。相同名称以相对路径区分。初版 CONTACT_EXT.jpg 中书院闲阶被树挡住，弃用；改看 renders/P3/EXT_11_西厢崔寓_书院闲阶.png。

## 打开与切换
- 室外用 assets/pujuesi_master_P3.blend，单位米，+X 东、+Y 北。相机在对应集合内。山门与角门扇以轴为原点，Z 欧拉角按物体自定义属性 closed_Z、open_Z 切换，角度为弧度。可单独平移“香桌 · 三愿”网格，近光灯要另移。
- 室内用 assets/pujuesi_interiors_P3.blend。12 间均以各自室心为原点，默认只显示 INT_01；关闭上间、开启目标 collection 的视口和渲染开关，设置对应同名相机。也可在 Blender 文本编辑器打开 scripts/switch_camera.py，在编辑器缓冲区把 ID 设为单元编号、CAMERA 设为可选机位名后运行。厨房为 INT_10 的第二景，原点在 (32,0,0)。
- 近拍佛像及法会选 assets/pujuesi_ritual.blend，含 INT_01 和 INT_11。书窗选 assets/pujuesi_window.blend，南窗补片默认隐藏，打开可封孔，七弦琴随场景带入。近景工程独立，别把同房多个版本叠在一起。夜光、案焦和补光覆盖在渲染脚本中，直接打开工程是日景状态。
- assets/pujuesi_master.blend 和 assets/pujuesi_interiors.blend 是首轮工程。后续版本保留根文件，不覆盖。角度、拍摄光量与个别摆位有差别，按 shots[].blend 取对应版本。

## 本地复现
仅需 Blender 5.2 与 Python 3。构建脚本通过自身目录定位 out，不依赖当前工作路径。重复构建需用全新的兄弟任务目录下的 out，保持原条目不动，复制 scripts 并预建 assets、renders、renders/P3、logs、tmp/proofs。室外重建要让新任务与原 raw_research_20261228_clay_dedup 目录同级。程序只读依赖其 bases/temple_scene_dedup.blend。craft.py 已抽取，无需再运行 extract.py。直接打开六份交付工程无需该依赖。设置 TEMP、TMP、CUDA_CACHE_PATH、BLENDER_USER_CONFIG、BLENDER_USER_SCRIPTS、BLENDER_USER_DATAFILES 到新 out/tmp 内各自目录。按下列顺序执行，命令前缀 B 表示本机 blender.exe -b --factory-startup --python-exit-code 1 -P。PowerShell 中需使用调用符 & 和引号内的完整程序路径。

```text
python -B scripts/plan.py
B scripts/build_master.py
B scripts/render.py -- master all
B scripts/contact.py -- EXT
B scripts/build_interiors.py
B scripts/render.py -- interiors main
B scripts/contact.py -- INT
B scripts/refine.py
B scripts/detail_render.py -- interiors_P3 INT_01_佛殿内 INT_04_西厢正厅 INT_06_莺莺闺房 INT_07_张生书院 INT_11_罗汉堂内 INT_02_法堂内 INT_05_内室后堂 INT_03_方丈内 INT_12_客堂 INT_08_下房 INT_09_僧房 INT-10
B scripts/detail_render.py -- interiors_P3 INT_01_佛殿内_夜课
B scripts/detail_render.py -- interiors_P3 INT_07_张生书院_理琴
B scripts/exterior_detail.py
B scripts/ext_render.py -- master_P3 EXT_11_西厢崔寓_书院闲阶 EXT-00 EXT_11_西厢崔寓_书院外 EXT_11_西厢崔寓_后窗夹道 EXT_11_西厢崔寓 EXT_11_西厢崔寓_厅前 EXT_02_中轴甬道与两廊_晨钟 EXT_13_梨花深院_花阴 EXT_13_梨花深院_月下香案
B scripts/reframe.py -- master_P3 EXT_11_西厢崔寓_后窗夹道 EXT_11_西厢崔寓_厅前 EXT_13_梨花深院_花阴
B scripts/ritual.py
B scripts/ritual_render.py -- ritual main INT_01_佛殿内_夜课
B scripts/window.py
B scripts/window_render.py -- window INT_07_张生书院_润纸窥窗 INT_07_张生书院_七弦夜窗
B scripts/focus.py -- window INT_07_张生书院_润纸窥窗
B scripts/audit.py
B scripts/audit_window.py
python -B scripts/catalog.py
B scripts/final_contacts.py
python -B scripts/closeout.py
```

B 脚本每行均在新进程执行。初版室外可只跑所需主图，完整回放请保留全部镜头。初版废片也保留用于追溯。阶段脚本 checkpoint、inventory、curate、final_index、meter 为中间验证用途。构建用种子和程序材质，GPU 及降噪版本可能造成像素微差。PROGRESS 的起读时间与报告是此次制作记录，复演时计时基准应按实际环境理解。
