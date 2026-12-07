"""
evaluate.py — CLIP Score and FID for Before/After comparison.

CLIP Score (higher is better), per generation_log.json mapping:
    python scripts/evaluate.py clip --log outputs/before/generation_log.json
    python scripts/evaluate.py clip --log outputs/after/generation_log.json

FID (lower is better), generated images vs held-out REAL facility images:
    python scripts/evaluate.py fid --gen outputs/before --real data/facility_images_fid_ref
    python scripts/evaluate.py fid --gen outputs/after  --real data/facility_images_fid_ref

Note: the real FID reference set must NOT overlap with training images.
With only ~50 real images, FID is unstable — report the sample size.
"""

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("HF_HOME", r"D:\6000Q_projiect\.hf-cache")

import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from PIL import Image  # noqa: E402
from torchmetrics.image.fid import FrechetInceptionDistance  # noqa: E402
from torchvision import transforms  # noqa: E402
from transformers import CLIPModel, CLIPProcessor  # noqa: E402

IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
CLIP_MODEL = "openai/clip-vit-large-patch14"


def load_images_from_dir(d: Path):
    files = sorted(p for p in d.iterdir() if p.suffix.lower() in IMG_EXTS)
    if not files:
        raise FileNotFoundError(f"No images found in {d}")
    return files


def _to_tensor(out):
    # transformers 5.x returns BaseModelOutputWithPooling; older versions return a tensor.
    return out if torch.is_tensor(out) else out.pooler_output


def run_clip(log_path: str):
    log = json.loads(Path(log_path).read_text(encoding="utf-8"))
    gens = log["generations"]
    base = Path(log_path).parent

    model = CLIPModel.from_pretrained(CLIP_MODEL).to("cuda").eval()
    processor = CLIPProcessor.from_pretrained(CLIP_MODEL)

    per_prompt = {}
    scores = []
    with torch.no_grad():
        for g in gens:
            img = Image.open(base / g["file"]).convert("RGB")
            inputs = processor(text=[g["prompt"]], images=[img], return_tensors="pt",
                               padding=True, truncation=True).to("cuda")
            img_feat = F.normalize(_to_tensor(model.get_image_features(pixel_values=inputs["pixel_values"])), dim=-1)
            txt_feat = F.normalize(_to_tensor(model.get_text_features(
                input_ids=inputs["input_ids"], attention_mask=inputs["attention_mask"])), dim=-1)
            cos = (img_feat * txt_feat).sum(dim=-1).item()
            score = max(100.0 * cos, 0.0)  # CLIPScore convention (0-100 scale)
            scores.append(score)
            per_prompt.setdefault(g["prompt_id"], []).append(round(score, 4))
    overall = sum(scores) / len(scores)
    print(f"CLIP Score (n={len(gens)} images, {len(per_prompt)} prompts): {overall:.4f}")
    for pid in sorted(per_prompt):
        print(f"  {pid}: {sum(per_prompt[pid])/len(per_prompt[pid]):.4f}")

    out = {
        "log": log_path,
        "metric": f"CLIPScore({CLIP_MODEL}), 100*cos, clamped at 0",
        "num_images": len(gens),
        "clip_score_mean": round(overall, 4),
        "per_prompt": {pid: round(sum(v) / len(v), 4) for pid, v in sorted(per_prompt.items())},
    }
    out_path = Path(log_path).parent / "clip_score_result.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"saved -> {out_path}")


def run_fid(gen_dir: str, real_dir: str):
    fid = FrechetInceptionDistance(feature=2048, normalize=False).to("cuda")

    fid_transform = transforms.Compose([
        transforms.Resize((299, 299)),
        transforms.ToTensor(),       # [0,1]
        transforms.Lambda(lambda x: (x * 255).byte()),
    ])

    gen_files = [p for p in load_images_from_dir(Path(gen_dir)) if p.name != "generation_log.json"]
    real_files = load_images_from_dir(Path(real_dir))

    for p in real_files:
        img = Image.open(p).convert("RGB")
        fid.update(fid_transform(img).unsqueeze(0).to("cuda"), real=True)
    for p in gen_files:
        img = Image.open(p).convert("RGB")
        fid.update(fid_transform(img).unsqueeze(0).to("cuda"), real=False)

    score = fid.compute().item()
    print(f"FID (gen n={len(gen_files)}, real n={len(real_files)}): {score:.4f}")
    if len(real_files) < 100:
        print(f"WARNING: only {len(real_files)} real reference images — FID is unstable at this sample size.")

    out = {
        "generated_dir": gen_dir,
        "real_reference_dir": real_dir,
        "metric": "FID(InceptionV3-2048)",
        "num_generated": len(gen_files),
        "num_real": len(real_files),
        "fid": round(score, 4),
    }
    out_path = Path(gen_dir) / "fid_result.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"saved -> {out_path}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_clip = sub.add_parser("clip")
    p_clip.add_argument("--log", required=True)
    p_fid = sub.add_parser("fid")
    p_fid.add_argument("--gen", required=True)
    p_fid.add_argument("--real", required=True)
    args = ap.parse_args()

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA not available.")
    if args.cmd == "clip":
        run_clip(args.log)
    else:
        run_fid(args.gen, args.real)


if __name__ == "__main__":
    main()
