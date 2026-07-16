# video-editor-agent — 项目说明(给 Claude)

AI 辅助**真实素材**剪辑工作台。目标:把长素材切成可用片段、组织结构、按需增补配音/生成素材,最后导出。

## 管线与分工
- **FFmpeg** = 骨干。确定性的切、剪、拼、转码、批处理。长素材在这里变得可管理。优先用它。
- **Remotion** = 可复用。叠层、字幕、可组合场景、模板。做「会重复做」的东西时用。`cd remotion && npx remotion render ...`
- **ElevenLabs** = 配音/旁白/音效(经 MCP,`.mcp.json` 已配)。需要 `ELEVENLABS_API_KEY`。
- **fal.ai** = AI 生成图/视频/音,走 `fal-ai-media` 技能。需要 `FAL_KEY`。
- **Descript / CapCut** = 最终节奏、字幕、润色,手动,不自动化。

## 目录约定
- 原始素材放 `raw/`,永不原地改。
- FFmpeg 切片输出到 `segments/`。
- 生成素材:配音 `assets/voiceover/`,图/视频 `assets/media/`。
- 成片进 `output/`。

## 工作方式
- 先看素材(时长、场景、静音段),再动手切。用 `ffprobe` / `silencedetect`。
- 会重复超过一次的操作 → 做成 `scripts/` 里的脚本或 Remotion 组件。
- 大文件先转 proxy 预览(`scale=960:-2 -preset ultrafast -crf 28`)。
- 有相关技能就先读:`video-editing`、`fal-ai-media`。
