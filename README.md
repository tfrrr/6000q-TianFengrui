# SDXL 校园设施图像生成实验（MSBD6000Q）

比较**原始 SDXL** 与 **SDXL + 校园设施 LoRA** 的图像生成效果。
Before / After 使用完全相同的提示词、尺寸、推理参数和随机种子。

## 硬件与环境（2026-11-24 实测）

| 项目 | 值 |
|---|---|
| GPU | NVIDIA GeForce RTX 4070 Laptop GPU，**8 GB** 显存 |
| NVIDIA 驱动 | 572.83（WMI 读取；`nvidia-smi` 在本机 NVML 初始化失败，见下方说明） |
| CPU 集成显卡 | Intel UHD Graphics |
| 系统 | Windows 11 家庭中文版（build 26200） |
| 内存 | 16 GB（约 15.7 GiB 可用） |
| 磁盘 | D: 480 GB 可用（C: 仅剩约 2 GB，所有缓存放 D:） |
| Python | 3.12.10（项目独立虚拟环境 `.venv`） |
| PyTorch | 2.14.1+cu126，`torch.cuda.is_available() = True` |
| diffusers | 0.43.0；transformers 5.24.0；peft 0.22.0 |

已知事项：
- `nvidia-smi` 报 `Failed to initialize NVML: Unknown Error`（独显休眠或会话隔离导致），不影响 PyTorch 使用 CUDA。如需记录驱动细节，请在本机普通终端手动运行一次 `nvidia-smi`。
- **C 盘空间紧张**：pip 缓存、Hugging Face 缓存、临时目录均已重定向到 D 盘：
  - `PIP_CACHE_DIR=D:\6000Q_projiect\.pip-cache`
  - `HF_HOME=D:\6000Q_projiect\.hf-cache`（脚本内已默认设置）
  - `TMP/TEMP=D:\6000Q_projiect\.tmp`
- 8 GB 显存：推理采用 FP16 + `enable_model_cpu_offload()`，1024×1024 / 30 步约 23–32 秒/张，无爆显存。LoRA 训练需开 gradient checkpointing、batch size 1、梯度累积；若持续爆显存，改用云端/学校 GPU。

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

## 当前进度

- [x] 硬件检查与环境配置
- [x] 固定测试提示词（10 个设施场景：实验室、图书馆、体育馆、教室、礼堂、餐厅、无障碍电梯、音乐教室、艺术教室、教学楼广场；4 条中文提示词已全部改为英文）
- [x] 原始 SDXL 基线生成：`outputs/before/` 50 张（10 提示词 × 5，1024×1024，30 步，guidance 7.5，base seed 2026）
- [x] 基线评估：CLIP Score **29.2310**，FID **208.0059**（50 生成图 vs 50 真实参考图）
- [x] 数据到位（2026-11-25）：训练集 300 张 + FID 参考集 50 张，已完成质量检查与去污染
- [x] 108 条英文描述逐张人工撰写完成，已合并进 `data/facility_images/metadata.jsonl`
- [x] LoRA 微调完成：`lora_main` 500/500 步，用时 3:34:13，最终 loss 0.0682，权重 `checkpoints/lora_main/pytorch_lora_weights.safetensors`（约 47 MB）
- [x] After 生成完成：`outputs/after/` 50 张（与 Before 参数完全一致，仅加载 LoRA）
- [x] After 评估：CLIP Score **29.7216**，FID **209.6594**（详见下方"最终结果"）
- [x] 英文 5 分钟 PPT 素材：`presentation/msbd6000q_sdxl_lora_5min_material.md` + `presentation/assets/`

## 数据检查结果（2026-11-25）

**训练集 `data/facility_images/`**（原始 300 张 → 可用 **108 张**）：

| 问题 | 数量 | 处理 |
|---|---:|---|
| 与 FID 参考集完全重复 | 5（image-262/263/271/281/291，均为音乐教室和图书馆） | 已移入 `data/_excluded_overlap/` 隔离，**不得用于训练** |
| 短边 < 512（含 37 张 40–80px 缩略图） | 161 | 从训练剔除（`--min-side 768` 过滤） |
| 短边 512–767 | 26 | 同上剔除（训练分辨率 768） |
| 长边 > 4096 超大图 | 51 | 保留，训练脚本会缩放；加载略慢 |
| 训练/测试近似重复（感知哈希） | 0（除上述 5 张完全相同外无近似重复） | — |

**FID 参考集 `data/facility_images_fid_ref/`**：50 张高分辨率真实照片，10 个场景 × 5 张（科学实验室、音乐教室、走廊、室内体育馆、餐厅、艺术教室、图书馆、现代教室、阶梯教室、计算机房）。与 10 条测试提示词高度对应（仅"无障碍电梯""入口广场"无参考图，参考集多出"走廊""计算机房"）。n=50 的 FID 仍需在报告中注明样本量限制。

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
