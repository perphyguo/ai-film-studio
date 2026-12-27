# -*- coding: utf-8 -*-
"""Gate B 第 1 张：从 D3 v2 manifest 精确生成 Plate-Coffin 生图会话指令包（不改 prompt 一字）。"""
import os, json, hashlib

ROOT = r'D:/漫剧/03_西厢记/21集_工作流'
m = json.load(open(os.path.join(ROOT, '_ledger/_tools/d1_s01_restructure_v2_manifest.json'), encoding='utf-8'))
s = next(x for x in m['shots'] if x['shot'] == 'S01-C04-P1a')
p = json.load(open(os.path.join(ROOT, '_ledger/style_lock_bright02.json'), encoding='utf-8'))
assert s['refs'] == []
assert hashlib.sha256((s['P_A_body'].rstrip() + '\n\n' + p['global_style_head'] + '\n\n' + p['global_style_tail']).encode('utf-8')).hexdigest()[:16] == s['prompt_sha16']

HEAD = '''# 生图会话 · 开场指令 · Plate-Coffin 偏殿寄柩空景锚 v1（1 张，用户批准「17:40 后先出 Plate-Coffin」）

你是西厢记 21 集工作流的生成执行方。本轮**只做 1 张** EP01《佛殿惊艳》S01「独立寄柩偏殿空景板」`Plate-Coffin_EP01_偏殿寄柩空景_v1.jpg`，兼作 `S01-C04-P1a` 首帧，供 Gate 0 签核。

- 通道：仅走内置 `image-generator` 子代理 `generate_image`（`AspectRatio="16:9"`）；**禁止切 API**；遇 429 配额锁直接暂停并如实回报原始报错全文，不得半路切 API。
- 参考图：**0 张**（纯文生图＋亮02 风格锁）。**严禁**投入 `崔寓母版_正厅陈设版_EP01_v1` 或任何正厅资产、旧片 9:16 抽帧，防串场。
- 落盘（草稿，不进 `approved/`，`approved_by: null`，禁止覆盖任何已有文件）：
  `D:\\漫剧\\03_西厢记\\21集_工作流\\00_全剧\\drafts\\D1_EP01\\Plate-Coffin_EP01_偏殿寄柩空景_v1.jpg`
- Prompt 逐字使用下面 `~~~~text` 代码块正文（已含 `global_style_head` 与 `global_style_tail` 逐字拼接），不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入。
- 完整送图串：`%d` 字符｜sha256 前16 `%s`。
- 不要自判合格；完成后照实回报通道、原始报错或用量、传参核验（Prompt 字符数与 sha 前16、`ImagePaths=[]`、`AspectRatio="16:9"`）、产物路径／尺寸／字节／sha256、画面客观描述（灵柩位置、素白麻幔、东南高窗晨光方位、香炉烟、无明火蜡烛、无人物、无正厅陈设串场、无文字）。

~~~~text
''' % (s['prompt_chars'], s['prompt_sha16'])

outp = os.path.join(ROOT, '_ledger/生图会话_开场指令_Plate-Coffin_v1.md')
text = HEAD + s['P_A_body'].rstrip() + '\n\n' + p['global_style_head'] + '\n\n' + p['global_style_tail'] + '\n~~~~\n'
assert text.count('~~~~text\n') == 1 and sum(1 for ln in text.splitlines() if ln.strip() == '~~~~') == 1
open(outp, 'w', encoding='utf-8', newline='').write(text)
print('WROTE', outp, len(text), 'sha16', hashlib.sha256((s['P_A_body'].rstrip()+'\n\n'+p['global_style_head']+'\n\n'+p['global_style_tail']).encode('utf-8')).hexdigest()[:16])
