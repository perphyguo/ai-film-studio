# 生图会话 · 开场指令 · EP01 S01 P0 返工 v5 · 反打组 4 张（55–60% 全身＋石板站位）

用户 2026-12-27 18:15 明确批准「v5 重出四张」，修正 v4 景别 72–79% 过满与莺莺双脚落地毡违反 Gate 0 石板空带锁定。全部本地裁切 0 生成。

## 通道与纪律

1. Prompt 逐字使用各 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head` → 空行 → `global_style_tail`；不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入。

2. 参考图严格按 `ImagePaths` 顺序传入（每张 3 张）；`AspectRatio="16:9"`，不升 2K。Image 1 = Gate-0 Plate-D 石板站位裁切（最高权威）；Image 2 = 单人头像／双人 2 合 1 联卡（仅身份与服装）；Image 3 = 白模上半身姿态裁切（仅肩转与手势，不含地面与腿部尺度）。

3. 通道按内置 `image-generator`；遇 503 退避 2–5 分钟最多 3 次，遇 429 配额锁直接暂停并贴回原始报错全文，**禁止半路切 API**。

4. 不覆盖任何已有文件；产物落指定 `v5` 文件名、草稿 `approved_by: null`、不进 `approved/`。

5. 不要自判合格；逐 Shot 照实回报通道、原始报错或用量、传参核验（Prompt 字符数／sha 前16、`ImagePaths` 顺序与张数）、产物路径／尺寸／字节／sha256、客观画面（人物占画高比例、是否全身可见双脚、左右站位、双脚是否落石板带而非地毡、门窗／地毡／垂幔、光斑方位、地面砖型、有无文字）。完成后即止。

## Shot A · S01-C13-P1

- 拼接后字符数 5817｜sha256 前16 `aaa5ee2ebf09c4f5`

- `ImagePaths`（按序）：

  - Image 1：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\Plate-D_石板站位裁切_v1.jpg`

  - Image 2：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\face_refs\头像_红娘.jpg`

  - Image 3：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\POSE-S01-D2_上半身姿态裁切_v1.png`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C13-P1_首帧_v5.jpg`


~~~~text
IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):
Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D standing-band crop). FRAMING LOCK V5 (HARD): 28mm standing eye-level view centred on the doorway; dark timber lintel with a sliver of golden valance near the top edge, worn stone threshold at about two-thirds frame height, bare stone standing band just inside it, and the striped woven rug ending in the lower foreground closer to the camera than the women's feet. Show every standing figure FULL-LENGTH head-to-toe at about 55–60% of frame height (NEVER 70–80% oversized, NEVER 30–40% tiny wide shot); both pairs of feet must be clearly visible on the bare stone band between the threshold and the rug end, with a strip of the rug visible BELOW their feet. Inherit exactly: the centred rectangular dark timber doorway with two leaves swung fully open flat against the wall, the pale inner door panel beyond the right jamb, the worn stone threshold and bright sunlit courtyard with pale plaster wall and grey tile eaves; ivory lime-washed plaster with earth-red dado, exposed dark timber beams with continuous golden draped valances, large square weathered stone flagstones, the single long striped woven rug in ochre/rust/indigo bands ending about 9% of frame height before the threshold, the edge of one dark black-lacquer table with celadon vessels at screen left; the single low morning sun from the east latticed window now off-frame at screen left casting one soft lattice patch toward the left, and cool courtyard daylight rimming the doorway; clean transparent warm-grey shadows, no artificial fill or lamp.
Image 2 = CHARACTER IDENTITY & COSTUME LOCK ONLY (middle priority): the maidservant of seventeen, round face with dimples, a small dark mole on her right earlobe (screen left), twin top-buns tied with red silk ribbons and a thin fringe, coral-orange-red brocade short jacket over a cream pleated skirt with an embroidered sachet at the waist; ignore its background, pose and lighting.
Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY, upper-body crop with floor and legs removed): take ONLY the half-turn toward screen left with hands folded at the waist in a small bow; IGNORE its scale, camera distance, framing, lighting, mannequin colour and any implied floor or foot position.
CONFLICT RULE: Image 1 is the absolute authority for scene, camera, doorway, furnishing and light; Image 2 for face and costume only; Image 3 for pose silhouette only.

KEEP UNCHANGED from Image 1: 28mm standing eye-level medium shot looking toward the inner doorway, the exact doorway/valances/plaster/wall/flagstone/rug/table of Plate-D, the rug ending before the threshold, the light from screen left and cool courtyard rim.
CHANGE ONLY: place the maidservant alone at centre in the doorway, standing on the stone band between the threshold and the rug end, full-length head-to-toe figure filling about 55–60% of frame height, both feet on the bare stone band between the threshold and the rug end and never on the rug, turned roughly 30 degrees toward the inner room at screen left, hands folded at her waist in a small bow, eyes lowered, lips closed. Exactly one person in frame; no additional furniture, no rug extension, no floor cup.

Character mapping: She is the maidservant of seventeen (face and costume: Image 2), with a small dark mole on her right earlobe (screen left).

Moment: the instant before she calls — the small bow held, turned toward the inner room at screen left, lips closed. Exactly one person in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.

PROP BLACKLIST: On the matriarch's black-lacquer table in the A-camera group only: ONE lidless celadon teacup and NO covered jar there; the celadon vessels on the reverse-side black-lacquer table at screen left are Gate-0 approved and must be preserved exactly as in Gate-0 Plate-D; NO cup on the floor, NO extra tables, NO low tea tables, NO floor cushions, NO brass lamp stands, NO small blue-grey brick floor, NO wall lanterns, NO people other than those specified, NO text, NO subtitles, NO watermark, NO borders.

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## Shot B · S01-C14-P1

- 拼接后字符数 7537｜sha256 前16 `6813ccfbb0b10e5e`

- `ImagePaths`（按序）：

  - Image 1：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\Plate-D_石板站位裁切_v1.jpg`

  - Image 2：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\联卡_崔莺莺_红娘_v1.jpg`

  - Image 3：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\POSE-S01-E_上半身姿态裁切_v1.png`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C14-P1_首帧_v5.jpg`


~~~~text
IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):
Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D standing-band crop). FRAMING LOCK V5 (HARD): 28mm standing eye-level view centred on the doorway; dark timber lintel with a sliver of golden valance near the top edge, worn stone threshold at about two-thirds frame height, bare stone standing band just inside it, and the striped woven rug ending in the lower foreground closer to the camera than the women's feet. Show every standing figure FULL-LENGTH head-to-toe at about 55–60% of frame height (NEVER 70–80% oversized, NEVER 30–40% tiny wide shot); both pairs of feet must be clearly visible on the bare stone band between the threshold and the rug end, with a strip of the rug visible BELOW their feet. Inherit exactly: the centred rectangular dark timber doorway with two leaves swung fully open flat against the wall, the pale inner door panel beyond the right jamb, the worn stone threshold and bright sunlit courtyard with pale plaster wall and grey tile eaves; ivory lime-washed plaster with earth-red dado, exposed dark timber beams with continuous golden draped valances, large square weathered stone flagstones, the single long striped woven rug in ochre/rust/indigo bands ending about 9% of frame height before the threshold, the edge of one dark black-lacquer table with celadon vessels at screen left; the single low morning sun from the east latticed window now off-frame at screen left casting one soft lattice patch toward the left, and cool courtyard daylight rimming the doorway; clean transparent warm-grey shadows, no artificial fill or lamp.
Image 2 = 2-IN-1 CHARACTER IDENTITY LOCK (middle priority): LEFT half of Image 2 = the young noblewoman of nineteen (Cui Yingying, oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right), high cloud chignon with white jade hairpin and pearl-tassel buyao, ivory-white and champagne-gold chest-high ruqun with sheer silk shawl); RIGHT half of Image 2 = her maidservant of seventeen (Hongniang, round face with dimples, a small dark mole on her right earlobe (screen left), twin top-buns tied with red silk ribbons, coral-orange-red brocade short jacket over cream pleated skirt with embroidered sachet). LEFT half is ALWAYS Cui Yingying and RIGHT half is ALWAYS Hongniang; ignore the grey studio background and flat frontal lighting of Image 2.
Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY, upper-body crop with floor and legs removed): take ONLY the two-figure shoulder blocking and the maid's stance; IGNORE its scale, camera distance, framing, lighting, mannequin colours and any implied floor or foot position.
CONFLICT RULE: Image 1 is absolute for scene, camera, doorway, furnishing and light; Image 2 only for the two women's face, hair and costume; Image 3 only for blocking.

KEEP UNCHANGED from Image 1: the exact doorway, valances, ivory plaster with earth-red dado, large square stone flagstones, striped woven rug ending about 9% of frame height before the threshold, the edge of the left black-lacquer table with celadon vessels, and the light—cool morning daylight from the open door behind them rimming their shoulders, room side in clean warm-grey shade, one soft window patch on the floor toward screen left, no lamp, no fill.
CAMERA: 28mm equivalent at chest height inside the room looking back at the doorway; use Image 1's doorway position, structure and light only, cropping vertically to chest-height framing—never invent a different doorway.
FRAMING LOCK V5 (HARD): full head-to-toe figures at about 55–60% of frame height, both pairs of feet clearly visible; no 70–80% oversized full-frame render, no 30–40% wide shot, no cropped legs.
STANDING LOCK (Gate 0): both women stand on the stone band between the threshold and the rug end, one step inside the door; Cui Yingying at left of centre, Hongniang half a pace behind her at screen right; never swap their left/right positions, never put them on the rug, never add a floor cup. BOTH pairs of feet must land on the bare stone band, NEVER on the striped rug; the rug lies closer to the camera than their shoes.

Character mapping: the figure at left of centre, a step ahead, facing into the room = the young noblewoman of nineteen (face: LEFT half of Image 2): oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right); high cloud chignon with a white jade hairpin and pearl-tassel buyao, two fine strands at the temples; ivory-white and champagne-gold chest-high ruqun with a sheer silk shawl, face barely painted, a spray of white pear blossom held low in her right hand. The figure half a pace behind her shoulder at screen right = her maidservant of seventeen (face: RIGHT half of Image 2): round face with dimples, a small dark mole on her right earlobe (screen left); twin top-buns tied with red silk ribbons and a thin fringe; coral-orange-red brocade short jacket over a cream pleated skirt, embroidered sachet at the waist. Both stand still just inside the door, eyes on the room ahead of them.

Moment: they have just come in and stopped; nothing moves. Exactly two people in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.

PROP BLACKLIST: On the matriarch's black-lacquer table in the A-camera group only: ONE lidless celadon teacup and NO covered jar there; the celadon vessels on the reverse-side black-lacquer table at screen left are Gate-0 approved and must be preserved exactly as in Gate-0 Plate-D; NO cup on the floor, NO extra tables, NO low tea tables, NO floor cushions, NO brass lamp stands, NO small blue-grey brick floor, NO wall lanterns, NO people other than those specified, NO text, NO subtitles, NO watermark, NO borders.

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## Shot C · S01-C15-P1

- 拼接后字符数 7528｜sha256 前16 `bfd36d84a5b00741`

- `ImagePaths`（按序）：

  - Image 1：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\Plate-D_石板站位裁切_v1.jpg`

  - Image 2：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\联卡_崔莺莺_红娘_v1.jpg`

  - Image 3：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\POSE-S01-F_上半身姿态裁切_v1.png`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C15-P1_首帧_v5.jpg`


~~~~text
IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):
Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D standing-band crop). FRAMING LOCK V5 (HARD): 28mm standing eye-level view centred on the doorway; dark timber lintel with a sliver of golden valance near the top edge, worn stone threshold at about two-thirds frame height, bare stone standing band just inside it, and the striped woven rug ending in the lower foreground closer to the camera than the women's feet. Show every standing figure FULL-LENGTH head-to-toe at about 55–60% of frame height (NEVER 70–80% oversized, NEVER 30–40% tiny wide shot); both pairs of feet must be clearly visible on the bare stone band between the threshold and the rug end, with a strip of the rug visible BELOW their feet. Inherit exactly: the centred rectangular dark timber doorway with two leaves swung fully open flat against the wall, the pale inner door panel beyond the right jamb, the worn stone threshold and bright sunlit courtyard with pale plaster wall and grey tile eaves; ivory lime-washed plaster with earth-red dado, exposed dark timber beams with continuous golden draped valances, large square weathered stone flagstones, the single long striped woven rug in ochre/rust/indigo bands ending about 9% of frame height before the threshold, the edge of one dark black-lacquer table with celadon vessels at screen left; the single low morning sun from the east latticed window now off-frame at screen left casting one soft lattice patch toward the left, and cool courtyard daylight rimming the doorway; clean transparent warm-grey shadows, no artificial fill or lamp.
Image 2 = 2-IN-1 CHARACTER IDENTITY LOCK (middle priority): LEFT half of Image 2 = the young noblewoman of nineteen (Cui Yingying, oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right), high cloud chignon with white jade hairpin and pearl-tassel buyao, ivory-white and champagne-gold chest-high ruqun with sheer silk shawl); RIGHT half of Image 2 = her maidservant of seventeen (Hongniang, round face with dimples, a small dark mole on her right earlobe (screen left), twin top-buns tied with red silk ribbons, coral-orange-red brocade short jacket over cream pleated skirt with embroidered sachet). LEFT half is ALWAYS Cui Yingying and RIGHT half is ALWAYS Hongniang; ignore the grey studio background and flat frontal lighting of Image 2.
Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY, upper-body crop with floor and legs removed): take ONLY the two-figure shoulder blocking and the maid's stance; IGNORE its scale, camera distance, framing, lighting, mannequin colours and any implied floor or foot position.
CONFLICT RULE: Image 1 is absolute for scene, camera, doorway, furnishing and light; Image 2 only for the two women's face, hair and costume; Image 3 only for blocking.

KEEP UNCHANGED from Image 1: the exact doorway, valances, ivory plaster with earth-red dado, large square stone flagstones, striped woven rug ending about 9% of frame height before the threshold, the edge of the left black-lacquer table with celadon vessels, and the light—cool morning daylight from the open door behind them rimming their shoulders, room side in clean warm-grey shade, one soft window patch on the floor toward screen left, no lamp, no fill.
CAMERA: 28mm equivalent at chest height inside the room looking back at the doorway; use Image 1's doorway position, structure and light only, cropping vertically to chest-height framing—never invent a different doorway.
FRAMING LOCK V5 (HARD): full head-to-toe figures at about 55–60% of frame height, both pairs of feet clearly visible; no 70–80% oversized full-frame render, no 30–40% wide shot, no cropped legs.
STANDING LOCK (Gate 0): both women stand on the stone band between the threshold and the rug end, one step inside the door; Cui Yingying at left of centre, Hongniang half a pace behind her at screen right; never swap their left/right positions, never put them on the rug, never add a floor cup. BOTH pairs of feet must land on the bare stone band, NEVER on the striped rug; the rug lies closer to the camera than their shoes.

Character mapping: the figure at left of centre, a step ahead and nearer the door, facing into the room = the young noblewoman of nineteen (face: LEFT half of Image 2): oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right); high cloud chignon with a white jade hairpin and pearl-tassel buyao; ivory-white and champagne-gold chest-high ruqun with a sheer silk shawl, a spray of white pear blossom held low in her right hand. The figure at screen right, half a pace behind and half-turned sideways toward the door jamb = her maidservant of seventeen (face: RIGHT half of Image 2): round face with dimples, a small dark mole on her right earlobe (screen left); twin top-buns tied with red silk ribbons and a thin fringe; coral-orange-red brocade short jacket over a cream pleated skirt, embroidered sachet at the waist, body drawn aside to open the way.

Moment: the maid has just drawn aside; the noblewoman is about to take her first step. Exactly two people in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.

PROP BLACKLIST: On the matriarch's black-lacquer table in the A-camera group only: ONE lidless celadon teacup and NO covered jar there; the celadon vessels on the reverse-side black-lacquer table at screen left are Gate-0 approved and must be preserved exactly as in Gate-0 Plate-D; NO cup on the floor, NO extra tables, NO low tea tables, NO floor cushions, NO brass lamp stands, NO small blue-grey brick floor, NO wall lanterns, NO people other than those specified, NO text, NO subtitles, NO watermark, NO borders.

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## Shot D · S01-C17-P1

- 拼接后字符数 7438｜sha256 前16 `e1aef71dc24a7464`

- `ImagePaths`（按序）：

  - Image 1：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\Plate-D_石板站位裁切_v1.jpg`

  - Image 2：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\联卡_崔莺莺_红娘_v1.jpg`

  - Image 3：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\POSE-S01-F_上半身姿态裁切_v1.png`

