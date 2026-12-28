# 生图会话 · 开场指令 S01 批次 1/6（D1 EP01 首帧 · 3 张）

你是西厢记 21 集工作流的生成执行方。本批做 **3 张** EP01《佛殿惊艳》S01 崔寓正厅·晨 D1 写实首帧，每张各调 1 次 `image-generator` 子代理的 `generate_image`（共 3 次）。产物名见各 Shot 节，**逐字按指定文件名复制/命名落盘**到 `00_全剧/drafts/D1_EP01/`（草稿，`approved_by: null`，不进 `approved/`）。**禁止改动或覆盖任何已有文件**。

## 输入与纪律（每张相同）

1. **Prompt 逐字** = 对应 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head`（1392 字符）→ 空行 → 同锁 `global_style_tail`（243 字符）。不改写、不增删、不重排、不缩句、不加其它覆盖行或 Aspect 行。

2. **参考图按 `ImagePaths` 顺序逐张传入**：Image 1 = 本镜白模结构态静帧（构图／机位／比例／光第一权威）；Image 2 = 正厅场母版（只取材质与陈设，不取构图）；Image 3（及 4）= 说话／情绪主体头像卡。每张的绝对路径见各 Shot 节。

3. `AspectRatio = "16:9"`。画幅以 16:9 为准，不升 2K。

4. **通道（用户 2026-12-27 12:26 已授权按 L2 规则切 API）**：每张先走内置 `image-generator`；只有内置返回**不可用类原始报错**（HTTP 429／5h 冷却／quota／HTTP 503 等）才读 `_ledger/API_回退包_v1.md`，把**本批剩余张数**按可用性规则走 API（`aspect_ratio="16:9"`、`image_size="1K"`、同序 `ref_images`），并把切换记录（时间／原始报错全文／已完成与剩余张数／授权依据＝用户 12-27 12:26 批准 L2／切换后模型与档位）追加到 `_ledger/生图路由账本.md`。**不得**为审美／提速／升档提前切 API；若内置一次成功，下一张仍走内置；下一批重新从内置试。

5. 不要自判合格；每张照实回报客观画面：人数、人物在画面中的位置占比、陈设、光向、有无文字／穿帮、画幅与尺寸。

## Shot A · S01-C04-P1

- 提示词来源：`EP01/drafts/D3_提示词包_第三批_v1.md` L82｜拼接后字符数 3498｜sha256 前16 `e01ad6e54633fc26`

- `ImagePaths`（按序）：

  - Image 1（白模结构态静帧）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\renders_T4_EP01_S01逐镜白模\WM-S01-B_近景_老夫人胸口至上.png`

  - Image 2（正厅场母版）：`D:\漫剧\03_西厢记\资产\02_场景\崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg`

  - Image 3（头像卡）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_老夫人.jpg`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C04-P1_首帧_01.jpg`


~~~~text
One camera setup, a close shot at three-quarter angle inside the main hall of a Tang-era residence, morning — 40mm equivalent, camera on the matriarch's own side and slightly low, locked off. Image 1 is a LIT colour-coded mannequin blocking render: it fixes her place, upright seated pose, scale and the light. Image 2 is the empty scene master of the same hall: the four-panel screen behind her, the black-lacquer table with a celadon cup, ivory plaster with earth-red dado, the east window lattice blurred at screen right. Rebuild it as the real hall of Image 2, replacing the deep-purple mannequin with the real woman mapped below, same seat, pose, facing and size.

Mapping: the deep-purple figure, chest-up, at centre of the frame, facing three-quarters toward the camera = the widowed matriarch of sixty (face: image 3): square face, high brow ridge, slightly drooping eyelids, a small dark-brown mole at the tail of her left eyebrow (screen right), deep nasolabial lines; silver-streaked hair in a high bun with a dark jade pin and a gold hairpin; deep purple and dark bronze crane-brocade long robe under a dark sleeveless overcoat. She sits straight-backed, both hands resting at the celadon cup on the table edge at the bottom of frame, eyes steady on the camera side, lips just parted.

