#!/usr/bin/env bash
# =============================================================================
#  video-editor-agent · setup.sh
#  一键就位:检测/安装 FFmpeg · uv · Claude Code,建目录,放 .mcp.json,跑体检
#  幂等:已装的会跳过,可反复运行。
# =============================================================================
set -uo pipefail

# ---- 颜色 ----------------------------------------------------------------
if [ -t 1 ]; then
  BOLD=$'\033[1m'; DIM=$'\033[2m'; RED=$'\033[31m'; GRN=$'\033[32m'
  YLW=$'\033[33m'; BLU=$'\033[34m'; RST=$'\033[0m'
else
  BOLD=""; DIM=""; RED=""; GRN=""; YLW=""; BLU=""; RST=""
fi
ok()   { printf "  ${GRN}✅ %s${RST}\n" "$*"; }
warn() { printf "  ${YLW}⚠️  %s${RST}\n" "$*"; }
err()  { printf "  ${RED}❌ %s${RST}\n" "$*"; }
info() { printf "  ${DIM}%s${RST}\n" "$*"; }
step() { printf "\n${BOLD}${BLU}▸ %s${RST}\n" "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MISSING=0          # 硬缺失(装不了、需人工)计数

printf "${BOLD}🎬 video-editor-agent setup${RST}\n"
printf "${DIM}目录: %s${RST}\n" "$ROOT"
printf "${DIM}系统: %s %s${RST}\n" "$(uname -s)" "$(uname -m)"

# ---- 0. 基础:Homebrew(仅在后面真需要装东西时才用)-----------------------
BREW=""
if have brew; then BREW="$(command -v brew)"; fi

ensure_brew_or_note() {
  # 只有当我们确实需要用 brew 装某个缺失工具时才调用
  if [ -n "$BREW" ]; then return 0; fi
  warn "未检测到 Homebrew,无法自动安装该工具。"
  info "装 Homebrew(macOS)后重跑本脚本:"
  info '  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
  return 1
}

# ---- 1. FFmpeg -----------------------------------------------------------
step "1/6  FFmpeg(剪辑骨干)"
if have ffmpeg && have ffprobe; then
  ok "ffmpeg 已就位 · $(ffmpeg -version 2>/dev/null | head -1 | awk '{print $3}')"
else
  if ensure_brew_or_note; then
    info "brew install ffmpeg ..."
    if "$BREW" install ffmpeg; then ok "FFmpeg 安装完成"; else err "FFmpeg 安装失败"; MISSING=$((MISSING+1)); fi
  else
    err "缺 FFmpeg(需先装 Homebrew,或手动装 ffmpeg 到 PATH)"; MISSING=$((MISSING+1))
  fi
fi

# ---- 2. uv(Python 工具链 / uvx 跑 MCP)----------------------------------
step "2/6  uv + uvx(跑 Python 版 MCP)"
if have uv && have uvx; then
  ok "uv 已就位 · $(uv --version 2>/dev/null | awk '{print $2}')"
else
  info "安装 uv(官方脚本)..."
  if curl -LsSf https://astral.sh/uv/install.sh | sh; then
    # uv 默认装到 ~/.local/bin
    export PATH="$HOME/.local/bin:$PATH"
    if have uv; then ok "uv 安装完成(注意把 ~/.local/bin 加进 PATH)"; else err "uv 装了但不在 PATH"; MISSING=$((MISSING+1)); fi
  else
    err "uv 安装失败"; MISSING=$((MISSING+1))
  fi
fi

# ---- 3. Claude Code ------------------------------------------------------
step "3/6  Claude Code CLI"
if have claude; then
  ok "claude 已就位 · $(claude --version 2>/dev/null | head -1)"
elif have npm; then
  info "npm install -g @anthropic-ai/claude-code ..."
  if npm install -g @anthropic-ai/claude-code; then ok "Claude Code 安装完成"; else err "Claude Code 安装失败"; MISSING=$((MISSING+1)); fi
else
  err "缺 Node/npm,装不了 Claude Code。先装 Node.js(https://nodejs.org)再重跑。"; MISSING=$((MISSING+1))
fi

# ---- 4. 目录结构 ---------------------------------------------------------
step "4/6  建目录结构"
for d in raw segments assets/voiceover assets/media output remotion scripts; do
  mkdir -p "$ROOT/$d"
done
ok "raw/ segments/ assets/{voiceover,media}/ output/ remotion/ scripts/"

# ---- 5. .mcp.json 就位 ---------------------------------------------------
step "5/6  .mcp.json(挂 ElevenLabs MCP)"
MCP="$ROOT/.mcp.json"
if [ -f "$MCP" ] && [ "${1:-}" != "--force" ]; then
  ok ".mcp.json 已存在(加 --force 覆盖)"
else
  cat > "$MCP" <<'JSON'
{
  "mcpServers": {
    "elevenlabs": {
      "command": "uvx",
      "args": ["elevenlabs-mcp"],
      "env": {
        "ELEVENLABS_API_KEY": "${ELEVENLABS_API_KEY}"
      }
    }
  }
}
JSON
  ok "已写入 .mcp.json"
fi
info "fal.ai 走 fal-ai-media 技能(非 MCP);FFmpeg/Remotion 是 CLI,无需 MCP。"

# ---- 6. 体检 -------------------------------------------------------------
step "6/6  体检 (doctor)"
check() { if have "$1"; then ok "$1 · $(command -v "$1")"; else err "$1 缺失"; fi; }
check ffmpeg; check ffprobe; check uv; check uvx; check node; check npm; check npx; check claude

printf "\n  ${BOLD}API Key:${RST}\n"
if [ -n "${ELEVENLABS_API_KEY:-}" ]; then ok "ELEVENLABS_API_KEY 已设置"; else
  warn "ELEVENLABS_API_KEY 未设置 —— ElevenLabs MCP 无法配音"
  info '设置:export ELEVENLABS_API_KEY="你的key"  (加进 ~/.zshrc 持久化)'
fi
if [ -n "${FAL_KEY:-}" ]; then ok "FAL_KEY 已设置"; else
  warn "FAL_KEY 未设置 —— fal.ai 生成类能力需要它(可选)"
fi

# Remotion 依赖(可选,首次 render 时 npx 会自动拉)
if [ -f "$ROOT/remotion/package.json" ]; then
  ok "Remotion 项目已初始化"
else
  info "Remotion 尚未初始化(需要时:cd remotion && npx create-video@latest)"
fi

# ---- 结语 ----------------------------------------------------------------
printf "\n${BOLD}────────────────────────────────────────────${RST}\n"
if [ "$MISSING" -eq 0 ]; then
  printf "${GRN}${BOLD}✅ 就绪。${RST} 接下来:\n"
  printf "   ${BOLD}cd %s && claude${RST}\n" "$ROOT"
  [ -z "${ELEVENLABS_API_KEY:-}" ] && printf "   ${DIM}(配音前记得 export ELEVENLABS_API_KEY)${RST}\n"
else
  printf "${YLW}${BOLD}⚠️  还差 %s 项${RST}(见上面 ❌)。补齐后重跑 ${BOLD}bash setup.sh${RST}\n" "$MISSING"
fi
printf "${BOLD}────────────────────────────────────────────${RST}\n"
exit 0
