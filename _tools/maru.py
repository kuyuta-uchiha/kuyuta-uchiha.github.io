"""温泉地の絵から、一覧などに出す小さな丸い絵（img/maru/）を作る。記事の題名の絵からも作る。

使い方: 温泉地の絵（img/hero/onsen-<slug>.webp）を足したら、1回だけ動かす。
  python3 _tools/maru.py            まだ無い分だけ作る
  python3 _tools/maru.py kusatsu    作り直す
Pillow（python3 -m pip install pillow）が要る。組み立て（yz.py）では使わない。
線の多い所を自動でさがして四角く切り取り、墨と生成りの2色にする。よその絵は使わない。
"""
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tsukuru(f, out, s=228):
    from PIL import Image, ImageFilter, ImageOps
    i = Image.open(f).convert("RGBA")
    b = Image.new("RGBA", i.size, (255, 255, 255, 255))
    b.alpha_composite(i)
    g = b.convert("L")
    ink = ImageOps.invert(g).resize((g.size[0] // 8, g.size[1] // 8), Image.BOX)
    px, (w, h) = ink.load(), ink.size
    q = int(min(w, h) * .78)
    _, x, y = max((sum(px[a, c] for a in range(x, x + q, 3) for c in range(y, y + q, 3)) * (1 - .25 * abs((x + q / 2) / w - .5)), x, y)
                  for x in range(0, w - q + 1, 2) for y in range(0, h - q + 1, 2))
    c = g.crop((x * 8, y * 8, (x + q) * 8, (y + q) * 8)).filter(ImageFilter.MinFilter(3)).resize((s, s), Image.LANCZOS)
    c = ImageOps.autocontrast(c, cutoff=(1, 20)).point(lambda v: int(255 * (v / 255) ** 1.7))
    ImageOps.colorize(c, (40, 26, 14), (247, 241, 232)).save(out, quality=82)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "img/maru"), exist_ok=True)
    for f in sorted(glob.glob(os.path.join(ROOT, "img/hero/*.webp"))):
        k = os.path.basename(f)
        out = os.path.join(ROOT, "img/maru", k)
        if not os.path.exists(out) or k[:-5].removeprefix("onsen-") in sys.argv[1:]:
            tsukuru(f, out)
            print("作った", k)
