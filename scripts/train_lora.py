"""
train_lora.py — SDXL LoRA training wrapper, tuned for RTX 4070 Laptop (8 GB VRAM).

Wraps the official diffusers script (scripts/vendor/train_text_to_image_lora_sdxl.py,
vendored from diffusers v0.43.0) with project defaults from the handoff doc:
  batch size 1, gradient accumulation 4, gradient checkpointing on, bf16,
  resolution 768 (data reality: only ~108 of 295 train images have short side >=768).

Prerequisites (data arrived 2026-11-25; decontaminated vs FID ref):
  1. Training images in data/facility_images/ (295 after removing 5 overlaps with FID ref)
  2. python scripts/prepare_metadata.py --images data/facility_images --out data/facility_images/metadata.jsonl --min-side 768
  3. Review EVERY caption in metadata.jsonl by hand
  4. FID reference set lives in data/facility_images_fid_ref/ — never train on it

Usage:
  python scripts/train_lora.py                          # defaults, small first run (500 steps)
  python scripts/train_lora.py --steps 1500             # longer run after smoke test
  python scripts/train_lora.py --resolution 1024        # only if you filter to >=1024 images
  python scripts/train_lora.py --extra --snr_gamma 5.0  # pass-through to official script

Outputs (saved to checkpoints/<run_name>/):
  pytorch_lora_weights.safetensors   <- load with infer_sdxl.py --lora
  train_config.json                  <- full argument + environment snapshot
  checkpoint-*/                      <- resumable states (every --checkpointing-steps)
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VENDORED = PROJECT_ROOT / "scripts" / "vendor" / "train_text_to_image_lora_sdxl.py"

os.environ.setdefault("HF_HOME", r"D:\6000Q_projiect\.hf-cache")
os.environ.setdefault("TMP", r"D:\6000Q_projiect\.tmp")
os.environ.setdefault("TEMP", r"D:\6000Q_projiect\.tmp")


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data/facility_images",
                   help="Folder with training images + reviewed metadata.jsonl")
    p.add_argument("--model", default="stabilityai/stable-diffusion-xl-base-1.0")
    p.add_argument("--run-name", default=None, help="Default: lora_YYYYmmdd_HHMM")
    p.add_argument("--resolution", type=int, default=768,
                   help="768 = default (only ~113 train images have short side >=768, and 8GB VRAM headroom); 1024 possible but fewer usable images")
    p.add_argument("--batch-size", type=int, default=1)
    p.add_argument("--grad-accum", type=int, default=4)
    p.add_argument("--steps", type=int, default=500,
                   help="Small first run on purpose; scale up only after it works")
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--rank", type=int, default=16)
    p.add_argument("--mixed-precision", choices=["bf16", "fp16"], default="bf16")
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--checkpointing-steps", type=int, default=250)
    p.add_argument("--resume", default=None, help='e.g. "latest" or checkpoint path')
    p.add_argument("--extra", nargs=argparse.REMAINDER, default=[],
                   help="Extra args passed verbatim to the official script")
    return p.parse_args()


def main():
    args = parse_args()
    data_dir = (PROJECT_ROOT / args.data).resolve()
    metadata = data_dir / "metadata.jsonl"
    if not data_dir.is_dir() or not metadata.exists():
        raise SystemExit(
            f"Training data not ready: need {data_dir} with metadata.jsonl.\n"
            "Run prepare_metadata.py first and review every caption by hand."
        )
    n_lines = sum(1 for _ in metadata.open(encoding="utf-8"))
    if n_lines < 10:
        raise SystemExit(f"Only {n_lines} records in metadata.jsonl — expected ~50. Aborting.")
    print(f"[data] {n_lines} training records in {metadata}")

    run_name = args.run_name or "lora_" + datetime.now().strftime("%Y%m%d_%H%M")
    out_dir = PROJECT_ROOT / "checkpoints" / run_name
    out_dir.mkdir(parents=True, exist_ok=True)

    config = {
        "run_name": run_name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "script": str(VENDORED.name),
        "vars": vars(args),
        "note": "SDXL LoRA, UNet-only, 8GB-VRAM-safe defaults per handoff doc",
    }
    (out_dir / "train_config.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

    cmd = [
        sys.executable, str(VENDORED),
        "--pretrained_model_name_or_path", args.model,
        "--train_data_dir", str(data_dir),
        "--image_column", "image",
        "--caption_column", "text",
        "--output_dir", str(out_dir),
        "--resolution", str(args.resolution),
        "--train_batch_size", str(args.batch_size),
        "--gradient_accumulation_steps", str(args.grad_accum),
        "--gradient_checkpointing",
        "--mixed_precision", args.mixed_precision,
        "--max_train_steps", str(args.steps),
        "--learning_rate", str(args.lr),
        "--lr_scheduler", "constant",
        "--lr_warmup_steps", "0",
        "--rank", str(args.rank),
        "--seed", str(args.seed),
        "--max_grad_norm", "1.0",
        "--checkpointing_steps", str(args.checkpointing_steps),
        "--checkpoints_total_limit", "2",
        "--dataloader_num_workers", "0",
        "--report_to", "none",
        "--allow_tf32",
        "--variant", "fp16",
    ]
    if args.resume:
        cmd += ["--resume_from_checkpoint", args.resume]
    cmd += args.extra

    print("[run]", " ".join(cmd))
    print(f"[out] {out_dir}")
    log_file = PROJECT_ROOT / "logs" / f"{run_name}.log"
    log_file.parent.mkdir(exist_ok=True)
    with log_file.open("w", encoding="utf-8") as lf:
        proc = subprocess.run(cmd, cwd=PROJECT_ROOT, stdout=lf,
                              stderr=subprocess.STDOUT, text=True)
    print(f"[log] {log_file}")
    if proc.returncode != 0:
        tail = log_file.read_text(encoding="utf-8", errors="replace")[-2000:]
        print("[FAILED] last log lines:\n" + tail)
        raise SystemExit(proc.returncode)

    weights = out_dir / "pytorch_lora_weights.safetensors"
    print(f"[done] weights -> {weights}" if weights.exists()
          else f"[warn] training finished but {weights.name} not found — check log")
    print(f"Next: python scripts/infer_sdxl.py --outdir outputs/after --lora \"{weights}\"")


if __name__ == "__main__":
    main()
