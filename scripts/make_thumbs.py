"""Generate 640px-wide WebP thumbnails for shop grid images.

Run from repo root:  python scripts/make_thumbs.py
Creates thumbs/<same path>.webp next to each source image (max width 640).
Shop cards display at ~310px, so 640 covers retina. Originals untouched.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MAX_W = 640
QUALITY = 78
EXTS = {".jpg", ".jpeg", ".png", ".webp"}
SKIP_DIRS = {"thumbs", ".git", "node_modules"}

made = skipped = 0
for src in ROOT.rglob("*"):
    if src.suffix.lower() not in EXTS or not src.is_file():
        continue
    if any(part in SKIP_DIRS for part in src.relative_to(ROOT).parts):
        continue
    if "logo" in src.name.lower() or "icon" in src.name.lower():
        continue
    rel = src.relative_to(ROOT)
    out = ROOT / "thumbs" / rel.with_suffix(".webp")
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        skipped += 1
        continue
    try:
        with Image.open(src) as im:
            im = im.convert("RGB")
            if im.width > MAX_W:
                im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
            out.parent.mkdir(parents=True, exist_ok=True)
            im.save(out, "WEBP", quality=QUALITY, method=6)
        made += 1
        print(f"{rel} -> thumbs/{rel.with_suffix('.webp')}  {out.stat().st_size//1024} KB")
    except Exception as e:
        print(f"SKIP {rel}: {e}")
print(f"\nDone: {made} thumbnails created, {skipped} already up to date.")
