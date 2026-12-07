"""
prepare_metadata.py — Build image-caption training metadata for SDXL LoRA.

Run AFTER data/facility_images arrives:
    python scripts/prepare_metadata.py --images data/facility_images --out data/facility_images/metadata.jsonl

Checks: unreadable files, duplicates (md5), small images (<512 short side),
EXIF orientation. Writes one JSON line per image:
    {"file_name": "...", "text": "<caption to review>"}

Captions are auto-drafted with a simple template as a starting point;
EVERY caption must be reviewed by hand — do not describe objects that are
not in the image (see handoff doc section 7 step 2).
"""

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageOps

IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def md5_of(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-side", type=int, default=0,
                    help="Exclude images whose short side is below this (e.g. 768 for SDXL@768 training)")
    args = ap.parse_args()

    img_dir = Path(args.images)
    files = sorted(p for p in img_dir.iterdir() if p.suffix.lower() in IMG_EXTS)
    if not files:
        raise FileNotFoundError(f"No images in {img_dir}")

    seen = {}
    records, problems, excluded = [], [], []
    for p in files:
        h = md5_of(p)
        if h in seen:
            problems.append(f"DUPLICATE: {p.name} == {seen[h]}")
            continue
        seen[h] = p.name
        try:
            with Image.open(p) as im:
                im = ImageOps.exif_transpose(im)
                w, hgt = im.size
                if im.mode != "RGB":
                    problems.append(f"NON-RGB: {p.name} mode={im.mode} (convert before training)")
                if min(w, hgt) < 512:
                    problems.append(f"SMALL: {p.name} {w}x{hgt} short side < 512")
                if max(w, hgt) > 4096:
                    problems.append(f"HUGE: {p.name} {w}x{hgt} — downscale before training")
        except Exception as e:
            problems.append(f"UNREADABLE: {p.name} ({e})")
            continue
        if args.min_side and min(w, hgt) < args.min_side:
            excluded.append(f"{p.name} ({w}x{hgt})")
            continue
        records.append({
            "file_name": p.name,
            "text": "TODO: describe this facility image in one accurate English sentence.",
            "width": w,
            "height": hgt,
        })

    Path(args.out).write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    print(f"images ok: {len(records)}  excluded by --min-side {args.min_side}: {len(excluded)}  problems: {len(problems)}")
    for line in problems:
        print(" -", line)
    print(f"metadata -> {args.out}")
    print("NEXT: review every 'text' caption by hand before training.")


if __name__ == "__main__":
    main()
