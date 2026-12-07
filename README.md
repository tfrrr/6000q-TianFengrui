# SDXL 校园设施图像生成实验（MSBD6000Q）

比较**原始 SDXL** 与 **SDXL + 校园设施 LoRA** 的图像生成效果。
Before / After 使用完全相同的提示词、尺寸、推理参数和随机种子。

## 目录结构

```text
sdxl-school-project/
├── data/
│   ├── facility_images/          # 训练集（300 张原始 → 108 张可用，含 metadata.jsonl）
│   ├── facility_images_fid_ref/  # FID 真实参考集（50 张，10 场景 × 5）
│   └── _excluded_overlap/        # 与参考集重复的 5 张（隔离，不得用于训练）
├── prompts/
│   └── generation_prompts.json   # 固定测试提示词（10 条英文，已定稿勿改）
├── scripts/
│   ├── infer_sdxl.py             # 固定条件推理（Before/After 通用）
│   ├── train_lora.py             # LoRA 训练封装（8 GB 显存默认配置）
│   ├── vendor/train_text_to_image_lora_sdxl.py  # diffusers v0.43.0 官方训练脚本
│   ├── prepare_metadata.py       # 生成图文对（描述已人工填写完成）
│   ├── evaluate.py               # CLIP Score / FID
│   └── make_presentation_assets.py  # PPT 图表素材生成
├── outputs/
│   ├── before/                   # 原始 SDXL 基线（50 张 + CLIP/FID 结果）
│   └── after/                    # LoRA 微调后生成（50 张 + CLIP/FID 结果）
├── checkpoints/lora_main/        # 最终 LoRA 权重与训练快照
├── presentation/                 # 英文 5 分钟 PPT 素材与图表
├── logs/
└── README.md
```

## LoRA 训练（数据到位后）

1. ~~设施图片放入 `data/facility_images/`~~（已完成；FID 参考图在 `data/facility_images_fid_ref/`，已去污染）
2. 生成图文对（已按 ≥768 短边过滤为 108 张）并逐条人工核对描述：

```powershell
python scripts/prepare_metadata.py --images data/facility_images --out data/facility_images/metadata.jsonl --min-side 768
```

3. 训练（已完成）：先跑 5 步冒烟测试确认显存与保存流程，再正式跑 500 步（≈ 19 个 epoch：108 张 / (batch 1 × 累积 4) ≈ 27 步每 epoch）。实测 500 步总用时 **3:34:13**（约 25.7 秒/步），最终 loss 0.0682：

```powershell
python scripts/train_lora.py                 # 768 分辨率（默认，配合 108 张可用图与 8GB 显存）
python scripts/train_lora.py --steps 1500      # 如需更长的正式训练
python scripts/train_lora.py --resolution 1024 # 仅当改用 >=1024 过滤时
```

实际配置：batch 1、梯度累积 4、gradient checkpointing、BF16、rank 16、lr 1e-4、UNet-only、每 50 步存一次可恢复 checkpoint。最终权重 `checkpoints/lora_main/pytorch_lora_weights.safetensors`（46,617,512 字节，约 47 MB），训练日志在 `logs/lora_main.log`，完整参数快照在 `checkpoints/lora_main/train_config.json`。

## 复现步骤

激活环境（PowerShell）：

```powershell
cd D:\6000Q_projiect\sdxl-school-project
.\.venv\Scripts\Activate.ps1
$env:TMP = "D:\6000Q_projiect\.tmp"; $env:TEMP = $env:TMP
```

Before 基线（已完成）：

```powershell
python scripts/infer_sdxl.py --outdir outputs/before
```

After（LoRA 训练完成后，参数必须与 Before 完全一致）：

```powershell
python scripts/infer_sdxl.py --outdir outputs/after --lora checkpoints/<run>/pytorch_lora_weights.safetensors
```

评估：

```powershell
python scripts/evaluate.py clip --log outputs/before/generation_log.json
python scripts/evaluate.py clip --log outputs/after/generation_log.json
python scripts/evaluate.py fid --gen outputs/before --real data/facility_images_fid_ref
python scripts/evaluate.py fid --gen outputs/after  --real data/facility_images_fid_ref
```

## 最终结果（2026-11-25）

| 指标 | Before（原始 SDXL） | After（+ LoRA） | 变化 |
|---|---:|---:|---:|
| CLIP Score ↑ | 29.2310 | 29.7216 | **+0.4906** |
| FID ↓ | 208.0059 | 209.6594 | **+1.6535** |

逐项 CLIP 明细见 `outputs/before/clip_score_result.json` 与 `outputs/after/clip_score_result.json`。

结论：LoRA 让提示词对齐略有提升（10 个场景中 6 个 CLIP 提升，提升最大的是阶梯演讲厅 +2.52、音乐教室 +2.27、计算机房 +1.51），但没有改善 FID；考虑到生成图和真实参考图都只有 50 张，FID 的小幅变化不稳定，不能据此下结论。定性对比中，成功类别包括 lecture hall、music room、computer lab；较弱类别包括 hallway/elevator、modern classroom 和 canteen。主要限制：训练图仅 108 张、内容混入人物/乐器/活动场景、存在近重复组、FID 小样本。下一步应做更好的数据筛选与更均衡的纯设施图片。

## 原则（来自交接文档）

- 不使用 1,330 张校园活动照片做设施训练；
- FID 真实参考图不得与训练图片混用；
- 约 50 张参考图时 FID 不稳定，报告中注明样本量限制；
- 结论定位为"小样本 LoRA 实验"。

数据隐私：图片可能含未成年学生，勿将学生照片或数据集上传到公开仓库。
