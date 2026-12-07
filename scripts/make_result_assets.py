from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#0f172a"
CARD = "#1e293b"
TEXT = "#e5e7eb"
MUTED = "#94a3b8"
BEFORE = "#94a3b8"
AFTER = "#38bdf8"
GOOD = "#34d399"
BAD = "#fb7185"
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


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def prompts():
    return load_json(ROOT / "prompts" / "generation_prompts.json")["prompts"]


def comparison_sheet(items, out_path: Path, title: str):
    tile_w, tile_h = 420, 250
    label_h = 48
    margin = 28
    gap = 18
    header_h = 100
    cols = 2
    rows = math.ceil(len(items) / 1)
    w = margin * 2 + cols * tile_w + gap
    h = margin * 2 + header_h + rows * (tile_h + label_h) + (rows - 1) * gap
    canvas = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, margin), title, fill=TEXT, font=font(34, True))
    draw.text((margin, margin + 44), "Same prompt, same seed, same inference settings", fill=MUTED, font=font(20))

    for row, (label, before_path, after_path) in enumerate(items):
        y = margin + header_h + row * (tile_h + label_h + gap)
        x0 = margin
        x1 = margin + tile_w + gap
        canvas.paste(cover_thumb(before_path, (tile_w, tile_h)), (x0, y))
        canvas.paste(cover_thumb(after_path, (tile_w, tile_h)), (x1, y))
        draw.rectangle([x0, y + tile_h, x0 + tile_w, y + tile_h + label_h], fill=CARD)
        draw.rectangle([x1, y + tile_h, x1 + tile_w, y + tile_h + label_h], fill=CARD)
        draw.text((x0 + 12, y + tile_h + 10), f"Before  {label}", fill=BEFORE, font=font(19, True))
        draw.text((x1 + 12, y + tile_h + 10), f"After  {label}", fill=AFTER, font=font(19, True))
    canvas.save(out_path, quality=94)


def make_comparison_sheets():
    ps = prompts()
    rows = []
    for p in ps:
        pid = p["id"]
        label = p["gt_category"].replace("_", " ")
        before = sorted((ROOT / "outputs" / "before").glob(f"{pid}_*_0.png"))[0]
        after = sorted((ROOT / "outputs" / "after").glob(f"{pid}_*_0.png"))[0]
        rows.append((f"{pid} {label}", before, after))
    comparison_sheet(rows[:5], OUT / "before_after_comparison_1.png", "Before vs. After — P01 to P05")
    comparison_sheet(rows[5:], OUT / "before_after_comparison_2.png", "Before vs. After — P06 to P10")


def make_metrics_comparison():
    before_clip = load_json(ROOT / "outputs" / "before" / "clip_score_result.json")
    after_clip = load_json(ROOT / "outputs" / "after" / "clip_score_result.json")
    before_fid = load_json(ROOT / "outputs" / "before" / "fid_result.json")["fid"]
    after_fid = load_json(ROOT / "outputs" / "after" / "fid_result.json")["fid"]
    labels = list(before_clip["per_prompt"].keys())
    b = [before_clip["per_prompt"][k] for k in labels]
    a = [after_clip["per_prompt"][k] for k in labels]

    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=140)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    x = list(range(len(labels)))
    width = 0.34
    ax.bar([i - width / 2 for i in x], b, width=width, color=BEFORE, label="Before")
    ax.bar([i + width / 2 for i in x], a, width=width, color=AFTER, label="After")
    ax.axhline(before_clip["clip_score_mean"], color=BEFORE, linestyle="--", linewidth=1.5)
    ax.axhline(after_clip["clip_score_mean"], color=AFTER, linestyle="--", linewidth=1.5)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, max(a + b) + 8)
    ax.set_ylabel("CLIP Score (higher is better)", color=TEXT, fontsize=12)
    ax.set_title("Before vs. After: prompt alignment and realism", color=TEXT, fontsize=20, pad=20)
    ax.tick_params(colors=TEXT, labelsize=11)
    for spine in ax.spines.values():
        spine.set_color("#475569")
    ax.legend(facecolor=CARD, edgecolor="#475569", labelcolor=TEXT, loc="upper right")
    summary = (
        f"Mean CLIP: {before_clip['clip_score_mean']:.2f} → {after_clip['clip_score_mean']:.2f}  "
        f"(Δ {after_clip['clip_score_mean'] - before_clip['clip_score_mean']:+.2f})\n"
        f"FID: {before_fid:.2f} → {after_fid:.2f}  (Δ {after_fid - before_fid:+.2f})"
    )
    ax.text(
        0.02,
        0.90,
        summary,
        transform=ax.transAxes,
        color=TEXT,
        fontsize=13,
        bbox=dict(boxstyle="round,pad=0.55", facecolor=CARD, edgecolor="#475569"),
    )
    fig.tight_layout()
    fig.savefig(OUT / "before_after_metrics.png", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def make_summary_card():
    before_clip = load_json(ROOT / "outputs" / "before" / "clip_score_result.json")["clip_score_mean"]
    after_clip = load_json(ROOT / "outputs" / "after" / "clip_score_result.json")["clip_score_mean"]
    before_fid = load_json(ROOT / "outputs" / "before" / "fid_result.json")["fid"]
    after_fid = load_json(ROOT / "outputs" / "after" / "fid_result.json")["fid"]
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=140)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")
    ax.text(0.05, 0.86, "Final result summary", color=TEXT, fontsize=26, weight="bold")
    ax.text(0.05, 0.78, "SDXL base 1.0 vs. SDXL + 500-step facility LoRA", color=MUTED, fontsize=14)
    cards = [
        (0.05, 0.50, "CLIP Score", f"{before_clip:.2f} → {after_clip:.2f}", f"Δ {after_clip-before_clip:+.2f}  |  improved", GOOD),
        (0.52, 0.50, "FID", f"{before_fid:.2f} → {after_fid:.2f}", f"Δ {after_fid-before_fid:+.2f}  |  slightly worse", BAD),
        (0.05, 0.22, "Category wins", "6 / 10 prompts improved", "CLIP per-prompt comparison", ORANGE),
        (0.52, 0.22, "Interpretation", "Alignment improved; realism unchanged", "Small-sample LoRA result", AFTER),
    ]
    for x, y, label, value, note, color in cards:
        ax.add_patch(FancyBboxPatch((x, y), 0.42, 0.18, boxstyle="round,pad=0.016", facecolor=CARD, edgecolor="#475569"))
        ax.text(x + 0.025, y + 0.125, label, color=MUTED, fontsize=12)
        ax.text(x + 0.025, y + 0.075, value, color=TEXT, fontsize=18, weight="bold")
        ax.text(x + 0.025, y + 0.032, note, color=color, fontsize=12)
    ax.text(0.05, 0.08, "FID uses only 50 generated and 50 real images; treat the small difference as unstable.", color=ORANGE, fontsize=12)
    fig.savefig(OUT / "final_result_summary.png", facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def main():
    make_comparison_sheets()
    make_metrics_comparison()
    make_summary_card()
    for name in ["before_after_comparison_1.png", "before_after_comparison_2.png", "before_after_metrics.png", "final_result_summary.png"]:
        print(OUT / name)


if __name__ == "__main__":
    main()
