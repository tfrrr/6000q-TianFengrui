# MSBD6000Q — 5-Minute English PPT Material

**Topic:** Adapting SDXL to Campus Facility Concepts with LoRA  
**Suggested length:** 5 minutes, 6 slides  
**Style:** 16:9, dark navy background, cyan accent, minimal text

---

## Slide 1 — Goal & Research Question

**On-slide text**

**Adapting SDXL to Campus Facility Concepts with LoRA**

- Build a facility-specific image generator for campus renovation concepts
- Compare **base SDXL** vs. **SDXL + LoRA** under identical prompts and seeds
- Success means better realism without losing prompt alignment

**Visual**

`assets/pipeline_diagram.png`

**Speaker notes — about 40 seconds**

Our part of the project asks a focused question: can a small LoRA adapter make Stable Diffusion XL better at generating school facility concepts? We are not training a new diffusion model from scratch. Instead, we freeze the base SDXL model and train only a low-rank adapter on campus facility images. The key comparison is controlled: the Before and After runs use the same ten prompts, the same five seeds per prompt, the same resolution, and the same inference settings. We evaluate two dimensions: semantic alignment with CLIP Score, and realism or distribution match with FID against held-out real facility photos.

---

## Slide 2 — Data & Ground Truth

**On-slide text**

**Data preparation**

- 300 candidate training images received
- 5 exact overlaps with the reference set removed
- Resolution filtering leaves **108 usable training images**
- **50 held-out real photos**: 10 facility scenarios × 5 images
- All 108 captions manually written in English

**Visual**

`assets/ground_truth_grid.png`

**Speaker notes — about 55 seconds**

The dataset was cleaned before training. From the original 300 candidate images, five exact duplicates of the held-out reference set were isolated to avoid data leakage. We also filtered out low-resolution images, leaving 108 usable training images. The evaluation reference set is separate: 50 real photos covering ten facility scenarios, with five photos per scenario. Each training image was manually captioned in English. This matters because SDXL is much more reliable with English text conditioning than with mixed-language captions. The dataset is small, so this is intentionally a small-sample LoRA experiment rather than a large-scale fine-tuning claim.

---

## Slide 3 — Baseline SDXL Results

**On-slide text**

**Baseline generation protocol**

- 10 fixed facility prompts × 5 images = 50 outputs
- 1024×1024, 30 inference steps, guidance 7.5, deterministic seeds
- Mean CLIP Score: **29.23**
- FID vs. real references: **208.01**  
  *(small-sample estimate)*

**Visual**

Use `assets/before_samples_grid.png` as the main image.  
Use `assets/baseline_metrics.png` as a smaller inset or on the next half-slide.

**Speaker notes — about 55 seconds**

Before LoRA, the base model already produces plausible facility interiors, but the quality is uneven across categories. The mean CLIP Score is 29.23, which indicates moderate prompt alignment. The FID is 208.01 against the 50 real reference photos, so there is still a large realism gap. Category-level results also vary: the canteen prompt scores above 32, while the lecture hall prompt is only around 24.6. This gives us a concrete baseline: the LoRA should ideally reduce FID while keeping CLIP Score stable or improving it.

---

## Slide 4 — LoRA Training Setup

**On-slide text**

**Training configuration**

- Base model: `stabilityai/stable-diffusion-xl-base-1.0`
- UNet-only LoRA, rank 16
- 108 image-caption pairs, resolution 768
- Batch size 1, gradient accumulation 4
- bf16, gradient checkpointing, learning rate 1e-4
- 500 optimization steps; checkpoint every 50 steps

**Visual**

`assets/training_status_snapshot.png`

**Speaker notes — about 65 seconds**

Training ran locally on an RTX 4070 Laptop GPU with 8 GB of VRAM, so the setup was deliberately memory-safe. We used UNet-only LoRA with rank 16, batch size one, gradient accumulation four, bf16 precision, and gradient checkpointing. The training resolution was 768, a compromise between SDXL’s native high-resolution behavior and the available GPU memory. A five-step smoke test first confirmed the pipeline and memory settings, then the formal run completed all 500 optimization steps in about 3 hours 34 minutes, with recoverable checkpoints every 50 steps and a final logged loss of 0.0682. The final adapter is only about 47 MB, compared with the multi-gigabyte base model.

