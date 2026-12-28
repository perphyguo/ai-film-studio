# 生图会话 · 开场指令 · EP01 S01 P0 返工 v3 · 同机位组 2（2 张）

用户 2026-12-27 15:12 已明确批准 P0 7 张返工。本组为**同机位组调度单元**，全部走内置 `image-generator`（参考图均 ≤3 张，100% 适配内置）。

## 通道与纪律

1. Prompt 逐字使用各 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head` → 空行 → `global_style_tail`；不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入，执行方不得再拼接。

2. 参考图严格按 `ImagePaths` 顺序传入；`AspectRatio="16:9"`，不升 2K。

3. **同机位组连续执行、禁止半路切 API**：遇内置 HTTP 503/429 等不可用类原始报错，退避 2–5 分钟后重试，最多 3 次；仍失败则**暂停本组并回报原始报错全文**，不得因单张报错把本组剩余张数半路切往 API。仅内置持续不可用时才由总控另行裁定整组切换并重新过组内验收。

4. 不覆盖任何已有文件；产物落指定 `v3` 文件名、草稿 `approved_by: null`、不进 `approved/`。

5. 不要自判合格；逐 Shot 照实回报通道、原始报错或用量、传参核验（Prompt 字符数／sha 前16、`ImagePaths` 顺序与张数）、产物路径／尺寸／字节／sha256、客观画面（人物位置、门窗／地毡／垂幔、光斑方位、地面砖型、道具黑名单检出、有无文字）。完成后即止。

## Shot A · S01-C09-P1

- 拼接后字符数 4509｜sha256 前16 `c1b7970e08041cf9`

- `ImagePaths`（按序）：

  - Image 1：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C01-P1_首帧_02.jpg`

  - Image 2：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_老夫人.jpg`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C09-P1_首帧_v3.jpg`


~~~~text
IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):
Image 1 = SCENE, CAMERA, LIGHT & CHARACTER LOCK (HIGHEST PRIORITY, verified A camera anchor). Inherit exactly: the 35mm medium shot slightly low on the matriarch's own side, the four-panel floral screen filling the central background, the round-backed folding chair and black-lacquer table, ivory lime-washed plaster with earth-red dado, large square stone flagstones and the striped woven rug, the matriarch's seat, upright scale, facing, silver-streaked high bun with dark jade pin and gold hairpin, deep purple and dark bronze crane-brocade robe under a dark sleeveless overcoat, and warm low morning sun from screen right across her cheek and the tabletop with clean transparent warm-grey shade on the screen side and left of frame. IGNORE the covered jar and extra lidded bowl on Image 1's table: only ONE lidless celadon teacup is permitted.
Image 2 = FACE IDENTITY LOCK ONLY (LOWEST PRIORITY): take only the face identity of the sixty-year-old widowed matriarch; ignore its background, lighting, pose and costume.
CONFLICT RULE: Image 1 is the absolute authority for scene, camera, light, costume and composition; Image 2 supplies face identity only.

KEEP UNCHANGED from Image 1: camera angle and medium-shot crop, four-panel screen, chair, table, the matriarch's upright seated position and scale, costume and hairstyle, warm low morning sun from screen right, one sun only, no fill, no frontal flash.
CHANGE ONLY: the tabletop shows exactly one lidless celadon teacup (remove Image 1's covered jar and lidded bowl), and the head/gaze/mouth phase stated below. Do not widen the frame or add roof beams, window lattice or doorway in frame.

Character mapping: the seated figure at centre behind the black-lacquer table = the widowed matriarch of sixty (face: Image 2): square face, high brow ridge, slightly drooping eyelids, a small dark-brown mole at the tail of her left eyebrow (screen right), deep nasolabial lines; silver-streaked hair in a high bun with a dark jade pin and a gold hairpin; deep purple and dark bronze crane-brocade long robe under a dark sleeveless overcoat. She sits straight-backed, her right hand resting on the table beside the celadon cup, eyes turned toward the door off-frame on the camera side, lips closed.

Moment: the instant before she calls — eyes turned toward the door off-frame on the camera side, lips closed. Exactly one person in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.

PROP BLACKLIST: ONLY one lidless celadon teacup on the matriarch's black-lacquer table; NO covered jar, NO cup on the floor, NO extra tables, NO low tea tables, NO floor cushions, NO brass lamp stands, NO small blue-grey brick floor, NO wall lanterns, NO people other than those specified, NO text, NO subtitles, NO watermark, NO borders.

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## Shot B · S01-C11-P1

- 拼接后字符数 4530｜sha256 前16 `a5b927f767866f70`

- `ImagePaths`（按序）：

  - Image 1：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C01-P1_首帧_02.jpg`

  - Image 2：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_老夫人.jpg`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C11-P1_首帧_v3.jpg`


~~~~text
IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):
Image 1 = SCENE, CAMERA, LIGHT & CHARACTER LOCK (HIGHEST PRIORITY, verified A camera anchor). Inherit exactly: the 35mm medium shot slightly low on the matriarch's own side, the four-panel floral screen filling the central background, the round-backed folding chair and black-lacquer table, ivory lime-washed plaster with earth-red dado, large square stone flagstones and the striped woven rug, the matriarch's seat, upright scale, facing, silver-streaked high bun with dark jade pin and gold hairpin, deep purple and dark bronze crane-brocade robe under a dark sleeveless overcoat, and warm low morning sun from screen right across her cheek and the tabletop with clean transparent warm-grey shade on the screen side and left of frame. IGNORE the covered jar and extra lidded bowl on Image 1's table: only ONE lidless celadon teacup is permitted.
Image 2 = FACE IDENTITY LOCK ONLY (LOWEST PRIORITY): take only the face identity of the sixty-year-old widowed matriarch; ignore its background, lighting, pose and costume.
CONFLICT RULE: Image 1 is the absolute authority for scene, camera, light, costume and composition; Image 2 supplies face identity only.

KEEP UNCHANGED from Image 1: camera angle and medium-shot crop, four-panel screen, chair, table, the matriarch's upright seated position and scale, costume and hairstyle, warm low morning sun from screen right, one sun only, no fill, no frontal flash.
CHANGE ONLY: the tabletop shows exactly one lidless celadon teacup (remove Image 1's covered jar and lidded bowl), and the head/gaze/mouth phase stated below. Do not widen the frame or add roof beams, window lattice or doorway in frame.

Character mapping: the seated figure at centre behind the black-lacquer table = the widowed matriarch of sixty (face: Image 2): square face, high brow ridge, slightly drooping eyelids, a small dark-brown mole at the tail of her left eyebrow (screen right), deep nasolabial lines; silver-streaked hair in a high bun with a dark jade pin and a gold hairpin; deep purple and dark bronze crane-brocade long robe under a dark sleeveless overcoat. She sits straight-backed, her right hand resting on the table beside the celadon cup, her gaze passing the maid and going to the door off-frame on the camera side, lips closed.

Moment: the instant before she gives the order — gaze passing the maid toward the door off-frame, lips closed. Exactly one person in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.

PROP BLACKLIST: ONLY one lidless celadon teacup on the matriarch's black-lacquer table; NO covered jar, NO cup on the floor, NO extra tables, NO low tea tables, NO floor cushions, NO brass lamp stands, NO small blue-grey brick floor, NO wall lanterns, NO people other than those specified, NO text, NO subtitles, NO watermark, NO borders.

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## 回报（逐 Shot 一节）
通道 → 传参核验 → 产物信息 → 客观画面描述 → 原始报错或用量。
