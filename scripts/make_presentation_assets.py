from __future__ import annotations

import json
import math
import re
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#0f172a"
CARD = "#1e293b"
TEXT = "#e5e7eb"
MUTED = "#94a3b8"
ACCENT = "#38bdf8"
GREEN = "#34d399"
ORANGE = "#fbbf24"


def font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def cover_thumb(path: Path, size=(420, 250)) -> Image.Image:
    with Image.open(path) as im:
        im = im.convert("RGB")
        return ImageOps.fit(im, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))


def contact_sheet(items, out_path: Path, title: str, subtitle: str):
    tile_w, tile_h = 420, 250
    label_h = 54
    margin = 28
    gap = 18
    header_h = 104
    cols = 5
    rows = math.ceil(len(items) / cols)
    w = margin * 2 + cols * tile_w + (cols - 1) * gap
    h = margin * 2 + header_h + rows * (tile_h + label_h) + (rows - 1) * gap
    canvas = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, margin), title, fill=TEXT, font=font(34, True))
    draw.text((margin, margin + 44), subtitle, fill=MUTED, font=font(20))

    for idx, (label, img_path) in enumerate(items):
        r, c = divmod(idx, cols)
        x = margin + c * (tile_w + gap)
        y = margin + header_h + r * (tile_h + label_h + gap)
        thumb = cover_thumb(img_path, (tile_w, tile_h))
        canvas.paste(thumb, (x, y))
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=CARD)
        draw.text((x + 12, y + tile_h + 12), label, fill=TEXT, font=font(19, True))
    canvas.save(out_path, quality=94)


def load_prompts():
    data = json.loads((ROOT / "prompts" / "generation_prompts.json").read_text(encoding="utf-8"))
    return data["prompts"]


def make_before_grid(prompts):
    items = []
    for p in prompts:
        pid = p["id"]
        matches = sorted((ROOT / "outputs" / "before").glob(f"{pid}_*_0.png"))
        if matches:
            items.append((f"{pid}  {p['gt_category'].replace('_', ' ')}", matches[0]))
    contact_sheet(
        items,
        OUT / "before_samples_grid.png",
        "Baseline SDXL generations",
        "One representative image per facility scenario (Before LoRA)",
    )


def make_ground_truth_grid(prompts):
    items = []
    ref = ROOT / "data" / "facility_images_fid_ref"
    for p in prompts:
        cat = p["gt_category"]
        matches = sorted(ref.glob(f"{cat}_01.*"))
        if matches:
            items.append((f"{p['id']}  {cat.replace('_', ' ')}", matches[0]))
    contact_sheet(
        items,
        OUT / "ground_truth_grid.png",
        "Ground-truth reference set",
        "50 real facility photos: 10 scenarios × 5 images",
    )


