# 生图会话 · 开场指令 S01 批次 4/6（D1 EP01 首帧 · 3 张）

你是西厢记 21 集工作流的生成执行方。本批做 **3 张** EP01《佛殿惊艳》S01 崔寓正厅·晨 D1 写实首帧，每张各调 1 次 `image-generator` 子代理的 `generate_image`（共 3 次）。产物名见各 Shot 节，**逐字按指定文件名复制/命名落盘**到 `00_全剧/drafts/D1_EP01/`（草稿，`approved_by: null`，不进 `approved/`）。**禁止改动或覆盖任何已有文件**。

## 输入与纪律（每张相同）

1. **Prompt 逐字** = 对应 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head`（1392 字符）→ 空行 → 同锁 `global_style_tail`（243 字符）。不改写、不增删、不重排、不缩句、不加其它覆盖行或 Aspect 行。

2. **参考图按 `ImagePaths` 顺序逐张传入**：Image 1 = 本镜白模结构态静帧（构图／机位／比例／光第一权威）；Image 2 = 正厅场母版（只取材质与陈设，不取构图）；Image 3（及 4）= 说话／情绪主体头像卡。每张的绝对路径见各 Shot 节。

3. `AspectRatio = "16:9"`。画幅以 16:9 为准，不升 2K。

4. **通道（用户 2026-12-27 12:26 已授权按 L2 规则切 API）**：每张先走内置 `image-generator`；只有内置返回**不可用类原始报错**（HTTP 429／5h 冷却／quota／HTTP 503 等）才读 `_ledger/API_回退包_v1.md`，把**本批剩余张数**按可用性规则走 API（`aspect_ratio="16:9"`、`image_size="1K"`、同序 `ref_images`），并把切换记录（时间／原始报错全文／已完成与剩余张数／授权依据＝用户 12-27 12:26 批准 L2／切换后模型与档位）追加到 `_ledger/生图路由账本.md`。**不得**为审美／提速／升档提前切 API；若内置一次成功，下一张仍走内置；下一批重新从内置试。

5. 不要自判合格；每张照实回报客观画面：人数、人物在画面中的位置占比、陈设、光向、有无文字／穿帮、画幅与尺寸。

## Shot A · S01-C11-P1

- 提示词来源：`EP01/drafts/D3_提示词包_第三批_v1.md` L167｜拼接后字符数 3524｜sha256 前16 `43ec9a4369231c3e`

- `ImagePaths`（按序）：

  - Image 1（白模结构态静帧）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\renders_T4_EP01_S01逐镜白模\WM-S01-A_中景_老夫人案与盏.png`

  - Image 2（正厅场母版）：`D:\漫剧\03_西厢记\资产\02_场景\崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg`

  - Image 3（头像卡）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_老夫人.jpg`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C11-P1_首帧_01.jpg`


~~~~text
One camera setup, a medium shot inside the main hall of a Tang-era residence, morning — 35mm equivalent, camera on the matriarch's own side and slightly low, locked off. Image 1 is a LIT colour-coded mannequin blocking render: it fixes her place, upright seated pose, scale and the light. Image 2 is the empty scene master of the same hall: the four-panel screen behind her, the round-backed chair, the black-lacquer table with a celadon cup, ivory plaster with earth-red dado, the open timber roof and the east window lattice. Rebuild it as the real hall of Image 2, replacing the deep-purple mannequin with the real woman mapped below, same seat, pose, facing and size.

Mapping: the deep-purple figure seated upright at centre behind the black-lacquer table = the widowed matriarch of sixty (face: image 3): square face, high brow ridge, slightly drooping eyelids, a small dark-brown mole at the tail of her left eyebrow (screen right), deep nasolabial lines; silver-streaked hair in a high bun with a dark jade pin and a gold hairpin; deep purple and dark bronze crane-brocade long robe under a dark sleeveless overcoat. She sits straight-backed, her right hand resting on the table beside the celadon cup, her gaze passing the maid and going to the door off-frame on the camera side, lips closed.

