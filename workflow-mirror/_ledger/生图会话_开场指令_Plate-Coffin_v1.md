# 生图会话 · 开场指令 · Plate-Coffin 偏殿寄柩空景锚 v1（1 张，用户批准「17:40 后先出 Plate-Coffin」）

你是西厢记 21 集工作流的生成执行方。本轮**只做 1 张** EP01《佛殿惊艳》S01「独立寄柩偏殿空景板」`Plate-Coffin_EP01_偏殿寄柩空景_v1.jpg`，兼作 `S01-C04-P1a` 首帧，供 Gate 0 签核。

- 通道：仅走内置 `image-generator` 子代理 `generate_image`（`AspectRatio="16:9"`）；**禁止切 API**；遇 429 配额锁直接暂停并如实回报原始报错全文，不得半路切 API。
- 参考图：**0 张**（纯文生图＋亮02 风格锁）。**严禁**投入 `崔寓母版_正厅陈设版_EP01_v1` 或任何正厅资产、旧片 9:16 抽帧，防串场。
- 落盘（草稿，不进 `approved/`，`approved_by: null`，禁止覆盖任何已有文件）：
  `D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\Plate-Coffin_EP01_偏殿寄柩空景_v1.jpg`
- Prompt 逐字使用下面 `~~~~text` 代码块正文（已含 `global_style_head` 与 `global_style_tail` 逐字拼接），不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入。
- 完整送图串：`4527` 字符｜sha256 前16 `e97606b40fed8ee7`。
- 不要自判合格；完成后照实回报通道、原始报错或用量、传参核验（Prompt 字符数与 sha 前16、`ImagePaths=[]`、`AspectRatio="16:9"`）、产物路径／尺寸／字节／sha256、画面客观描述（灵柩位置、素白麻幔、东南高窗晨光方位、香炉烟、无明火蜡烛、无人物、无正厅陈设串场、无文字）。

~~~~text
One camera setup in a separate side hall of Pujiu Temple where the late prime minister's coffin is temporarily lodged, morning. No reference image is supplied; build the space strictly from this description and the bright airy Tang-era film style lock. Pale blue-grey stone tile floor, plain white lime-washed plaster walls, dark unadorned timber columns and exposed roof beams, and unbleached raw ramie linen drapes hanging in long plain folds from the beams.

At the left third to centre of the frame rests one Tang-era black-lacquer plain wooden coffin on low timber trestles, its surface matte and restrained, unadorned. Before it a low plain wooden stand holds a single bronze censer with one thin wisp of pale incense smoke and a small offering of white chrysanthemums. A high latticed window at the right admits the only light: one warm golden morning sun (azimuth 150°, altitude 35°) cutting diagonally across the white ramie drape, the stone floor and the right edge of the black lacquer coffin, leaving clean transparent warm-gray shadows on the unlit side. The right third of the frame is open sunlit stone floor, giving horizontal spaciousness and solitude.

FRAMING LOCK — Horizontal 16:9 medium-wide empty shot on a 28mm lens, eye level; the coffin sits horizontally across the left two-thirds, never centered vertically, never shot as a tall narrow pillar. High-key luminous exposure matched to the residence's main hall; no dark gloomy mood, no rain, no cold blue grading.

AUTHORITY PRIORITY (conflict resolution, highest first): (1) Image 1 = camera / composition / framing / light-direction authority — copy its layout, never widen or re-aim; (2) the frozen S01 scene fact table + Plate-D + bright02 style lock = physical fact authority; (3) Image 2 = identity / material / colour reference ONLY, never composition; (4) words below = moment and constraints. If references disagree, obey Image 1 and the scene fact table and ignore the conflicting detail.
VISIBLE HARD RULES: Horizontal 16:9 live-action Tang-era Chinese historical film still; one warm morning sun (azimuth 150°, altitude 35°) with clean transparent warm-gray shadows; no frontal fill, no second key light, no candles or lamps; no mannequin, no colour-coded puppet, no 3D white-model wall; no text, no calligraphy, no subtitles, no captions, no watermark, no borders.
EXTERIOR / OFF-HALL BLACKLIST (for boudoir, corridor, side coffin hall, temple courtyard and garden): NO golden swags, NO four-panel floral screen, NO striped woven rug, NO earth-red dado, NO tea table, NO celadon teacup, NO wax seal, NO kraft envelope, NO burning candles, NO open flames.

Moment: completely empty of people, only incense smoke rising. NO candles, NO flames, NO lamps, NO people, NO golden swags, NO floral screen, NO striped rug, NO earth-red dado, NO tea table, NO celadon cups. No text, no subtitles, no watermark.

Horizontal 16:9 live-action Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), authentic luminous theatrical period film look, not 3D render and not digital illustration. Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones. Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat. Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash. Material & grain: semi-matte natural skin showing fine pores and unretouched reality even in bright light; authentic matte woven silk, raw ramie linen, lime-washed plaster, and worn stone; spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.

Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.
~~~~