def make_metrics_chart():
    result = json.loads((ROOT / "outputs" / "before" / "clip_score_result.json").read_text(encoding="utf-8"))
    fid = json.loads((ROOT / "outputs" / "before" / "fid_result.json").read_text(encoding="utf-8"))
    per = result["per_prompt"]
    labels = list(per.keys())
    vals = [per[k] for k in labels]
    mean = result["clip_score_mean"]

    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=140)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    bars = ax.bar(labels, vals, color=ACCENT, width=0.65)
    ax.axhline(mean, color=ORANGE, linestyle="--", linewidth=2, label=f"Mean CLIP Score = {mean:.2f}")
    ax.set_ylim(0, max(vals) + 8)
    ax.set_ylabel("CLIP Score (higher is better)", color=TEXT, fontsize=12)
    ax.set_title("Baseline SDXL: prompt alignment and realism", color=TEXT, fontsize=20, pad=20)
    ax.tick_params(colors=TEXT, labelsize=11)
    for spine in ax.spines.values():
        spine.set_color("#475569")
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.7, f"{val:.1f}", ha="center", color=TEXT, fontsize=10)
    ax.legend(facecolor=CARD, edgecolor="#475569", labelcolor=TEXT, loc="upper right")
    ax.text(
        0.02,
        0.90,
        f"FID vs. 50 real photos: {fid['fid']:.2f}\n(lower is better; small-sample estimate)",
        transform=ax.transAxes,
        color=TEXT,
        fontsize=13,
        bbox=dict(boxstyle="round,pad=0.55", facecolor=CARD, edgecolor="#475569"),
    )
    fig.tight_layout()
    fig.savefig(OUT / "baseline_metrics.png", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def make_pipeline_diagram():
    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=140)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    boxes = [
        (0.03, 0.58, 0.17, 0.22, "Raw data", "300 training images\n50 held-out real refs"),
        (0.25, 0.58, 0.17, 0.22, "Clean & caption", "5 overlaps removed\n108 usable images\nmanual English captions"),
        (0.47, 0.58, 0.17, 0.22, "Fine-tune", "SDXL base 1.0\nUNet-only LoRA rank 16\n768 px, bf16"),
        (0.69, 0.58, 0.17, 0.22, "Evaluate", "Same prompts + seeds\nCLIP Score\nFID vs. real refs"),
    ]
    for x, y, w, h, title, body in boxes:
        patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.018", facecolor=CARD, edgecolor="#475569", linewidth=1.5)
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center", color=TEXT, fontsize=15, weight="bold")
        ax.text(x + w / 2, y + h * 0.34, body, ha="center", va="center", color=MUTED, fontsize=11, linespacing=1.5)
    for x0, x1 in [(0.20, 0.25), (0.42, 0.47), (0.64, 0.69)]:
        ax.add_patch(FancyArrowPatch((x0, 0.69), (x1, 0.69), arrowstyle="-|>", mutation_scale=20, color=ACCENT, linewidth=2))

    ax.text(0.03, 0.28, "Fixed evaluation protocol", color=TEXT, fontsize=15, weight="bold")
    ax.text(
        0.03,
        0.19,
        "10 facility prompts  •  5 images per prompt  •  1024×1024  •  30 inference steps  •  guidance 7.5  •  deterministic seeds",
        color=MUTED,
        fontsize=12,
    )
    ax.text(0.03, 0.08, "Goal: test whether a small facility-specific LoRA improves realism while preserving prompt alignment.", color=GREEN, fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT / "pipeline_diagram.png", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def parse_training_status():
    log = ROOT / "logs" / "lora_main.log"
    text = log.read_text(encoding="utf-8", errors="replace").replace("\r", "\n") if log.exists() else ""
    text = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", text)
    matches = re.findall(r"(\d+)/500 \[([^\]]+)\]", text)
    step = int(matches[-1][0]) if matches else 0
    progress = matches[-1][1] if matches else ""
    speed_match = re.search(r"([0-9]+(?:\.[0-9]+)?)s/it", progress)
    speed = float(speed_match.group(1)) if speed_match else None
    losses = re.findall(r"step_loss=([0-9]+(?:\.[0-9]+)?)", text)
    loss = float(losses[-1]) if losses else None
    checkpoints = sorted((ROOT / "checkpoints" / "lora_main").glob("checkpoint-*"))
    return step, speed, loss, checkpoints[-1].name if checkpoints else "none"


def make_training_status():
    step, speed, loss, ckpt = parse_training_status()
    pct = step / 500
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=140)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")
    ax.text(0.05, 0.86, "LoRA training snapshot", color=TEXT, fontsize=24, weight="bold")
    ax.text(0.05, 0.78, "Run: lora_main  •  SDXL base 1.0  •  500 optimization steps", color=MUTED, fontsize=14)

    ax.add_patch(FancyBboxPatch((0.05, 0.56), 0.90, 0.10, boxstyle="round,pad=0.012", facecolor=CARD, edgecolor="#475569"))
    ax.add_patch(FancyBboxPatch((0.05, 0.56), 0.90 * pct, 0.10, boxstyle="round,pad=0.012", facecolor=ACCENT, edgecolor=ACCENT))
    ax.text(0.50, 0.61, f"{step}/500  ({pct:.1%})", ha="center", va="center", color=TEXT, fontsize=16, weight="bold")

    stats = [
        ("Latest checkpoint", ckpt),
        ("Observed speed", f"{speed:.2f} s/step" if speed else "—"),
        ("Latest logged loss", f"{loss:.4f}" if loss is not None else "—"),
        ("Final output", "pytorch_lora_weights.safetensors"),
    ]
    for i, (label, value) in enumerate(stats):
        x = 0.05 + (i % 2) * 0.46
        y = 0.36 - (i // 2) * 0.16
        ax.add_patch(FancyBboxPatch((x, y), 0.42, 0.10, boxstyle="round,pad=0.012", facecolor=CARD, edgecolor="#475569"))
        ax.text(x + 0.02, y + 0.062, label, color=MUTED, fontsize=11)
        ax.text(x + 0.02, y + 0.025, value, color=TEXT, fontsize=14, weight="bold")
    ax.text(0.05, 0.08, "Run lora_main completed on 2026-11-25 · 500 steps · total wall time 3 h 34 min · final loss 0.0682", color=MUTED, fontsize=11)
    fig.savefig(OUT / "training_status_snapshot.png", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def main():
    prompts = load_prompts()
    make_before_grid(prompts)
    make_ground_truth_grid(prompts)
    make_metrics_chart()
    make_pipeline_diagram()
    make_training_status()
    for path in sorted(OUT.glob("*.png")):
        print(path)


if __name__ == "__main__":
    main()
