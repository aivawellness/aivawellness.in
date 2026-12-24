"""Compress site images in place: same filename, same format, max 1600px.
WebP q80, JPEG q82, PNG optimized/quantized. Skips files under 250 KB
and files where compression gains less than 8%."""
import io, os
from PIL import Image

EXTS = ("jpg", "jpeg", "png", "webp")
before = after = count = 0
for root, dirs, files in os.walk("."):
    if ".git" in root:
        continue
    dirs[:] = [d for d in dirs if d != ".git"]
    for name in files:
        ext = name.lower().rsplit(".", 1)[-1]
        if ext not in EXTS:
            continue
        path = os.path.join(root, name)
        size = os.path.getsize(path)
        if size < 250_000:
            continue
        try:
            im = Image.open(path); im.load()
        except Exception as e:
            print("skip", path, e); continue
        if max(im.size) > 1600:
            im.thumbnail((1600, 1600), Image.LANCZOS)
        buf = io.BytesIO()
        if ext == "webp":
            im.save(buf, "WEBP", quality=80, method=6)
        elif ext in ("jpg", "jpeg"):
            im.convert("RGB").save(buf, "JPEG", quality=82, optimize=True, progressive=True)
        elif im.mode in ("RGBA", "LA"):
            im.save(buf, "PNG", optimize=True)
        else:
            im.convert("RGB").quantize(colors=256, method=Image.MEDIANCUT).save(buf, "PNG", optimize=True)
        data = buf.getvalue()
        if len(data) >= size * 0.92:
            continue
        with open(path, "wb") as fh:
            fh.write(data)
        before += size; after += len(data); count += 1
        print(f"{path}: {size//1024} KB -> {len(data)//1024} KB")
print(f"\n{count} images: {before/1e6:.1f} MB -> {after/1e6:.1f} MB")
