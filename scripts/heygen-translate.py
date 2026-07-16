#!/usr/bin/env python3
"""
heygen-translate.py — 用 HeyGen 把视频翻译成英文(克隆声音 + 对口型)

用法:
  export HEYGEN_API_KEY="你的key"
  python3 scripts/heygen-translate.py "output/健身房训练.mp4"
  python3 scripts/heygen-translate.py 某视频.mp4 --lang "English (United States)"

流程:上传素材 → 创建翻译任务 → 轮询 → 下载。输出 <名>-EN-HeyGen.mp4 到 ../output/
注意:按视频时长扣 HeyGen credit,先拿短视频试。
"""
import os, sys, time, json, argparse, urllib.request, urllib.error, mimetypes

UPLOAD = "https://upload.heygen.com/v1/asset"
TRANSLATE = "https://api.heygen.com/v2/video_translate"

def call(url, key, data=None, method="GET", ctype=None, timeout=600):
    h = {"X-Api-Key": key}
    if ctype: h["Content-Type"] = ctype
    return urllib.request.urlopen(
        urllib.request.Request(url, data=data, method=method, headers=h), timeout=timeout)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--lang", default="English")
    ap.add_argument("--title", default=None)
    args = ap.parse_args()

    key = os.environ.get("HEYGEN_API_KEY")
    if not key: sys.exit("❌ 未设置 HEYGEN_API_KEY")
    src = os.path.abspath(args.video)
    if not os.path.exists(src): sys.exit(f"❌ 找不到: {src}")
    title = args.title or (os.path.splitext(os.path.basename(src))[0])

    # 1) 上传素材
    print(f"→ 上传素材: {os.path.basename(src)} ({os.path.getsize(src)//1048576}MB)")
    ctype = mimetypes.guess_type(src)[0] or "video/mp4"
    with open(src, "rb") as f: raw = f.read()
    try:
        r = json.load(call(UPLOAD, key, data=raw, method="POST", ctype=ctype))
    except urllib.error.HTTPError as e:
        sys.exit(f"❌ 上传失败 {e.code}: {e.read().decode(errors='replace')[:600]}")
    video_url = (r.get("data") or {}).get("url")
    if not video_url: sys.exit(f"❌ 上传未返回 url: {json.dumps(r)[:500]}")
    print("  ✓ 素材已上传")

    # 2) 创建翻译
    body = json.dumps({
        "video_url": video_url,
        "output_language": args.lang,
        "title": title + "-EN",
        "speaker_num": 1,
        "enable_dynamic_duration": True,
    }).encode()
    try:
        r = json.load(call(TRANSLATE, key, data=body, method="POST", ctype="application/json"))
    except urllib.error.HTTPError as e:
        sys.exit(f"❌ 创建翻译失败 {e.code}: {e.read().decode(errors='replace')[:600]}")
    if r.get("error"): sys.exit(f"❌ {r['error']}")
    tid = (r.get("data") or {}).get("video_translate_id")
    if not tid: sys.exit(f"❌ 未拿到 video_translate_id: {json.dumps(r)[:500]}")
    print(f"  ✓ 任务 id={tid}")

    # 3) 轮询
    while True:
        st = (json.load(call(f"{TRANSLATE}/{tid}", key)).get("data") or {})
        s = st.get("status")
        if s == "success":
            out_url = st.get("url"); print("  ✅ 翻译完成"); break
        if s in ("failed", "fail", "error"):
            sys.exit(f"❌ 翻译失败: {st.get('message', st)}")
        print(f"  …{s}"); time.sleep(20)

    # 4) 下载
    out_dir = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output"))
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{title}-EN-HeyGen.mp4")
    with urllib.request.urlopen(out_url, timeout=900) as resp, open(out, "wb") as f:
        f.write(resp.read())
    print(f"✅ 英文版(带口型)已保存: {out}")

if __name__ == "__main__":
    main()
