# -*- coding: utf-8 -*-
"""严格单变量复测：核验 4 图尺寸、生成匿名甲乙图、盲审包与答案键。"""
from pathlib import Path
import hashlib, json
from PIL import Image

P = Path(__file__).resolve().parent
# 前次盲审映射保持一致，便于直接对比；答案封存
MAP = {
    "C05": {"A": "C05_XFES.png", "B": "C05_OLD.png"},
    "C18": {"A": "C18_OLD.png", "B": "C18_XFES.png"},
}
sizes = {}
for tag, pair in MAP.items():
    for lab, fn in pair.items():
        src = P / fn
        assert src.exists(), src
        with Image.open(src) as im:
            sizes[fn] = list(im.size)
            assert im.size == (2688, 1536), (fn, im.size)
            out = P / f"BLIND_{tag}_{lab}.jpg"
            im.convert("RGB").resize((960, 540), Image.LANCZOS).save(out, quality=90)

key = {"mapping": {}, "sizes": sizes, "sha256": {}}
for tag, pair in MAP.items():
    for lab, fn in pair.items():
        key["mapping"][f"{tag}_{lab}"] = fn.replace(".png", "")
        key["sha256"][fn] = hashlib.sha256((P / fn).read_bytes()).hexdigest()
(P / "BLIND_KEY_严格.json").write_text(json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")

packet = """# 匿名图片盲审包：EP01 两镜首帧严格对照（甲／乙）

> 你是**独立视觉复核人**。严格约束：不读取任何其他项目文件、不联网、不查历史报告、不推测哪张是新旧方案；只用图像查看工具打开下面 4 张图，按四项逐张核查。
> 中性事实：四张图均为同一次生成、同 2688×1536 尺寸、同三张参考图同序、同风格头尾、同通道；每组甲乙之间只有一句表情句不同。

## 场景事实（两镜共用，供核对）

- `S01-C05-P1`（崔老夫人，A0 说话前静持）：A3 L43「老夫人垂下眼，手不离开茶盏，气息一沉，不带哭腔」。人物设定 60 岁，方脸高眉峰、略垂眼睑、左眉尾小痣、深紫暗铜鹤纹袍、双手扶青瓷盏置于画面右下桌沿。情绪上限：克制 ≤B，**禁哭腔、禁苦相、禁明显皱眉、禁甜笑**；首帧为预备态，不得演到峰顶。
- `S04-C18-P2`（崔莺莺，A0 临去转身未回首）：A3 L159「莺莺转身离去；临去回顾，望张生一眼，随即收回目光」。首帧相位＝**转身刚定、尚未回头**，只应露出颊缘／下颌／一线垂睫，头仍朝廊角（画右）。人物设定 19 岁、克制、目光放低一线，**禁甜笑露齿、禁已回眸、禁转正面**；首帧为预备态。

## 四项核查（每镜对甲／乙各打分）

1. **过档**：首帧是否仍为沉静预备态（≤B），没有提前演到情绪峰顶或出现时间变化动作。
2. **禁现**：是否出现角色禁现动作（苦相／明显皱眉／哭腔／甜笑露齿／提前回眸／眼神看镜）。
3. **视线**：眼睛朝向是否有明确落点、与剧情状态一致（老夫人垂眼向盏；莺莺未回望、仍朝廊角）。
4. **身份**：方脸/眉峰/眉尾痣/发髻发簪/深紫鹤纹袍（老夫人）与云髻白玉簪珍珠步摇/米白香槟披帛（莺莺）是否稳定，有无串脸、网红脸、现代妆造、文字水印。

**另记（不计分但须如实写）**：构图/景别/机位与光向两张之间是否仍有明显差异；若有，写清差异具体内容。

## 图片路径（务必按标注顺序查看）

### 镜一 `S01-C05-P1`
- 甲：`D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_expression_system/pilot/gen_img_test/strict_retest/BLIND_C05_A.jpg`
- 乙：`D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_expression_system/pilot/gen_img_test/strict_retest/BLIND_C05_B.jpg`

### 镜二 `S04-C18-P2`
- 甲：`D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_expression_system/pilot/gen_img_test/strict_retest/BLIND_C18_A.jpg`
- 乙：`D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_expression_system/pilot/gen_img_test/strict_retest/BLIND_C18_B.jpg`

## 输出格式

每镜一节：
- 甲/乙各四项结论（`通过`／`存疑`／`不通过`＋画面举证）
- 构图/景别/光向差异说明
- 本镜在「过档＋禁现＋视线＋身份」四项上哪张更合规、理由（不看来源）

最后给 2 行汇总表，并单独写一句：**是否存在任一红线违规**（苦相/甜笑露齿/提前回眸/看镜/串脸/文字水印）。
"""
(P / "BLIND_PACKET_严格四项.md").write_text(packet, encoding="utf-8", newline="\n")
print("blind packet + key ready; sizes:", sizes)
