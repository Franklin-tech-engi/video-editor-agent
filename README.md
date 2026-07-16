# 🎬 video-editor-agent

AI 辅助视频剪辑工作台。管线:**FFmpeg**(确定性裁剪/拼接)→ **Remotion**(可编程叠层/模板)→ **ElevenLabs**(配音/旁白)→ **fal.ai**(AI 生成素材)→ **Descript/CapCut**(最终手动收尾)。

## 一键就位

```bash
cd ~/video-editor-agent && bash setup.sh
```

脚本会:检测/安装 **FFmpeg · uv · Claude Code** → 建目录 → 放 `.mcp.json` → 跑体检。已装的自动跳过,可反复运行。覆盖 `.mcp.json` 用 `bash setup.sh --force`。

## 用起来

```bash
cd ~/video-editor-agent
export ELEVENLABS_API_KEY="你的key"   # 需要配音才用;建议加进 ~/.zshrc
claude                                 # 启动,按提示即可
```

## 目录

| 目录 | 放什么 |
|---|---|
| `raw/` | 原始素材(长视频、录屏) |
| `segments/` | FFmpeg 切出来的片段 |
| `assets/voiceover/` | ElevenLabs 生成的配音 |
| `assets/media/` | fal.ai 生成的图/视频/音 |
| `output/` | 最终成片 |
| `remotion/` | Remotion 合成工程 |
| `scripts/` | 你的辅助脚本 |

## MCP

`.mcp.json` 挂了 **ElevenLabs**(配音,用 `uvx elevenlabs-mcp`,需 `ELEVENLABS_API_KEY`)。
fal.ai 走 `fal-ai-media` 技能(不是 MCP);FFmpeg / Remotion 是 CLI,不需要 MCP。

## 常用 FFmpeg(速查)

```bash
# 按时间切片
ffmpeg -i raw/raw.mp4 -ss 00:12:30 -to 00:15:45 -c copy segments/seg_01.mp4
# 转竖屏 9:16
ffmpeg -i input.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" output/vertical.mp4
# 静音检测(找可剪的空档)
ffmpeg -i input.mp4 -af silencedetect=noise=-30dB:d=2 -f null -
# 响度归一
ffmpeg -i seg.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:v copy out.mp4
# 拼接
ffmpeg -f concat -safe 0 -i concat.txt -c copy output/assembled.mp4
```