---

## Slide 5 — Final After Results

**On-slide text**

**Final results — base SDXL vs. SDXL + LoRA**

- Mean CLIP Score: **29.23 → 29.72** (**Δ +0.49**)
- FID vs. real references: **208.01 → 209.66** (Δ +1.65)
- **6 of 10** prompts improved in CLIP Score
- Largest gains: lecture hall **+2.52**, music room **+2.27**, computer lab **+1.51**

**Visual**

Use `assets/before_after_metrics.png` as the main chart.  
Use `assets/final_result_summary.png` as a smaller inset or on the next half-slide.

**Speaker notes — about 55 seconds**

After training, we regenerated all 50 images with the LoRA adapter loaded, using exactly the same prompts, seeds, resolution, inference steps, and guidance scale as the baseline. The mean CLIP Score improved slightly from 29.23 to 29.72, and six of the ten prompts improved, with the largest gains in the lecture hall, music room, and computer lab scenarios. However, FID did not improve — it moved from 208.01 to 209.66, essentially flat. With only 50 generated and 50 real images, this FID difference is unstable and should not be over-interpreted. So the honest conclusion is: the LoRA improved semantic alignment slightly, but it did not make the images measurably more realistic.

---

## Slide 6 — Before/After Examples & Takeaway

**On-slide text**

**Takeaway**

- A 47 MB LoRA on an 8 GB laptop GPU **improved prompt alignment modestly** (+0.49 CLIP)
- It **did not improve realism**: FID stayed flat (208.01 → 209.66, small-sample estimate)
- Successes: lecture hall, music room, computer lab; failures: hallway/elevator, classroom
- Bottleneck is the **data**: 108 heterogeneous images are not enough — better curation is the next step

**Visual**

Use `assets/before_after_comparison_1.png` and `assets/before_after_comparison_2.png` side by side.

**Speaker notes — about 30 seconds**

The Before/After examples match the metrics. The lecture hall changes from a generic empty hall into a tiered-seat auditorium, the music room gains a clear piano and guitars, and the computer lab gets denser dual-screen workstations. On the other hand, the hallway prompt still fails to show an accessible elevator, and the modern classroom becomes messier. So the overall takeaway is: a small facility LoRA is feasible even on an 8 GB laptop GPU and it improves prompt alignment modestly, but 108 heterogeneous images — mixing people, instruments, and activity shots — are not enough to improve realism. Better data curation and more balanced facility-only images are the clear next step.

---

## Asset List

| Asset | Path | Suggested use |
|---|---|---|
| Pipeline diagram | `presentation/assets/pipeline_diagram.png` | Slide 1 |
| Ground-truth grid | `presentation/assets/ground_truth_grid.png` | Slide 2 |
| Baseline sample grid | `presentation/assets/before_samples_grid.png` | Slide 3 |
| Baseline metric chart | `presentation/assets/baseline_metrics.png` | Slide 3 |
| Training status snapshot | `presentation/assets/training_status_snapshot.png` | Slide 4 (final: 500/500) |
| Before/After metric chart | `presentation/assets/before_after_metrics.png` | Slide 5 |
| Final result summary | `presentation/assets/final_result_summary.png` | Slide 5 |
| Before/After comparison 1 | `presentation/assets/before_after_comparison_1.png` | Slide 6 |
| Before/After comparison 2 | `presentation/assets/before_after_comparison_2.png` | Slide 6 |

## Timing Plan

| Section | Time |
|---|---:|
| Goal & research question | 0:00–0:40 |
| Data & ground truth | 0:40–1:35 |
| Baseline results | 1:35–2:30 |
| LoRA training setup | 2:30–3:35 |
| Final After results | 3:35–4:30 |
| Before/After examples & takeaway | 4:30–5:00 |

## Delivery Notes

- All assets are final; `training_status_snapshot.png` now shows the completed 500/500 run.
- Keep the FID caveat on the slide: 50 generated images vs. 50 real references is a small-sample estimate, so the +1.65 FID change is not meaningful.
- Do not upload identifiable student photos to a public repository.
