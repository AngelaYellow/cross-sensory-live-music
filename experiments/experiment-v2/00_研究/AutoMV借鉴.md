# AutoMV 核读与本轮借鉴

核读日期：2026-11-15（北京时间）。论文固定为 [arXiv v1，2025-12-13](https://arxiv.org/html/2512.12196v1)；源码固定为 [commit ed731e4a54f2c91a87fa6191917d3338d55d30cd](https://github.com/multimodal-art-projection/AutoMV/tree/ed731e4a54f2c91a87fa6191917d3338d55d30cd)。这是源码阅读与机制迁移，未部署或运行 AutoMV，也不把论文实验结果视为本项目的效果证据。

论文第 3 节的核心链路是音乐预处理、编剧与导演、生成、验证；共享角色库用于保持跨镜头身份。这里迁移为“时间骨架 → 章节与意象库 → 每章导演提示词 → 内置 imagegen → 独立预评审”，终点是候选关键帧和人工评审页。[论文 §3](https://arxiv.org/html/2512.12196v1#S3)

## 读到的实际机制

以下行号均为本目录保存的**原始源码行号**，不是网页抓取器的去空行编号。`gemini_verify.py` 的实际位置是 `picture_generate/gemini_verify.py`，不是仓库根目录。

| 环节 | 源码实际行为 | 本项目采用方式 |
|---|---|---|
| 先定时间 | `generate_one_mv` 把 Whisper 时间句和 SongFormer 结构交给编剧；提示尽量不拆句、短句合并到 3–8 秒、最长 15 秒、对齐 24 fps、全曲连续，末尾优先曲式边界。规则写在提示词中，没有数值覆盖校验器。[picture.py L455–540](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/picture.py#L455-L540) | 保留歌词事件与曲式边界的两级结构；本轮是 4–5 个大章节，不套用镜头的 15 秒上限；另行校验连续、无重叠、全曲覆盖。 |
| 整曲编剧 | 先形成含 `number/start/end/label/text/story` 的 `story.json`；再根据完整 story 形成 `label.json`，包括 `good_designs`、`style_requirement` 和 `character_depiction`。[picture.py L543–622](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/picture.py#L543-L622) | `chapters.json` 与 `motif_bank.json` 共用同一版本；固定外观和可变状态分开；只存歌词编号、时间与短转述。 |
| 每段导演 | `generate` 把本段 story、该段 `qwen_result` 和**整个 label 对象**插入提示，要求输出 key idea / set design / image prompt，并在 image prompt 带入角色外观。[picture.py L268–309](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/picture.py#L268-L309) | 每章每方向均完整注入意象库固定外观，不靠上一张图或一句“保持一致”代替。 |
| 局部音频 | `generate_ffmpeg_commands` 按 story 切音频；`qwen_api` 对片段描述主题、情绪、乐器等，再按片段编号交给导演。[picture.py L91–168、L217–245、L623–631](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/picture.py#L91-L168) | 用本地 MIR 与有来源的听感描述给出章节差异；能量高不等于情绪快乐；未试听内容不写成已试听结论。 |
| 中间 JSON | `story.json`、`label.json` 存在即读取；`start_num/end_num` 可筛选生成段。[picture.py L543–553、L613–631](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/picture.py#L543-L553) | 固定字段落盘，可人工改后继续；保留版本与提示词。源码缓存是局部缓存，不能概括成“所有阶段均可无损断点续跑”。 |
| 图片验证 | 验证器收到图片和生成指令，返回 `judge result`（yes/no）、`score`（1–5）、`reason`；原标准偏物理真实并排斥动画。[gemini_verify.py L32–88](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/gemini_verify.py#L32-L88) | 保留判定、分数和理由的格式，改为工作流 A–F 六项粒子艺术标准；明确只是 Codex 预评审。 |

## 不能照抄的实现细节

1. **三次采样不等于三轮提示词改进。** `generate` 对同一 prompt 最多生 3 张；`if is_ok: break` 已被注释，实际提前停止条件是最高分达到 5。`generate_image_doubao` 用 `score >= best_score` 更新最佳 URL，未以 yes 为保留前提；同分偏向后出的图。`reason` 没有回流改写 prompt。每次先覆写 `1.jpg`，最后再下载最高分图，不保留全部候选。本轮保留所有候选、逐张评审，并在 A 的 R2 明确记录改词原因。[picture.py L30–61、L325–355](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/picture.py#L325-L355)

2. **重试边界有漏洞。** 验证 JSON 解析失败时递归调用 `call_gemini`，会重置重试计数；图片入口还有 `while not success`。这些不能视为严格有界重试。本轮用明确轮次与文件清单管理，失败须记录，不能无限静默重试。[gemini_verify.py L17–31、L55–110](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/gemini_verify.py#L55-L110)，[main.py](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/main.py)

3. **论文流程与当前入口并非完全对应。** 论文 §3.1 写分离人声后转录；本提交 `audio_path_vocal` 与 `audio_path` 都指向同一个原始 `{name}.mp3`，图片入口未调用分离。代码也没有论文所述 Gemini 联网校正歌词的独立步骤。因此不能声称只运行这两个文件就完成了人声分离和公开歌词核对；本项目必须分别记录实际方法。[论文 §3.1](https://arxiv.org/html/2512.12196v1#S3.SS1)，[picture.py L455–459](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/picture.py#L455-L459)

4. **不迁移写实人物与视频后端。** 不采用猜歌名、推断演唱者性别、口型段、物理写实门槛、Doubao/Gemini API 接线和后续视频拼接。本轮固定歌曲上下文，以发光粒子、光丝、透明材质的可辨意象承载关系变化，所有图由 Codex 内置 imagegen 生成；不改 Unity。[picture.py L513–522](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/picture.py#L513-L522)，[gemini_verify.py L32–54](https://github.com/multimodal-art-projection/AutoMV/blob/ed731e4a54f2c91a87fa6191917d3338d55d30cd/picture_generate/gemini_verify.py#L32-L54)

## 阅读快照

同目录 `AutoMV_picture.py`、`AutoMV_gemini_verify.py`、`AutoMV_main.py`、`AutoMV_README.md` 是上述固定 commit 的只读参考快照，保留原始内容；`AutoMV_LICENSE` 为其 Apache-2.0 许可证，`AutoMV_commit.txt` 记录提交；它们不参与本轮生图执行。无音频或完整歌词被引入此研究目录。
