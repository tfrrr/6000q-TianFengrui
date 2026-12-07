"""
infer_sdxl.py — Fixed-condition SDXL inference for Before/After comparison.

Usage (Before, base model only):
    python scripts/infer_sdxl.py --outdir outputs/before

Usage (After, base + LoRA):
    python scripts/infer_sdxl.py --outdir outputs/after --lora checkpoints/lora/xxx.safetensors

Both runs MUST use identical: prompts file, seed, size, steps, guidance, num-images.
Outputs:
    <outdir>/<prompt_id>_seed<seed>_<idx>.png
    <outdir>/generation_log.json   (explicit image<->prompt mapping + all params)
"""

import argparse
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

# C: drive is nearly full on this machine; keep HF cache on D:.
DEFAULT_HF_HOME = r"D:\6000Q_projiect\.hf-cache"
os.environ.setdefault("HF_HOME", DEFAULT_HF_HOME)

import torch  # noqa: E402
from diffusers import StableDiffusionXLPipeline  # noqa: E402

BASE_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--prompts", default="prompts/generation_prompts.json")
    p.add_argument("--outdir", required=True, help="e.g. outputs/before or outputs/after")
    p.add_argument("--model", default=BASE_MODEL)
    p.add_argument("--lora", default=None, help="Path to LoRA .safetensors (After runs only)")
    p.add_argument("--lora-scale", type=float, default=1.0)
    p.add_argument("--width", type=int, default=1024)
    p.add_argument("--height", type=int, default=1024)
    p.add_argument("--steps", type=int, default=30)
    p.add_argument("--guidance", type=float, default=7.5)
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--num-images", type=int, default=1, help="Images per prompt")
    p.add_argument("--only", default=None, help="Comma-separated prompt IDs to run, e.g. P01,P02")
    p.add_argument("--negative-prompt", default="blurry, low quality, distorted, watermark, text")
    return p.parse_args()


def main():
    args = parse_args()
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA not available. Do not run on CPU for this project.")

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    with open(args.prompts, "r", encoding="utf-8") as f:
        prompt_data = json.load(f)
    prompts = prompt_data["prompts"]
    if args.only:
        keep = set(args.only.split(","))
        prompts = [p for p in prompts if p["id"] in keep]
        if not prompts:
            raise ValueError(f"No prompts matched --only {args.only}")

    print(f"[load] {args.model}" + (f" + LoRA {args.lora}" if args.lora else ""))
    pipe = StableDiffusionXLPipeline.from_pretrained(
        args.model,
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True,
    )
    if args.lora:
        pipe.load_lora_weights(args.lora)
        pipe.fuse_lora(lora_scale=args.lora_scale)

    # 8 GB VRAM (RTX 4070 Laptop): offload unused modules to CPU between stages.
    pipe.enable_model_cpu_offload()
    if hasattr(pipe, "enable_vae_slicing"):
        pipe.enable_vae_slicing()
    elif hasattr(pipe.vae, "enable_slicing"):
        pipe.vae.enable_slicing()

    run_meta = {
        "model": args.model,
        "lora": args.lora,
        "lora_scale": args.lora_scale if args.lora else None,
        "width": args.width,
        "height": args.height,
        "steps": args.steps,
        "guidance_scale": args.guidance,
        "base_seed": args.seed,
        "negative_prompt": args.negative_prompt,
        "num_images_per_prompt": args.num_images,
        "torch": torch.__version__,
        "gpu": torch.cuda.get_device_name(0),
        "started_at": datetime.now(timezone.utc).isoformat(),
    }
    print("[params]", json.dumps({k: v for k, v in run_meta.items() if k != "started_at"}))

    # Deterministic per-(prompt, image) seeds derived from the base seed so that
    # Before and After use exactly the same latents.
    def seed_for(prompt_id, idx):
        return args.seed + int(prompt_id[1:]) * 100 + idx

    log_path = outdir / "generation_log.json"
    if log_path.exists():
        log = json.loads(log_path.read_text(encoding="utf-8"))
    else:
        log = {"run": run_meta, "generations": []}

    for item in prompts:
        pid, text = item["id"], item["prompt"]
        for idx in range(args.num_images):
            seed = seed_for(pid, idx)
            fname = f"{pid}_seed{seed}_{idx}.png"
            fpath = outdir / fname
            if fpath.exists():
                print(f"[skip] {fname} already exists")
                continue
            gen = torch.Generator(device="cuda").manual_seed(seed)
            t0 = time.time()
            image = pipe(
                prompt=text,
                negative_prompt=args.negative_prompt,
                width=args.width,
                height=args.height,
                num_inference_steps=args.steps,
                guidance_scale=args.guidance,
                generator=gen,
            ).images[0]
            elapsed = round(time.time() - t0, 2)
            image.save(fpath)
            log["generations"].append({
                "file": fname,
                "prompt_id": pid,
                "scenario_zh": item.get("scenario_zh"),
                "prompt": text,
                "negative_prompt": args.negative_prompt,
                "seed": seed,
                "width": args.width,
                "height": args.height,
                "steps": args.steps,
                "guidance_scale": args.guidance,
                "seconds": elapsed,
            })
            log_path.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"[done] {fname} ({elapsed}s)")

    print(f"[finished] log -> {log_path}")


if __name__ == "__main__":
    main()
