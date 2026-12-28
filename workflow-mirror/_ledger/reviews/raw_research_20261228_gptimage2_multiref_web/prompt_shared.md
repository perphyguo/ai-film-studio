# 定向核查任务：GPT Image 2（"image2"）的多参考输入是否包含“风格参考”

## 背景（只读背景，不要改写）
我们在做古装电影剧照的白模到实拍生成，现用 OpenArt 的 `gpt-image-2-6-sunburst`（OpenAI GPT Image 2.6 Sunburst，image2image 模式）做“灰白模 + 实拍照片锚图”双参考。上一轮已查过 Nano Banana：API 层没有风格参考参数，只有提示词里的编号分工；Nano Banana Pro 的参考图预算表里有“style reference ≤ 3 张”，NB3 那一栏是 Not applicable。

现在用户想知道：**GPT Image 2（OpenAI 的图像模型，包括 2 / 2.5 / 2.6，OpenArt 上叫 GPT Image 2、GPT Image 2.5 Flare/Sunburst、GPT Image 2.6 Flare/Sunburst）的多参考输入里，是否包含“风格参考”这一类？**

## 请回答的具体问题
1. **OpenAI 官方文档原文**：GPT Image 2 / 2.5 / 2.6 的图像编辑/多图输入接口（Responses API 的 image_generation 工具、Images API 的 edits、Chat Completions 的 image 输入等）最多接受几张输入图？官方是否明确列出参考图的“角色类型”（subject / character / style / clothing / background / object …）？是否官方明确写了“style reference”这个词？请给 URL、页面标题、日期，尽量原句引用。
2. **API 参数层面**：有没有专门的风格参考参数、权重、strength（如 `style_strength`、`reference_strength`、`input_fidelity`、`style` 字段）？还是所有参考图都是同构的 `image` 数组，分工只能靠提示词编号（“Image 1 … Image 2 is the style reference …”）？
3. **与 Nano Banana Pro 的“style reference ≤ 3”对照**：OpenAI 有没有类似的按角色分类的参考图预算表？如果没有，明确说“官方未给出”。
4. **社区/第三方实测**：有没有人用 GPT Image 2（或 2.5/2.6）拿一张图专门当“风格参考”（调色、光质、颗粒、介质），另外的图当人物/资产参考？有没有失败的案例（风格图的主体/构图漏进成图、参考污染、风格图抢了主体槽）？给可核实的来源与日期；只有单次展示的要注明。
5. **OpenArt 平台层**：`gpt-image-2*` 的 `visualReferences` 是否支持已保存的 style 类型句柄？普通上传图的 `label` 是否有语义（能否写 "style reference"），平台有没有单独的风格槽？如果只能从公开文档/博客确认，请注明；不要猜测内部实现。
6. **实用写法**：如果官方支持“参考图分角色”，请给出 GPT Image 2 系官方推荐的提示词写法（编号 + 职责 + 排除句），以及和 Nano Banana 写法的差异/坑。
7. **结论**：一句话回答“GPT Image 2 的多参考是否包括风格参考”，并标注证据强度（官方原文 / 官方博客 / 社区实测 / 教程推测）。

## 约束
- 只读联网调研，不得写任何项目文件，不得调用任何生图或 3D 工具，不得输出任何凭证。
- 查不到就写“未找到”，不要编造 URL、日期或数字。
- 把完整中文报告作为 stdout 返回，末尾附来源清单（URL + 日期 + 来源性质）。
