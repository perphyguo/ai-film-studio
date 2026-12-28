# 生图会话 · 开场指令 · EP01 S01 P0 返工 v3 · 同机位组 1（1 张）

用户 2026-12-27 15:12 已明确批准 P0 7 张返工。本组为**同机位组调度单元**，全部走内置 `image-generator`（参考图均 ≤3 张，100% 适配内置）。

## 通道与纪律

1. Prompt 逐字使用各 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head` → 空行 → `global_style_tail`；不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入，执行方不得再拼接。

2. 参考图严格按 `ImagePaths` 顺序传入；`AspectRatio="16:9"`，不升 2K。

3. **同机位组连续执行、禁止半路切 API**：遇内置 HTTP 503/429 等不可用类原始报错，退避 2–5 分钟后重试，最多 3 次；仍失败则**暂停本组并回报原始报错全文**，不得因单张报错把本组剩余张数半路切往 API。仅内置持续不可用时才由总控另行裁定整组切换并重新过组内验收。

4. 不覆盖任何已有文件；产物落指定 `v3` 文件名、草稿 `approved_by: null`、不进 `approved/`。

5. 不要自判合格；逐 Shot 照实回报通道、原始报错或用量、传参核验（Prompt 字符数／sha 前16、`ImagePaths` 顺序与张数）、产物路径／尺寸／字节／sha256、客观画面（人物位置、门窗／地毡／垂幔、光斑方位、地面砖型、道具黑名单检出、有无文字）。完成后即止。

## Shot A · S01-C08-P1

- 拼接后字符数 3663｜sha256 前16 `7835dc5df6a7496d`

- `ImagePaths`（按序）：

  - Image 1：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C07-P1_首帧_01.jpg`

  - Image 2：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\renders_T4_EP01_S01逐镜白模\WM-S01-C_特写_指尖与盏边.png`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C08-P1_首帧_v3.jpg`


~~~~text
IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):
Image 1 = SCENE, CAMERA, LIGHT & HAND-CUP LOCK (HIGHEST PRIORITY, verified C07-P1 anchor). Inherit exactly: the 55mm table-height extreme close-up, the polished black-lacquer table edge, the single lidless celadon cup at its locked position, the RIGHT hand of the matriarch entering from screen left with one deep-purple crane-brocade cuff at the left edge, the striped woven rug and large square stone flagstones far out of focus behind, and warm low morning sun from screen right laying a soft bright edge along the knuckles and the celadon rim with the rest of the lacquer in warm-grey shade.
Image 2 = FINGERTIP POSE SILHOUETTE ONLY (LOWEST PRIORITY): take only the fingertip contact at the cup rim; ignore the flat unlit mannequin colours and absence of real shadows.
CONFLICT RULE: Image 1 is the absolute authority for scene, camera, light, left/right hand and cup; Image 2 contributes fingertip placement only.

KEEP UNCHANGED from Image 1: camera position and 55mm crop, table edge, the single lidless celadon cup, the RIGHT hand only (never the left hand), the deep-purple crane-brocade cuff at screen left, warm low morning sun from screen right, one sun only, no fill.
CHANGE ONLY: the index and middle fingertips have just come to rest lightly on the rim of the celadon cup; a faint thread of steam rises from the tea.

Character mapping: The hand is the RIGHT hand of the widowed matriarch of sixty, a woman's hand of sixty with fine dry skin and neatly kept nails; only the wrist and one cuff of deep purple crane-brocade appear, nothing else of her is in frame.

Moment: the fingertips have just come to rest on the rim.

PROP BLACKLIST: ONLY one lidless celadon teacup on the matriarch's black-lacquer table; NO covered jar, NO cup on the floor, NO extra tables, NO low tea tables, NO floor cushions, NO brass lamp stands, NO small blue-grey brick floor, NO wall lanterns, NO people other than those specified, NO text, NO subtitles, NO watermark, NO borders.

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## 回报（逐 Shot 一节）
通道 → 传参核验 → 产物信息 → 客观画面描述 → 原始报错或用量。