- 落图：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\D1_EP01_S01-C17-P1_首帧_v5.jpg`


~~~~text
IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):
Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D standing-band crop). FRAMING LOCK V5 (HARD): 28mm standing eye-level view centred on the doorway; dark timber lintel with a sliver of golden valance near the top edge, worn stone threshold at about two-thirds frame height, bare stone standing band just inside it, and the striped woven rug ending in the lower foreground closer to the camera than the women's feet. Show every standing figure FULL-LENGTH head-to-toe at about 55–60% of frame height (NEVER 70–80% oversized, NEVER 30–40% tiny wide shot); both pairs of feet must be clearly visible on the bare stone band between the threshold and the rug end, with a strip of the rug visible BELOW their feet. Inherit exactly: the centred rectangular dark timber doorway with two leaves swung fully open flat against the wall, the pale inner door panel beyond the right jamb, the worn stone threshold and bright sunlit courtyard with pale plaster wall and grey tile eaves; ivory lime-washed plaster with earth-red dado, exposed dark timber beams with continuous golden draped valances, large square weathered stone flagstones, the single long striped woven rug in ochre/rust/indigo bands ending about 9% of frame height before the threshold, the edge of one dark black-lacquer table with celadon vessels at screen left; the single low morning sun from the east latticed window now off-frame at screen left casting one soft lattice patch toward the left, and cool courtyard daylight rimming the doorway; clean transparent warm-grey shadows, no artificial fill or lamp.
Image 2 = 2-IN-1 CHARACTER IDENTITY LOCK (middle priority): LEFT half of Image 2 = the young noblewoman of nineteen (Cui Yingying, oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right), high cloud chignon with white jade hairpin and pearl-tassel buyao, ivory-white and champagne-gold chest-high ruqun with sheer silk shawl); RIGHT half of Image 2 = her maidservant of seventeen (Hongniang, round face with dimples, a small dark mole on her right earlobe (screen left), twin top-buns tied with red silk ribbons, coral-orange-red brocade short jacket over cream pleated skirt with embroidered sachet). LEFT half is ALWAYS Cui Yingying and RIGHT half is ALWAYS Hongniang; ignore the grey studio background and flat frontal lighting of Image 2.
Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY, upper-body crop with floor and legs removed): take ONLY the two-figure shoulder blocking and the maid's stance; IGNORE its scale, camera distance, framing, lighting, mannequin colours and any implied floor or foot position.
CONFLICT RULE: Image 1 is absolute for scene, camera, doorway, furnishing and light; Image 2 only for the two women's face, hair and costume; Image 3 only for blocking.

KEEP UNCHANGED from Image 1: the exact doorway, valances, ivory plaster with earth-red dado, large square stone flagstones, striped woven rug ending about 9% of frame height before the threshold, the edge of the left black-lacquer table with celadon vessels, and the light—cool morning daylight from the open door behind them rimming their shoulders, room side in clean warm-grey shade, one soft window patch on the floor toward screen left, no lamp, no fill.
CAMERA: 28mm equivalent at chest height inside the room looking back at the doorway; use Image 1's doorway position, structure and light only, cropping vertically to chest-height framing—never invent a different doorway.
FRAMING LOCK V5 (HARD): full head-to-toe figures at about 55–60% of frame height, both pairs of feet clearly visible; no 70–80% oversized full-frame render, no 30–40% wide shot, no cropped legs.
STANDING LOCK (Gate 0): both women stand on the stone band between the threshold and the rug end, one step inside the door; Cui Yingying at left of centre, Hongniang half a pace behind her at screen right; never swap their left/right positions, never put them on the rug, never add a floor cup. BOTH pairs of feet must land on the bare stone band, NEVER on the striped rug; the rug lies closer to the camera than their shoes.

Character mapping: the figure at left of centre, a step ahead, facing into the room = the young noblewoman of nineteen (face: LEFT half of Image 2): oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right); high cloud chignon with a white jade hairpin and pearl-tassel buyao; ivory-white and champagne-gold chest-high ruqun with a sheer silk shawl, the spray of white pear blossom held level in her right hand. The figure at screen right, half a pace behind, drawn aside toward the door jamb = her maidservant of seventeen (face: RIGHT half of Image 2): round face with dimples, a small dark mole on her right earlobe (screen left); twin top-buns tied with red silk ribbons; coral-orange-red brocade short jacket over a cream pleated skirt, embroidered sachet at the waist.

Moment: the noblewoman has lifted the branch level and is about to step out. Exactly two people in frame. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.

PROP BLACKLIST: On the matriarch's black-lacquer table in the A-camera group only: ONE lidless celadon teacup and NO covered jar there; the celadon vessels on the reverse-side black-lacquer table at screen left are Gate-0 approved and must be preserved exactly as in Gate-0 Plate-D; NO cup on the floor, NO extra tables, NO low tea tables, NO floor cushions, NO brass lamp stands, NO small blue-grey brick floor, NO wall lanterns, NO people other than those specified, NO text, NO subtitles, NO watermark, NO borders.

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~

## 回报（逐 Shot 一节）
通道 → 传参核验 → 产物信息 → 客观画面描述 → 原始报错或用量。