Scene and light exactly as Image 2; the light exactly as Image 1: warm low morning sun from screen right across her cheek and knuckles, the single brightest note in frame; the screen side and the left of frame in clean transparent warm-grey shade; no fill, no second source.
Moment: the instant the long account begins — eyes steady on the camera side, lips just parted. Exactly one person in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.
```
- **P-C 视频**（element2video，干声 `E3a_EP01_S01-C04-P1.wav`，9.0 s）

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## Shot B · S01-C04-P2

- 提示词来源：`EP01/drafts/D3_提示词包_第三批_v1.md` L99｜拼接后字符数 3497｜sha256 前16 `b64fcbeb7192a645`

- `ImagePaths`（按序）：

  - Image 1（白模结构态静帧）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\renders_T4_EP01_S01逐镜白模\WM-S01-B_近景_老夫人胸口至上.png`

  - Image 2（正厅场母版）：`D:\漫剧\03_西厢记\资产\02_场景\崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg`

  - Image 3（头像卡）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_老夫人.jpg`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C04-P2_首帧_01.jpg`


~~~~text
One camera setup, a close shot at three-quarter angle inside the main hall of a Tang-era residence, morning — 40mm equivalent, camera on the matriarch's own side and slightly low, locked off. Image 1 is a LIT colour-coded mannequin blocking render: it fixes her place, upright seated pose, scale and the light. Image 2 is the empty scene master of the same hall: the four-panel screen behind her, the black-lacquer table with a celadon cup, ivory plaster with earth-red dado, the east window lattice blurred at screen right. Rebuild it as the real hall of Image 2, replacing the deep-purple mannequin with the real woman mapped below, same seat, pose, facing and size.

Mapping: the deep-purple figure, chest-up, at centre of the frame, facing three-quarters toward the camera = the widowed matriarch of sixty (face: image 3): square face, high brow ridge, slightly drooping eyelids, a small dark-brown mole at the tail of her left eyebrow (screen right), deep nasolabial lines; silver-streaked hair in a high bun with a dark jade pin and a gold hairpin; deep purple and dark bronze crane-brocade long robe under a dark sleeveless overcoat. She sits straight-backed, both hands resting at the celadon cup on the table edge at the bottom of frame, eyes lowered a little and not lifted, chin level, lips closed.

Scene and light exactly as Image 2; the light exactly as Image 1: warm low morning sun from screen right across her cheek and knuckles, the single brightest note in frame; the screen side and the left of frame in clean transparent warm-grey shade; no fill, no second source.
Moment: the instant she goes on — eyes lowered a little, chin level, lips closed. Exactly one person in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.
```
- **P-C 视频**（element2video，干声 `E3a_EP01_S01-C04-P2.wav`，6.5 s）

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## Shot C · S01-C05-P1

- 提示词来源：`EP01/drafts/D3_提示词包_v1.md` L57｜拼接后字符数 3078｜sha256 前16 `1044d4b4c2549cfd`

- `ImagePaths`（按序）：

  - Image 1（白模结构态静帧）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\renders_T4_EP01_S01逐镜白模\WM-S01-B_近景_老夫人胸口至上.png`

  - Image 2（正厅场母版）：`D:\漫剧\03_西厢记\资产\02_场景\崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg`

  - Image 3（头像卡）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_老夫人.jpg`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C05-P1_首帧_01.jpg`


~~~~text
One camera setup, a close shot inside the same main hall, same morning sun. Image 1 is a LIT colour-coded mannequin blocking render for this closer framing: it fixes her head and her cup-holding hand and the light. Image 2 is the empty scene master of the hall used only for its background: ivory plaster, earth-red dado, the dark timber lattice of the east window at screen right going softly out of focus, the edge of the four-panel screen behind her. Rebuild it as the real hall.

Mapping: the deep-purple figure, chest-up, at left-of-centre of the close frame = the widowed matriarch of sixty (face: image 3): square face, high brow ridge, slightly drooping eyelids, a small dark-brown mole at the tail of her left eyebrow (screen right), deep nasolabial lines; silver-streaked high bun with dark jade pin and gold hairpin; deep purple and dark bronze crane-brocade robe under a dark sleeveless overcoat. She sits straight-backed, a celadon cup held in both hands resting on the table edge at the lower right of frame, eyelids lowered, lips loosely closed.

Scene and light exactly as Image 2; the light exactly as Image 1: warm morning key from screen right across her cheek and knuckles — the brightest thing in frame — the left of frame in clean transparent warm-grey shade from the screen behind her; no fill, no second source.

Moment: she is quiet; only her breath is moving. No text, no subtitles, no watermark.
```
- **P-B 尾帧**

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## 回报（逐 Shot 一节）

通道（内置／是否切 API）→ 实际传参核验（Prompt 拼接后字符数／sha 前16、`ImagePaths` 顺序与张数、`ImageName`）→ 产物路径／尺寸／字节／sha256 → 用量或原始报错全文 → 客观画面说明。完成后即止。
