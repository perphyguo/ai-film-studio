# 生图会话 · 开场指令 · Plate-D 内门反打空景板 v1（1 张，用户批准「先出 Plate-D 锚」）

你是西厢记 21 集工作流的生成执行方。本轮**只做 1 张** EP01《佛殿惊艳》S01 崔寓正厅「内门反打空景板」`Plate-D`，供 C10/C12/C13/C14/C15/C16/C17 后续同机位锚使用。

- 通道：先走内置 `image-generator` 子代理 `generate_image`（`AspectRatio="16:9"`），不得为审美/提速主动切 API；仅当内置返回不可用类原始报错（429/5h 冷却/quota/503 等）才按 `_ledger/API_回退包_v1.md` 可用性规则切换，并如实写 `_ledger/生图路由账本.md`。
- 参考图按 `ImagePaths` 顺序**仅 2 张**（≤3，100% 适配内置）：
  - Image 1（最高权威：材质／陈设／光色）：`D:\漫剧\03_西厢记\资产\02_场景\崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg`
  - Image 2（最低权威：仅门洞位置与 28mm 机位构图）：`D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C3_场景与道具\renders_T4_EP01_S01逐镜白模\WM-S01-D_中景_门内红娘.png`
- 落盘（草稿，不进 `approved/`，`approved_by: null`，禁止覆盖任何已有文件）：
  `D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\D1_EP01\Plate-D_EP01_正厅内门反打空景_v1.jpg`
- Prompt 逐字使用下面 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head` → 空行 → 同锁 `global_style_tail`；不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入，不要再自行拼接。
- 不要自判合格；完成后照实回报通道、原始报错或用量、传参核验（Prompt 字符数与 sha 前16、`ImagePaths` 顺序与张数、`AspectRatio`）、产物路径／尺寸／字节／sha256、画面客观描述（门洞位置、地毡、地面砖型、垂幔、光斑方位、有无人物或多余家具）。

~~~~text
IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):
Image 1 = SCENE MATERIAL, FURNISHING AND LIGHT LOCK (HIGHEST PRIORITY). Inherit from Image 1 exactly: the long striped woven rug in muted ochre, rust and indigo bands, large square weathered stone flagstones, ivory lime-washed plaster walls with earth-red dado, exposed dark timber roof beams with continuous golden draped valances, dark polished timber and celadon ceramics, and warm morning daylight colour temperature with clean transparent warm-grey shadows.
Image 2 = DOORWAY GEOMETRY AND CAMERA FRAMING ONLY (LOWEST PRIORITY). Take ONLY the centred doorway position, its width and height relative to the frame, and the 28mm standing eye-level camera perspective. Ignore the coral-red mannequin, the two large brown foreground blocks, the flat unlit grey background and the absence of shadows.
CONFLICT RULE: where Image 1 and Image 2 disagree, Image 1 is the absolute authority for scene, material, furnishing and light; Image 2 contributes only doorway geometry and camera framing.

One camera setup, an empty architectural plate of the main hall of a Tang-era residence, morning, looking back toward the inner southern doorway from several paces inside the room — 28mm equivalent, standing eye level, locked off, horizontal 16:9 live-action Chinese historical cinema film still. NO people, NO mannequins, NO figures, NO hands.

KEEP UNCHANGED from Image 1: large square stone flagstones, the long striped woven rug running from the foreground toward the doorway, ivory plaster walls with earth-red dado, exposed dark timber beams with golden draped valances continuing across the top of the wall, and the edge of one dark black-lacquer table with two celadon jars at screen left, matching the material and palette of Image 1 exactly.

DOORWAY ANCHOR (this plate defines the doorway for all reverse shots of S01): a centred rectangular dark timber doorway, about one fifth of the frame width, its lintel just below the upper third; two dark timber door leaves swung fully open flat against the wall on either side, a pale inner door panel visible beyond the right jamb; a worn stone threshold at floor level; beyond the doorway a bright sunlit courtyard with a pale plaster boundary wall and grey tile eaves, luminous but not blown out.

LIGHT (world-consistent with Image 1, reversed by the 180-degree camera): the same single low morning sun from the east latticed window now off-frame at screen left, laying one soft latticed patch of warm light on the floor toward the left; cool bright courtyard daylight entering through the open doorway behind the entrance, gently rimming the door jambs and stone threshold; the wall around the doorway and the right side in clean transparent warm-grey shade; one sun only, no artificial fill, no lamp, no frontal flash.

CHANGE ONLY from Image 2: replace the coral mannequin and the two brown foreground blocks with the empty architectural space of Image 1; never add extra tables, low tea tables, floor cushions, brass lamp stands, small blue-grey brick paving, or a second rug.
ONLY one long striped woven rug; NO cup on the floor, NO covered jar, NO extra tables, NO low tea tables, NO small blue-grey brick floor, NO wall lanterns, NO people, NO text, NO subtitles, NO watermark, NO borders.
~~~~
