#!/usr/bin/env python3
"""
dub-en.py — 用 ElevenLabs Dubbing 把中文口播视频配成英文(克隆你的声音,不做对口型)

它做:转写中文 → 翻译英文 → 用你的音色说英文 → 自动对齐时长 → 输出英文版视频。

用法:
  export ELEVENLABS_API_KEY="你的key"        # 需要含 Dubbing 的套餐(Creator 起)
  python3 scripts/dub-en.py "output/剪辑v2/小企业博览会-v2.mp4"
  python3 scripts/dub-en.py 某视频.mp4 --source zh --target en

输出:与源同名的 <名>-EN.mp4,放到 ../output/
"""
import os, sys, time, argparse, urllib.request, urllib.error, json, mimetypes, uuid

API = "https://api.elevenlabs.io/v1/dubbing"

def multipart(fields, filepath):
    boundary = "----dub" + uuid.uuid4().hex
    CRLF = b"\r\n"
    body = b""
    for k, v in fields.items():
        body += b"--" + boundary.encode() + CRLF
        body += f'Content-Disposition: form-data; name="{k}"'.encode() + CRLF + CRLF
        body += str(v).encode() + CRLF
    fn = os.path.basename(filepath)
    ctype = mimetypes.guess_type(fn)[0] or "video/mp4"
    with open(filepath, "rb") as f:
        data = f.read()
    body += b"--" + boundary.encode() + CRLF
    body += f'Content-Disposition: form-data; name="file"; filename="{fn}"'.encode() + CRLF
    body += f"Content-Type: {ctype}".encode() + CRLF + CRLF
    body += data + CRLF
    body += b"--" + boundary.encode() + b"--" + CRLF
    return body, f"multipart/form-data; boundary={boundary}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--source", default="zh")
    ap.add_argument("--target", default="en")
    ap.add_argument("--speakers", type=int, default=1)
    args = ap.parse_args()

    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("❌ 未设置 ELEVENLABS_API_KEY(需含 Dubbing 的套餐)")
    src = os.path.abspath(args.video)
    if not os.path.exists(src):
        sys.exit(f"❌ 找不到文件: {src}")

    print(f"→ 上传并创建配音任务: {os.path.basename(src)} ({args.source}→{args.target})")
    body, ctype = multipart(
        {"target_lang": args.target, "source_lang": args.source,
         "num_speakers": args.speakers, "watermark": "false"}, src)
    req = urllib.request.Request(API, data=body, method="POST",
        headers={"xi-api-key": key, "Content-Type": ctype})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        sys.exit(f"❌ 创建失败 HTTP {e.code}: {e.read().decode(errors='replace')[:500]}")
    did = r.get("dubbing_id")
    if not did:
        sys.exit(f"❌ 没拿到 dubbing_id: {r}")
    print(f"  dubbing_id={did} · 预计 {r.get('expected_duration_sec','?')}s")

    # 轮询
    status_url = f"{API}/{did}"
    while True:
        st = json.load(urllib.request.urlopen(
            urllib.request.Request(status_url, headers={"xi-api-key": key}), timeout=60))
        s = st.get("status")
        if s == "dubbed":
            print("  ✅ 配音完成"); break
        if s == "failed":
            sys.exit(f"❌ 配音失败: {st.get('error', st)}")
        print(f"  …{s}"); time.sleep(15)

    # 下载
    out_dir = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output"))
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(src))[0]
    out = os.path.join(out_dir, f"{base}-EN.mp4")
    dl = f"{API}/{did}/audio/{args.target}"
    with urllib.request.urlopen(
            urllib.request.Request(dl, headers={"xi-api-key": key}), timeout=600) as resp, open(out, "wb") as f:
        f.write(resp.read())
    print(f"✅ 英文版已保存: {out}")

if __name__ == "__main__":
    main()
