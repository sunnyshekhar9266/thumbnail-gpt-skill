"""
Add lettering, stickers, arrows and logos to a finished picture. Offline and free (Pillow only).

  python add_text.py --image raw.png --spec spec.json --font Bold.ttf --out thumbnail.jpg

spec.json (every part is optional, positions are pixels on a 1920x1080 canvas):
  {"darken_bottom": true,
   "text":     [{"t": "$0", "x": 45, "y": 985, "size": 420, "color": "#ff1c20", "anchor": "ls"}],
   "stickers": [{"t": "EP 8", "x": 660, "y": 895, "size": 58, "angle": 4}],
   "arrows":   [{"from": [1240, 215], "bend": [1120, 160], "to": [1000, 290]}],
   "logos":    [{"file": "game.png", "x": 40, "y": 40, "width": 230}]}

Text anchors are Pillow anchors: "ls" = left, baseline; "ms" = middle; "rs" = right.
Also writes <out>_phone.png, the size at which most viewers see it.
"""
import argparse, json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1920, 1080
RED = "#ff1c20"


def load_font(path, size):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([900])  # variable fonts: heaviest weight
    except (OSError, AttributeError, NotImplementedError):
        pass
    return f


def shadow(im, mask, blur=16):
    im.paste((0, 0, 0), (0, 0, W, H), mask.filter(ImageFilter.GaussianBlur(blur)))


def darken_bottom(im):
    m = Image.new("L", (1, H))
    m.putdata([int(210 * min(1, max(0, (y - 620) / 400))) for y in range(H)])
    im.paste((4, 5, 10), (0, 0, W, H), m.resize((W, H)))


def add_text(im, s, font):
    f = load_font(font, s["size"])
    pos, a = (s["x"], s["y"]), s.get("anchor", "ls")
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).text(pos, s["t"], font=f, anchor=a, fill=255, stroke_width=16)
    shadow(im, m)
    ImageDraw.Draw(im).text(pos, s["t"], font=f, anchor=a, fill=s.get("color", "white"),
                            stroke_width=max(5, s["size"] // 34), stroke_fill="black")


def add_sticker(im, s, font):
    k, z = 3, s["size"]
    f = load_font(font, z * k)
    w, h = int(f.getlength(s["t"])) + z * k, int(z * 1.45 * k)
    st = Image.new("RGBA", (w, h), s.get("color", RED))
    ImageDraw.Draw(st).text((w / 2, h / 2), s["t"], font=f, anchor="mm", fill="white")
    st = st.rotate(s.get("angle", 4), expand=True, resample=Image.BICUBIC)
    st = st.resize((st.width // k, st.height // k), Image.LANCZOS)
    m = Image.new("L", (W, H))
    m.paste(st.getchannel("A"), (s["x"] + 6, s["y"] + 10))
    shadow(im, m, 12)
    im.paste(st, (s["x"], s["y"]), st)


def add_arrow(im, s):
    k, w = 3, s.get("width", 30)
    (x0, y0), (x1, y1), (x2, y2) = s["from"], s["bend"], s["to"]
    pts = [((1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2,
            (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2) for t in (i / 89 for i in range(90))]
    ang = math.atan2(pts[-1][1] - pts[-8][1], pts[-1][0] - pts[-8][0])
    dots = [(x, y, w * (.6 + .4 * i / 90) / 2) for i, (x, y) in enumerate(pts)]
    dots += [(x2 + q * math.cos(ang + a), y2 + q * math.sin(ang + a), w / 2) for a in (2.5, -2.5) for q in range(0, 86, 2)]
    lay = Image.new("RGBA", (W * k, H * k))
    d = ImageDraw.Draw(lay)
    for col, extra in (("white", 9), (s.get("color", RED), 0)):  # outline first
        for x, y, r in dots:
            r += extra
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=col)
    lay = lay.resize((W, H), Image.LANCZOS)
    im.paste(lay, (0, 0), lay)


def add_logo(im, s, base):
    p = Path(s["file"])
    g = Image.open(p if p.is_absolute() else base / p).convert("RGBA")
    g = g.crop(g.getchannel("A").getbbox())
    g = g.resize((s["width"], round(g.height * s["width"] / g.width)), Image.LANCZOS)
    m = Image.new("L", (W, H))
    m.paste(g.getchannel("A"), (s["x"] + 5, s["y"] + 8))
    shadow(im, m)
    im.paste(g, (s["x"], s["y"]), g)


def main():
    ap = argparse.ArgumentParser(description="Add lettering, stickers, arrows and logos to a thumbnail.")
    for name in ("image", "spec", "font", "out"):
        ap.add_argument("--" + name, required=True)
    a = ap.parse_args()
    spec_path = Path(a.spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    im = ImageOps.fit(Image.open(a.image).convert("RGB"), (W, H), Image.LANCZOS)
    if spec.get("darken_bottom"):
        darken_bottom(im)
    for s in spec.get("logos", []):
        add_logo(im, s, spec_path.parent)
    for s in spec.get("text", []):
        add_text(im, s, a.font)
    for s in spec.get("stickers", []):
        add_sticker(im, s, a.font)
    for s in spec.get("arrows", []):
        add_arrow(im, s)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=94) if out.suffix.lower() in (".jpg", ".jpeg") else im.save(out)
    phone = out.with_name(out.stem + "_phone.png")
    im.resize((168, 94), Image.LANCZOS).save(phone)
    mb = out.stat().st_size / 1e6
    print(f"Saved {out} ({mb:.2f} MB) and {phone}")
    if mb > 2:
        print("Over 2 MB: save as .jpg for YouTube.")


if __name__ == "__main__":
    main()
