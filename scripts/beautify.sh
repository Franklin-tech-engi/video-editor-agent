#!/usr/bin/env bash
# =============================================================================
#  beautify.sh — 视频美颜(磨皮 + 提亮 + 显白),口播出镜用
#  纯 FFmpeg,全画面处理(非人脸识别);干净重编码,不产生时间戳跳变/丢音
#
#  用法:
#    bash scripts/beautify.sh 输入.mp4                 # 默认中档
#    bash scripts/beautify.sh 输入.mp4 light           # 轻档
#    bash scripts/beautify.sh 输入.mp4 strong 输出.mp4  # 强档+指定输出
#
#  档位:light(自然) / medium(推荐) / strong(明显)
#  输出:<名>-美颜.mp4,放到 ../output/
# =============================================================================
set -uo pipefail
IN="${1:?用法: beautify.sh <输入视频> [light|medium|strong] [输出]}"
LV="${2:-medium}"
[ ! -f "$IN" ] && { echo "❌ 找不到文件: $IN"; exit 1; }

# 各档滤镜:bilateral=磨皮(sigmaS空间/sigmaR色彩阈值)· eq=提亮 · colorbalance=偏冷显白 · curves=提中间调 · unsharp=找回细节
case "$LV" in
  light)  VF="bilateral=sigmaS=4:sigmaR=0.08,eq=brightness=0.03:contrast=1.02:saturation=1.03,colorbalance=bm=0.03,curves=all='0/0.02 0.5/0.54 1/1',unsharp=3:3:0.3";;
  medium) VF="bilateral=sigmaS=7:sigmaR=0.11,eq=brightness=0.05:contrast=1.03:saturation=1.05,colorbalance=rm=-0.02:bm=0.05,curves=all='0/0.03 0.5/0.56 1/1',unsharp=5:5:0.4";;
  strong) VF="bilateral=sigmaS=11:sigmaR=0.15,eq=brightness=0.07:contrast=1.03:saturation=1.06,colorbalance=rm=-0.03:bm=0.07,curves=all='0/0.04 0.5/0.58 1/1',unsharp=5:5:0.3";;
  *) echo "❌ 档位只能 light/medium/strong"; exit 1;;
esac

OUTDIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../output" && pwd)"
mkdir -p "$OUTDIR"
BASE="$(basename "${IN%.*}")"
OUT="${3:-$OUTDIR/${BASE}-美颜.mp4}"

echo "🎨 美颜中($LV 档)… $BASE"
ffmpeg -y -i "$IN" -map 0:v:0 -map 0:a:0 -dn \
  -vf "$VF" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -c:a copy -write_tmcd 0 -movflags +faststart -avoid_negative_ts make_zero \
  "$OUT" 2>&1 | tail -2
echo ""
echo "✅ 输出: $OUT"
echo "   原片未动。不满意就换档位(light/medium/strong)重跑。"
