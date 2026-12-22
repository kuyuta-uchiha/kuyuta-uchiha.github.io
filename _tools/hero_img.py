#!/usr/bin/env python3
"""題名の絵を、決まった形にして img/hero/ に置く。

使い方:
  python3 _tools/hero_img.py 元の画像 名前
  例: python3 _tools/hero_img.py ~/Downloads/iou.png iou-sen

名前は、ページのファイル名から .html を取ったもの（articles/iou-sen.html なら iou-sen）。
診断のタイプ別ページだけ、shindan-キー（shindan/sulfur.html なら shindan-sulfur）。
置いたあと python3 _tools/yz.py all を回すと、題名の下に絵が入る。

元の画像は PNG・JPG・WebP のどれでもよい。
- 地が透明な絵: そのまま使う。
- 地が白い絵: 白に近い色を真っ白にそろえる（ページ側で地の色になじませる）。
横幅は 1400px にそろえ、200KB を超えたら 1200px に落とす。
ffmpeg と cwebp を使う（どちらも Homebrew で入る）。
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 200 * 1024


def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"失敗: {' '.join(cmd)}\n{r.stderr[-400:]}")
    return r.stdout


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, name = os.path.expanduser(sys.argv[1]), sys.argv[2]
    if not os.path.exists(src):
        sys.exit(f"元の画像がありません: {src}")
    out = os.path.join(ROOT, "img", "hero", name + ".webp")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    probe = run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                "stream=width,height,pix_fmt", "-of", "csv=p=0", src).strip().split(",")
    w, h, fmt = int(probe[0]), int(probe[1]), probe[2]
    alpha = any(k in fmt for k in ("rgba", "bgra", "argb", "abgr", "yuva", "ya", "pal8"))
    if abs(w / h - 16 / 9) > 0.12:
        print(f"注意: 縦横の比が 16:9 から離れています（{w}x{h}）。そのまま置きます。")
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, "a.png")
        for width in (1400, 1200):
            vf = f"scale='min({width},iw)':-2:flags=lanczos"
            if alpha:
                run("ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf", vf + ",format=rgba", "-frames:v", "1", png)
                run("cwebp", "-quiet", "-q", "70", "-alpha_q", "60", "-m", "6", png, "-o", out)
            else:
                # 白に近い色（242以上）を真っ白に。ページ側の multiply で地の色になる
                vf += ",format=rgb24,lutrgb=r='if(gte(val,242),255,val)':g='if(gte(val,242),255,val)':b='if(gte(val,242),255,val)'"
                run("ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf", vf, "-frames:v", "1", png)
                run("cwebp", "-quiet", "-q", "80", "-m", "6", png, "-o", out)
            if os.path.getsize(out) <= LIMIT:
                break
    kb = os.path.getsize(out) / 1024
    print(f"置きました: img/hero/{name}.webp（{'透明の地' if alpha else '白い地'}、{kb:.0f}KB）")
    print("続けて python3 _tools/yz.py all を回してください。")


if __name__ == "__main__":
    main()
