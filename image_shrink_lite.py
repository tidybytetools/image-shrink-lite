#!/usr/bin/env python3
"""image-shrink-lite: convert and compress local images to WebP, JPEG or PNG.

  image-shrink-lite photo.jpg                       # writes photo.webp next to it
  image-shrink-lite photos/ -o small/ --to jpeg --max-width 1600 --quality 80

Turns photos the right way up, removes hidden photo data (EXIF, GPS) by default,
and never changes your original files. Free and open source (MIT). Part of Tidy Byte Tools.
"""
import argparse
import logging
import os
import sys

from PIL import Image, ImageOps

__version__ = "1.0.0"
log = logging.getLogger("image-shrink-lite")
EXT = {"webp": ".webp", "jpeg": ".jpg", "png": ".png"}
READS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff")
Image.MAX_IMAGE_PIXELS = 80_000_000  # refuse "decompression bomb" images (about 9000 x 9000)


class InputError(ValueError):
    pass


def find_images(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                full = os.path.join(p, name)
                if os.path.isfile(full) and name.lower().endswith(READS):
                    out.append(full)
        elif os.path.isfile(p):
            out.append(p)
        else:
            raise InputError(f"Not found: {p}")
    return out


def shrink(src, dst, to="webp", quality=80, max_width=None, max_height=None, keep_exif=False):
    """Convert one image. Returns (old_bytes, new_bytes, (w, h))."""
    with Image.open(src) as im:
        im.load()
        exif = im.info.get("exif") if keep_exif else None
        im = ImageOps.exif_transpose(im)  # photos from phones stand up the right way
        if max_width or max_height:
            im.thumbnail((max_width or 10**6, max_height or 10**6), Image.LANCZOS)  # only ever shrinks
        if to == "jpeg":
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                bg = Image.new("RGB", im.size, (255, 255, 255))  # JPEG has no see-through: use white
                bg.paste(im, mask=im.split()[-1])
                im = bg
            elif im.mode != "RGB":
                im = im.convert("RGB")
            kw = dict(quality=quality, optimize=True, progressive=True)
        elif to == "webp":
            if im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGBA" if "A" in im.mode or im.mode == "P" else "RGB")
            kw = dict(quality=quality, method=6)
        else:
            kw = dict(optimize=True)
        if exif:
            kw["exif"] = exif
        tmp = dst + ".tmp"
        im.save(tmp, format=to.upper(), **kw)
        size = im.size
    os.replace(tmp, dst)
    return os.path.getsize(src), os.path.getsize(dst), size


def kb(n):
    return f"{n / 1024:.1f} KB"


def change(old, new):
    if not old or new == old:
        return "same size"
    pct = round(abs(old - new) * 100 / old)
    return f"{pct}% smaller" if new < old else f"{pct}% bigger (try a lower --quality or another --to)"


def main(argv=None):
    p = argparse.ArgumentParser(prog="image-shrink-lite", description="Convert and compress local images to WebP, JPEG or PNG.")
    p.add_argument("inputs", nargs="+", help="image files or folders")
    p.add_argument("-o", "--outdir", help="folder for the new files (default: next to each original)")
    p.add_argument("--to", choices=sorted(EXT), default="webp", help="output format (default webp)")
    p.add_argument("--quality", type=int, default=80, help="1-100, lower = smaller file (default 80)")
    p.add_argument("--max-width", type=int, help="shrink wider images to this width")
    p.add_argument("--max-height", type=int, help="shrink taller images to this height")
    p.add_argument("--keep-exif", action="store_true", help="keep photo data like camera and GPS (removed by default)")
    p.add_argument("--overwrite", action="store_true", help="replace output files that are already there")
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO if a.verbose else logging.WARNING, format="%(message)s")
    if not 1 <= a.quality <= 100:
        p.error("--quality must be 1 to 100")
    for v in (a.max_width, a.max_height):
        if v is not None and v < 1:
            p.error("--max-width and --max-height must be 1 or more")
    try:
        files = find_images(a.inputs)
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not files:
        print("error: no images found", file=sys.stderr)
        return 2
    if a.outdir:
        os.makedirs(a.outdir, exist_ok=True)
    ok = failed = skipped = 0
    before = after = 0
    for src in files:
        base = os.path.splitext(os.path.basename(src))[0] + EXT[a.to]
        dst = os.path.join(a.outdir or os.path.dirname(src) or ".", base)
        if os.path.abspath(dst) == os.path.abspath(src):
            dst = os.path.join(os.path.dirname(dst), os.path.splitext(base)[0] + "-small" + EXT[a.to])
        if os.path.exists(dst) and not a.overwrite:
            print(f"SKIP {src} -> {dst} (already there; add --overwrite)")
            skipped += 1
            continue
        try:
            old, new, (w, h) = shrink(src, dst, a.to, a.quality, a.max_width, a.max_height, a.keep_exif)
        except Exception as e:  # one bad file must not stop the rest
            print(f"FAIL {src}: {e}")
            failed += 1
            try:
                os.remove(dst + ".tmp")
            except OSError:
                pass
            continue
        ok += 1
        before += old
        after += new
        print(f"OK   {src} -> {dst} ({kb(old)} -> {kb(new)}, {change(old, new)}, {w}x{h})")
    print(f"{ok} done, {skipped} skipped, {failed} failed. {kb(before)} -> {kb(after)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