Scene and light exactly as Image 2; the light exactly as Image 1: warm low morning sun from screen right across her cheek and the tabletop, the single brightest area in frame; the screen behind her and the left of frame in clean transparent warm-grey shade; one sun only, no fill.
Moment: the instant before she gives the order — gaze passing the maid toward the door off-frame, lips closed. Exactly one person in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.
```
- **P-C 视频**（element2video，干声 `E3a_EP01_S01-C11-P1.wav`，5.0 s）

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## Shot B · S01-C12-P1

- 提示词来源：`EP01/drafts/D3_提示词包_第三批_v1.md` L184｜拼接后字符数 3388｜sha256 前16 `7fae72e0c2f61a5f`

- `ImagePaths`（按序）：

  - Image 1（白模结构态静帧）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\renders_T4_EP01_S01逐镜白模\WM-S01-D_中景_门内红娘.png`

  - Image 2（正厅场母版）：`D:\漫剧\03_西厢记\资产\02_场景\崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg`

  - Image 3（头像卡）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_红娘.jpg`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C12-P1_首帧_01.jpg`


~~~~text
One camera setup, a medium shot inside the main hall looking toward the inner doorway, morning — 28mm equivalent, camera at standing eye level a few paces inside the hall, locked off. Image 1 is a LIT colour-coded mannequin blocking render: it fixes her place, standing pose, scale and the light. Image 2 is the empty scene master of the same hall: the inner doorway with its dark timber frame and a pale door panel behind her, grey plaster walls, the worn stone threshold and the brick floor. Rebuild it as the real hall of Image 2, replacing the coral-red mannequin with the real young woman mapped below, same place, pose, facing and size.

Mapping: the coral-red figure, three-quarter length, at centre in the doorway = the maidservant of seventeen (face: image 3): round face with dimples, a small dark mole on her right earlobe (screen left), eyes bright; twin top-buns tied with red silk ribbons and a thin fringe of loose hair at the forehead; coral-orange-red brocade short jacket over a cream pleated skirt, an embroidered sachet at her waist. She stands at the threshold with her arms at her sides, eyes on the matriarch off-frame toward the camera side, lips closed.

Scene and light exactly as Image 2; the light exactly as Image 1: soft warm morning light from the east window off-frame at screen left catching her cheek and coral shoulder, the plaster and door panel behind her in clean shade; one sun only, no fill.
Moment: the instant before she answers — standing at the threshold, eyes on the matriarch toward the camera side, lips closed. Exactly one person in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.
```
- **P-C 视频**（element2video，干声 `E3a_EP01_S01-C12-P1.wav`，2.0 s）

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## Shot C · S01-C13-P1

- 提示词来源：`EP01/drafts/D3_提示词包_第三批_v1.md` L201｜拼接后字符数 3384｜sha256 前16 `6a3aca636853c7e1`

- `ImagePaths`（按序）：

  - Image 1（白模结构态静帧）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\renders_T4_EP01_S01逐镜白模\WM-S01-D2_中景_红娘转身行礼.png`

  - Image 2（正厅场母版）：`D:\漫剧\03_西厢记\资产\02_场景\崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg`

  - Image 3（头像卡）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_红娘.jpg`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C13-P1_首帧_01.jpg`


~~~~text
One camera setup, a medium shot inside the main hall looking toward the inner doorway, morning — 28mm equivalent, camera at standing eye level a few paces inside the hall, locked off. Image 1 is a LIT colour-coded mannequin blocking render: it fixes her place, turned pose, scale and the light. Image 2 is the empty scene master of the same hall: the inner doorway with its dark timber frame and a pale door panel behind her, grey plaster walls, the worn stone threshold and the brick floor. Rebuild it as the real hall of Image 2, replacing the coral-red mannequin with the real young woman mapped below, same place, pose, facing and size.

Mapping: the coral-red figure, three-quarter length, at centre, caught in a half-turn toward the inner room at screen left, hands folded at her waist in a small bow = the maidservant of seventeen (face: image 3): round face with dimples, a small dark mole on her right earlobe (screen left), eyes bright; twin top-buns tied with red silk ribbons and a thin fringe of loose hair at the forehead; coral-orange-red brocade short jacket over a cream pleated skirt, an embroidered sachet at her waist. Her eyes are lowered in the bow, lips closed.

Scene and light exactly as Image 2; the light exactly as Image 1: soft warm morning light from the east window off-frame at screen left catching her cheek and coral shoulder, the plaster and door panel behind her in clean shade; one sun only, no fill.
Moment: the instant before she calls — the small bow held, turned toward the inner room at screen left, lips closed. Exactly one person in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.
```
- **P-C 视频**（element2video，干声 `E3a_EP01_S01-C13-P1.wav`，5.0 s）

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## 回报（逐 Shot 一节）

通道（内置／是否切 API）→ 实际传参核验（Prompt 拼接后字符数／sha 前16、`ImagePaths` 顺序与张数、`ImageName`）→ 产物路径／尺寸／字节／sha256 → 用量或原始报错全文 → 客观画面说明。完成后即止。
