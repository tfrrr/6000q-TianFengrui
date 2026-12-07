# -*- coding: utf-8 -*-
"""Generate the bilingual (EN/CN) 5-minute presentation script PDF."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
    KeepTogether,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ---------- fonts ----------
regular_font = os.environ.get('DAIMON_CJK_FONT_REGULAR')
bold_font = os.environ.get('DAIMON_CJK_FONT_BOLD')
if not regular_font or not bold_font:
    raise RuntimeError('Daimon managed CJK fonts unavailable')
pdfmetrics.registerFont(TTFont('DaimonCJK', regular_font))
pdfmetrics.registerFont(TTFont('DaimonCJK-Bold', bold_font))
pdfmetrics.registerFontFamily(
    'DaimonCJK', normal='DaimonCJK', bold='DaimonCJK-Bold',
    italic='DaimonCJK', boldItalic='DaimonCJK-Bold',
)

NAVY = HexColor('#0F172A')
CYAN = HexColor('#0E7490')
BODY = HexColor('#333333')
GRAY = HexColor('#666666')
LIGHT = HexColor('#999999')

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   'presentation', 'speech_script_bilingual.pdf')

# ---------- styles ----------
title_st = ParagraphStyle('TitleCN', fontName='DaimonCJK-Bold', fontSize=20,
                          leading=26, textColor=NAVY, spaceAfter=4)
sub_st = ParagraphStyle('Sub', fontName='DaimonCJK', fontSize=11.5,
                        leading=16, textColor=GRAY, spaceAfter=2)
sec_st = ParagraphStyle('Section', fontName='DaimonCJK-Bold', fontSize=13.5,
                        leading=18, textColor=NAVY, spaceBefore=10, spaceAfter=2)
tag_en = ParagraphStyle('TagEN', fontName='Helvetica-Bold', fontSize=9,
                        leading=12, textColor=CYAN, spaceBefore=6, spaceAfter=2)
tag_cn = ParagraphStyle('TagCN', fontName='DaimonCJK-Bold', fontSize=9,
                        leading=12, textColor=CYAN, spaceBefore=8, spaceAfter=2)
en_st = ParagraphStyle('EN', fontName='Times-Roman', fontSize=11.5,
                       leading=16.5, textColor=BODY)
cn_st = ParagraphStyle('CN', fontName='DaimonCJK', fontSize=11,
                       leading=17, textColor=HexColor('#444444'))
note_st = ParagraphStyle('Note', fontName='DaimonCJK', fontSize=9,
                         leading=13, textColor=LIGHT)

SLIDES = [
    {
        'no': 1, 'en_title': 'Goal & Research Question', 'cn_title': '目标与研究问题',
        'time': '0:00–0:40', 'dur': '约 40 秒',
        'en': "Our part of the project asks a focused question: can a small LoRA adapter make Stable Diffusion XL better at generating school facility concepts? We are not training a new diffusion model from scratch. Instead, we freeze the base SDXL model and train only a low-rank adapter on campus facility images. The key comparison is controlled: the Before and After runs use the same ten prompts, the same five seeds per prompt, the same resolution, and the same inference settings. We evaluate two dimensions: semantic alignment with CLIP Score, and realism or distribution match with FID against held-out real facility photos.",
        'cn': "我们这部分工作聚焦一个问题：一个小型 LoRA 适配器能否让 Stable Diffusion XL 更好地生成学校设施概念图？我们并不是从零训练一个新的扩散模型，而是冻结 SDXL 基座模型，只在校园设施图片上训练一个低秩适配器。核心对比是严格受控的：Before 和 After 两次生成使用完全相同的十条提示词、每条五个随机种子、相同分辨率和相同推理参数。评估分两个维度：用 CLIP Score 衡量语义对齐，用 FID 对比留出真实设施照片来衡量真实感（分布匹配）。",
    },
    {
        'no': 2, 'en_title': 'Data & Ground Truth', 'cn_title': '数据与基准真值',
        'time': '0:40–1:35', 'dur': '约 55 秒',
        'en': "The dataset was cleaned before training. From the original 300 candidate images, five exact duplicates of the held-out reference set were isolated to avoid data leakage. We also filtered out low-resolution images, leaving 108 usable training images. The evaluation reference set is separate: 50 real photos covering ten facility scenarios, with five photos per scenario. Each training image was manually captioned in English. This matters because SDXL is much more reliable with English text conditioning than with mixed-language captions. The dataset is small, so this is intentionally a small-sample LoRA experiment rather than a large-scale fine-tuning claim.",
        'cn': "训练前先做了数据清洗。原始 300 张候选图中，有 5 张与留出参考集完全重复，已单独隔离以避免数据泄漏。我们还过滤掉了低分辨率图片，最终得到 108 张可用训练图。评估用的参考集是独立的：50 张真实照片，覆盖 10 个设施场景，每个场景 5 张。每张训练图都人工撰写了英文描述——这一点很重要，因为 SDXL 在英文文本条件下的表现远比混合语言描述稳定。数据集很小，所以我们刻意把定位放在“小样本 LoRA 实验”，而不是大规模微调。",
    },
    {
        'no': 3, 'en_title': 'Baseline SDXL Results', 'cn_title': '基线 SDXL 结果',
        'time': '1:35–2:30', 'dur': '约 55 秒',
        'en': "Before LoRA, the base model already produces plausible facility interiors, but the quality is uneven across categories. The mean CLIP Score is 29.23, which indicates moderate prompt alignment. The FID is 208.01 against the 50 real reference photos, so there is still a large realism gap. Category-level results also vary: the canteen prompt scores above 32, while the lecture hall prompt is only around 24.6. This gives us a concrete baseline: the LoRA should ideally reduce FID while keeping CLIP Score stable or improving it.",
        'cn': "在加载 LoRA 之前，基座模型已经能生成像样的设施室内场景，但各类别质量参差不齐。平均 CLIP Score 为 29.23，说明提示词对齐程度中等；FID 为 208.01（对比 50 张真实参考照片），真实感差距仍然很大。类别层面差异也明显：餐厅提示词得分超过 32，而阶梯演讲厅只有 24.6 左右。这就给出了明确的基线：理想情况下，LoRA 应该降低 FID，同时保持或提升 CLIP Score。",
    },
    {
        'no': 4, 'en_title': 'LoRA Training Setup', 'cn_title': 'LoRA 训练配置',
        'time': '2:30–3:35', 'dur': '约 65 秒',
        'en': "Training ran locally on an RTX 4070 Laptop GPU with 8 GB of VRAM, so the setup was deliberately memory-safe. We used UNet-only LoRA with rank 16, batch size one, gradient accumulation four, bf16 precision, and gradient checkpointing. The training resolution was 768, a compromise between SDXL's native high-resolution behavior and the available GPU memory. A five-step smoke test first confirmed the pipeline and memory settings, then the formal run completed all 500 optimization steps in about 3 hours 34 minutes, with recoverable checkpoints every 50 steps and a final logged loss of 0.0682. The final adapter is only about 47 MB, compared with the multi-gigabyte base model.",
        'cn': "训练完全在一台 8 GB 显存的 RTX 4070 笔记本 GPU 上本地完成，因此配置刻意做了显存安全设计：仅训练 UNet 的 LoRA（rank 16）、batch size 1、梯度累积 4、bf16 精度，并开启梯度检查点。训练分辨率取 768，是在 SDXL 原生高分辨率特性与显存限制之间的折中。先用 5 步冒烟测试确认了流程和显存设置，随后正式训练跑完全部 500 个优化步，用时约 3 小时 34 分钟，每 50 步保存一次可恢复检查点，最终记录 loss 为 0.0682。最终适配器只有约 47 MB，而基座模型有数 GB。",
    },
    {
        'no': 5, 'en_title': 'Final After Results', 'cn_title': '训练后最终结果',
        'time': '3:35–4:30', 'dur': '约 55 秒',
        'en': "After training, we regenerated all 50 images with the LoRA adapter loaded, using exactly the same prompts, seeds, resolution, inference steps, and guidance scale as the baseline. The mean CLIP Score improved slightly from 29.23 to 29.72, and six of the ten prompts improved, with the largest gains in the lecture hall, music room, and computer lab scenarios. However, FID did not improve — it moved from 208.01 to 209.66, essentially flat. With only 50 generated and 50 real images, this FID difference is unstable and should not be over-interpreted. So the honest conclusion is: the LoRA improved semantic alignment slightly, but it did not make the images measurably more realistic.",
        'cn': "训练完成后，我们加载 LoRA 适配器重新生成了全部 50 张图，提示词、种子、分辨率、推理步数和引导系数都与基线完全一致。平均 CLIP Score 从 29.23 小幅提升到 29.72，10 条提示词中有 6 条提升，提升最大的是阶梯演讲厅、音乐教室和计算机房。但 FID 没有改善——从 208.01 变为 209.66，基本持平。由于生成图和真实图各只有 50 张，这个 FID 差异很不稳定，不应过度解读。所以诚实的结论是：LoRA 小幅提升了语义对齐，但并没有让图像在可量化的意义上更真实。",
    },
    {
        'no': 6, 'en_title': 'Before/After Examples & Takeaway', 'cn_title': '前后对比与结论',
        'time': '4:30–5:00', 'dur': '约 30 秒',
        'en': "The Before/After examples match the metrics. The lecture hall changes from a generic empty hall into a tiered-seat auditorium, the music room gains a clear piano and guitars, and the computer lab gets denser dual-screen workstations. On the other hand, the hallway prompt still fails to show an accessible elevator, and the modern classroom becomes messier. So the overall takeaway is: a small facility LoRA is feasible even on an 8 GB laptop GPU and it improves prompt alignment modestly, but 108 heterogeneous images — mixing people, instruments, and activity shots — are not enough to improve realism. Better data curation and more balanced facility-only images are the clear next step.",
        'cn': "前后对比图与指标是一致的：演讲厅从普通空大厅变成了有阶梯座椅的礼堂；音乐教室明确出现了钢琴和吉他；计算机房的双屏工作站更密集。另一方面，走廊提示词仍然没能生成无障碍电梯，现代教室反而更杂乱。总体结论是：在 8 GB 笔记本 GPU 上训练一个小型设施 LoRA 是可行的，提示词对齐也有小幅提升；但 108 张成分混杂的图片（混入人物、乐器和活动场景）不足以提升真实感。明确的下一步是做更好的数据筛选，补充更均衡的纯设施图片。",
    },
]

TIMING_ROWS = [
    ['Slide', 'Section', 'Time'],
    ['1', 'Goal & Research Question', '0:00–0:40'],
    ['2', 'Data & Ground Truth', '0:40–1:35'],
    ['3', 'Baseline SDXL Results', '1:35–2:30'],
    ['4', 'LoRA Training Setup', '2:30–3:35'],
    ['5', 'Final After Results', '3:35–4:30'],
    ['6', 'Before/After & Takeaway', '4:30–5:00'],
]


def header_footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFont('DaimonCJK', 8.5)
    canvas.setFillColor(LIGHT)
    canvas.drawString(2.5 * cm, h - 1.3 * cm,
                      'MSBD6000Q · Adapting SDXL to Campus Facility Concepts with LoRA · 演讲稿（中英对照）')
    canvas.setStrokeColor(HexColor('#DDDDDD'))
    canvas.setLineWidth(0.5)
    canvas.line(2.5 * cm, h - 1.5 * cm, w - 2.5 * cm, h - 1.5 * cm)
    canvas.drawCentredString(w / 2, 1.2 * cm, f'{doc.page}')
    canvas.restoreState()


def main():
    doc = SimpleDocTemplate(
        OUT, pagesize=A4,
        topMargin=2.2 * cm, bottomMargin=2 * cm,
        leftMargin=2.5 * cm, rightMargin=2.5 * cm,
        title='MSBD6000Q 5-Minute Presentation Script (EN/CN)',
        author='MSBD6000Q Project Group',
        subject='Adapting SDXL to Campus Facility Concepts with LoRA',
    )
    story = []

    story.append(Paragraph('五分钟演讲稿（中英对照）', title_st))
    story.append(Paragraph(
        'Adapting SDXL to Campus Facility Concepts with LoRA — MSBD6000Q Final Project · November 26, 2026',
        sub_st))
    story.append(Spacer(1, 8))

    tbl = Table(TIMING_ROWS, colWidths=[1.6 * cm, 9.4 * cm, 3.4 * cm], hAlign='LEFT')
    tbl.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9.5),
        ('TEXTCOLOR', (0, 0), (-1, -1), BODY),
        ('LINEABOVE', (0, 0), (-1, 0), 1.5, NAVY),
        ('LINEBELOW', (0, 0), (-1, 0), 0.75, NAVY),
        ('LINEBELOW', (0, -1), (-1, -1), 1.5, NAVY),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(tbl)
    story.append(Paragraph(
        '全程 5 分钟；英文为上台演讲词，中文为对照理解稿，不必照读。', note_st))

    for s in SLIDES:
        story.append(HRFlowable(width='100%', thickness=0.6,
                                color=HexColor('#DDDDDD'), spaceBefore=8))
        story.append(Paragraph(
            f'Slide {s["no"]} — {s["en_title"]} · {s["cn_title"]}'
            f'　（{s["time"]}，{s["dur"]}）', sec_st))
        story.append(KeepTogether([
            Paragraph('ENGLISH', tag_en),
            Paragraph(s['en'], en_st),
        ]))
        story.append(KeepTogether([
            Paragraph('中文对照', tag_cn),
            Paragraph(s['cn'], cn_st),
        ]))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print('written:', OUT)


if __name__ == '__main__':
    main()
