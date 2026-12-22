r"""
Optional API route: send reference images (your face, a game frame, logos) plus a
prompt to OpenAI's image-edit API and save 16:9 variants.

This needs an OpenAI API key with billing credit (separate from a ChatGPT plan).
If you only have a ChatGPT subscription, use the browser route in SKILL.md instead.

Usage:
  python make_thumbnail.py --out ./thumbnail --prompt-file prompt.txt \
      --scene frame.png [--ref extra.png ...] [-n 3] [--dry-run]

Reference images:
  Default face photos come from  <THUMB_REFS_DIR>/face/
  Default logos come from        <THUMB_REFS_DIR>/logos/
  THUMB_REFS_DIR defaults to ./refs . Nothing in those folders is ever committed.

Model: defaults to gpt-image-2.6-sunburst (gpt-image-1 was shut down in October 2026).
Change it with --model or the OPENAI_IMAGE_MODEL environment variable.

Key: read from the OPENAI_API_KEY environment variable only. It is never printed,
logged or written to disk.
"""
import argparse, base64, io, json, os, sys, time
from pathlib import Path

REFS = Path(os.environ.get("THUMB_REFS_DIR", "refs"))
FACE_DIR = REFS / "face"
LOGO_DIR = REFS / "logos"
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}


def images_in(folder, limit):
    if not folder.exists():
        return []
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMG_EXT)
    return files[:limit]


def to_upload(path, max_side=2048):
    """Re-encode to PNG/JPEG bytes, downscaled so uploads stay small."""
    from PIL import Image
    im = Image.open(path)
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    im.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    if im.mode == "RGBA":
        im.save(buf, "PNG")
        return (path.stem + ".png", buf.getvalue(), "image/png")
    im.save(buf, "JPEG", quality=95)
    return (path.stem + ".jpg", buf.getvalue(), "image/jpeg")


def crop_16_9(png_bytes, width=1920):
    from PIL import Image
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    w, h = im.size
    target_h = round(w * 9 / 16)
    if target_h <= h:
        top = (h - target_h) // 2
        im = im.crop((0, top, w, top + target_h))
    else:
        target_w = round(h * 16 / 9)
        left = (w - target_w) // 2
        im = im.crop((left, 0, left + target_w, h))
    return im.resize((width, round(width * 9 / 16)), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="output folder (created)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt")
    g.add_argument("--prompt-file")
    ap.add_argument("--scene", action="append", default=[], help="game frame(s) for this video")
    ap.add_argument("--ref", action="append", default=[], help="extra reference image(s)")
    ap.add_argument("--no-face", action="store_true")
    ap.add_argument("--no-logos", action="store_true")
    ap.add_argument("--max-face", type=int, default=3)
    ap.add_argument("-n", type=int, default=3, help="number of variants")
    ap.add_argument("--size", default="1536x1024", choices=["1024x1024", "1536x1024", "1024x1536", "auto"])
    ap.add_argument("--quality", default="high", choices=["low", "medium", "high", "auto"])
    ap.add_argument("--model", default=os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-2.6-sunburst"))
    ap.add_argument("--dry-run", action="store_true", help="list what would be sent; spend nothing")
    a = ap.parse_args()

    prompt = a.prompt if a.prompt else Path(a.prompt_file).read_text(encoding="utf-8").strip()

    refs = [("scene", Path(p)) for p in a.scene]
    if not a.no_face:
        refs += [("face", p) for p in images_in(FACE_DIR, a.max_face)]
    if not a.no_logos:
        refs += [("logo", p) for p in images_in(LOGO_DIR, 6)]
    refs += [("extra", Path(p)) for p in a.ref]

    missing = [str(p) for _, p in refs if not p.exists()]
    if missing:
        sys.exit("Missing reference files:\n  " + "\n  ".join(missing))
    if not refs:
        sys.exit(f"No reference images. Put photos in {FACE_DIR} and logos in {LOGO_DIR}, or pass --scene/--ref.")
    if len(refs) > 16:
        sys.exit(f"{len(refs)} references; the API takes at most 16.")

    print(f"Model: {a.model}  size: {a.size}  quality: {a.quality}  variants: {a.n}")
    print("References (image numbers the prompt can use):")
    for i, (label, p) in enumerate(refs, 1):
        print(f"  image {i} [{label}] {p}")
    print("Prompt:\n" + prompt + "\n")
    if a.dry_run:
        print("Dry run: nothing sent, nothing charged.")
        return

    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        sys.exit("OPENAI_API_KEY is not set. Set it as an environment variable (never in a file in this repo).")

    from openai import OpenAI
    client = OpenAI(api_key=key)
    uploads = [to_upload(p) for _, p in refs]

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    try:
        res = client.images.edit(model=a.model, image=uploads, prompt=prompt,
                                 n=a.n, size=a.size, quality=a.quality)
    except Exception as e:  # show the API's message, never the key
        sys.exit(f"API error: {type(e).__name__}: {e}")

    saved = []
    for i, item in enumerate(res.data, 1):
        raw = base64.b64decode(item.b64_json)
        (out / f"thumb_{stamp}_v{i}_raw.png").write_bytes(raw)
        fin = out / f"thumb_{stamp}_v{i}_1920x1080.png"
        crop_16_9(raw).save(fin, "PNG")
        saved.append(str(fin))
    (out / f"thumb_{stamp}_log.json").write_text(json.dumps({
        "model": a.model, "size": a.size, "quality": a.quality, "prompt": prompt,
        "refs": [{"label": l, "path": str(p)} for l, p in refs], "outputs": saved,
    }, indent=2), encoding="utf-8")
    print("Saved:")
    for s in saved:
        print("  " + s)


if __name__ == "__main__":
    main()
