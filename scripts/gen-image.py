#!/usr/bin/env python3
"""
gen-image.py — 通过 gptnb(OpenAI 兼容)生成图片,存到 assets/media/

用法:
  python3 scripts/gen-image.py "一间温暖的小咖啡馆,清晨阳光"
  python3 scripts/gen-image.py "赛博朋克城市夜景" --model gpt-image-2 --size 1024x1536
  python3 scripts/gen-image.py "封面:AI帮小店省时间" --out cover.png

可选模型(gptnb 里可用):
  gpt-image-1-mini(便宜) / gpt-image-1 / gpt-image-1.5 / gpt-image-2
  gemini-2.5-flash-image / gemini-3.1-flash-image-preview / gemini-3-pro-image-preview
"""
import os, sys, json, base64, argparse, urllib.request, urllib.error, datetime, re


def main():
    ap = argparse.ArgumentParser(description="通过 gptnb 生成图片")
    ap.add_argument("prompt", help="画面描述")
    ap.add_argument("--model", default="gpt-image-1", help="模型(默认 gpt-image-1)")
    ap.add_argument("--size", default="1024x1024", help="尺寸,如 1024x1024 / 1024x1536(竖) / 1536x1024(横)")
    ap.add_argument("--n", type=int, default=1, help="生成张数")
    ap.add_argument("--out", default=None, help="输出文件名(默认按时间+描述自动命名)")
    args = ap.parse_args()

    key = os.environ.get("GPTNB_API_KEY")
    base = os.environ.get("GPTNB_BASE_URL", "https://api.gptnb.ai/v1")
    if not key:
        sys.exit("❌ 未设置 GPTNB_API_KEY(zsh 终端会自动加载;别处运行请先 export GPTNB_API_KEY=...)")

    url = base.rstrip("/") + "/images/generations"
    payload = {"model": args.model, "prompt": args.prompt, "n": args.n, "size": args.size}
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"❌ HTTP {e.code}: {e.read().decode(errors='replace')[:600]}")
    except Exception as e:
        sys.exit(f"❌ 请求失败: {e}")

    here = os.path.dirname(os.path.abspath(__file__))
    media = os.path.normpath(os.path.join(here, "..", "assets", "media"))
    os.makedirs(media, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = re.sub(r"[^a-z0-9]+", "-", args.prompt.lower())[:40].strip("-") or "img"

    saved = []
    for i, item in enumerate(data.get("data", [])):
        if item.get("b64_json"):
            raw = base64.b64decode(item["b64_json"])
        elif item.get("url"):
            with urllib.request.urlopen(item["url"], timeout=300) as r:
                raw = r.read()
        else:
            continue
        if args.out:
            name = args.out if args.n == 1 else re.sub(r"(\.\w+)?$", f"-{i+1}\\1", args.out, count=1)
        else:
            name = f"{stamp}-{slug}{'' if args.n == 1 else '-' + str(i + 1)}.png"
        if not name.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            name += ".png"
        path = name if os.path.isabs(name) else os.path.join(media, name)
        with open(path, "wb") as f:
            f.write(raw)
        saved.append(path)

    if not saved:
        sys.exit(f"❌ 没拿到图片。原始返回前 600 字:\n{json.dumps(data, ensure_ascii=False)[:600]}")
    for p in saved:
        print("✅", p)


if __name__ == "__main__":
    main()
