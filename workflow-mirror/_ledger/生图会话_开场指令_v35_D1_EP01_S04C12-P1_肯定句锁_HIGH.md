# 生图会话 · 开场指令 v35（EP01 D1 · S04-C12-P1 · 肯定句构图锁＋thinkingLevel HIGH＋displayName · 2K 验证 1 张）

用户 2026-12-25 14:11 裁「都做一次看看」＝① 零额度改写 D3 草稿构图锁口径（D3 二批 §10）② 用新口径出 1 张 2K 验证图。承台账 §66 网络调研（Google 官方 Gemini Nano Banana 3 最佳实践）。

- Prompt 正文 4392 字符（`e764eaffa0be2762`）＝D3 二批 P-A 1741 原文＋肯定句 CAMERA & FRAMING LOCK／IDENTITY LOCK＋v33 ATMOSPHERIC VARIANT 773 字符原文；＋head 1392＋tail 243＝**6031 字符**（`b42fcddf91784d51`）。
- 通道：**api** `gemini-nano-banana-3`，`aspectRatio="16:9"`，`imageSize="2K"`（用户 §65 单独批准档位延续），`thinkingLevel="HIGH"`（实测 REST 400 不支持，自动降级默认 MEDIUM；仅 displayName 生效），`inlineData.displayName` 逐图绑定；4 图同序，内置 3 图上限不可用。
- 参考图（1-based 标签）：
  - Image 1 T6 white-model blocking: camera framing, scale, pose and morning light：`WM-S04-11_莺莺近景.png`
  - Image 2 temple gallery master: materials and furnishings only：`普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg`
  - Image 3 locked portrait of the young noblewoman Yingying：`头像_崔莺莺.jpg`
  - Image 4 locked portrait of the maid Hongniang：`头像_红娘.jpg`
- 落点：`00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_肯定句锁_displayName_2K_01.jpg`（草稿 `approved_by: null`）。
- 纪律：不改 D3 正文、两锁、approved、资产索引及公共 `nb3_api_gen.py`；不覆盖既有文件；照实回报像素/字节/sha/用量与画面客观情况，并与 v33 1K、v34 2K 对照。

## 正文（逐字，4392 字符）

~~~~text
One camera setup on the front gallery of a Tang temple, morning — 60mm equivalent at standing height, camera toward the lady three-quarters from her front, locked off. Image 1 is a LIT colour-coded mannequin blocking render: it fixes her place, standing pose, scale and the light. Image 2 is the empty scene master: the gallery floor of worn grey stone, vermilion columns at the left, the whitewashed hall wall with its earth-red base at the right, the shadowed court beyond. Rebuild it as the real temple of Image 2, replacing the ivory mannequin with the real woman mapped below, same place, pose, facing and size.

Mapping: the ivory figure, head and shoulders, at centre of frame, three-quarters toward camera = the young noblewoman of nineteen (face: image 3): oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right); high cloud chignon with a white jade hairpin and pearl-tassel buyao, two fine strands at the temples; ivory-white and champagne-gold chest-high ruqun with a sheer silk shawl; the spray of white pear blossom held at her waist in her right hand, left hand resting at the branch. Behind her shoulder at screen right, half out of focus, the coral of her maid's jacket. Her eyes are lowered toward the blossom, lips closed.

Scene and light exactly as Image 2; the light exactly as Image 1: low morning sun from the left of frame across the gallery, lighting the left of her face and the edge of the shawl, the wall behind her in clean warm-grey shade; one sun only, no fill.
Moment: she stands still, looking down at the blossom. No one speaks. No folding fan, no letter, no writing brush. No text, no subtitles, no captions, no watermark.

CAMERA & FRAMING LOCK (positive statement; 60mm head-and-shoulders close shot, eye level, static locked-off camera; delete this block to restore the original P-A): Image 1 governs exact framing, scale, standing pose and the single morning light direction from screen left. Frame only the young woman's head, neck and upper chest: crown close to the top edge, her lowered eyes near centre, the spray of white pear blossom at the bottom edge. The maid's head and coral collar appear just behind her right shoulder at screen right, partially overlapped by the young woman and smaller than her head. Visible background is limited to the vermilion column at frame left and the plain shaded whitewashed wall with its earth-red base at frame right; the courtyard beyond is a soft dark celadon-green wash of foliage and shade.

IDENTITY LOCK (positive statement; Image 3 = the young noblewoman, Image 4 = the maid; delete this block to restore the original P-A): The young noblewoman (image 3) has an oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right), a high cloud chignon with a white jade hairpin and pearl-tassel buyao, two fine strands at the temples, and an ivory-white and champagne-gold chest-high ruqun with a sheer silk shawl. The maid (image 4) has a round face with two dimples, bright clear eyes, symmetrical small round double buns on top of her head each tied with a coral-red silk ribbon with short tails, and a coral-orange brocade short jacket with an ivory floral-embroidered V collar trim and a rolled cuff; she stands behind the young woman's right shoulder at screen right with her head lowered. Their faces, hairstyles and costumes are distinct: the high chignon and pearl tassels belong only to the young woman, the double buns and coral ribbons belong only to the maid.

ATMOSPHERIC VARIANT — SOFT MIST, CLOSE-UP (test only; Image 1 still governs framing, pose, scale and light direction exactly): render the same 60mm head-and-shoulders close-up with a delicate veil of atmospheric mist between the young woman and the courtyard foliage behind her, softly diffused low-contrast morning light, lifted warm-grey shadows with no pure black, gentle Black Pro-Mist halation blooming softly around the sunlit edges of her hair and shawl, very shallow cinematic depth of field focused sharply on her lowered eyes and eyelashes while the willow canopy, red wall, columns and the maid at screen right melt into creamy dark celadon-green bokeh, desaturated celadon-green and warm-ivory palette with naturally luminous skin, fine organic 35mm film grain.
~~~~
