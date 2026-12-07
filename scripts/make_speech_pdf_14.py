# -*- coding: utf-8 -*-
"""Bilingual 5-minute script for the GROUP deck, pages 1-14 (Fengrui's part).
P1-P8: quick intro pass. P9-P14: SDXL LoRA results section.
English uses simple, spoken-style wording for easy delivery."""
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
                   'presentation', 'speech_script_14slides_bilingual.pdf')

title_st = ParagraphStyle('TitleCN', fontName='DaimonCJK-Bold', fontSize=20,
                          leading=26, textColor=NAVY, spaceAfter=4)
sub_st = ParagraphStyle('Sub', fontName='DaimonCJK', fontSize=11.5,
                        leading=16, textColor=GRAY, spaceAfter=2)
sec_st = ParagraphStyle('Section', fontName='DaimonCJK-Bold', fontSize=12.5,
                        leading=17, textColor=NAVY, spaceBefore=6, spaceAfter=2)
tag_en = ParagraphStyle('TagEN', fontName='Helvetica-Bold', fontSize=8.5,
                        leading=11, textColor=CYAN, spaceBefore=5, spaceAfter=2)
tag_cn = ParagraphStyle('TagCN', fontName='DaimonCJK-Bold', fontSize=8.5,
                        leading=11, textColor=CYAN, spaceBefore=7, spaceAfter=2)
en_st = ParagraphStyle('EN', fontName='Times-Roman', fontSize=10.8,
                       leading=15, textColor=BODY)
cn_st = ParagraphStyle('CN', fontName='DaimonCJK', fontSize=10.2,
                       leading=15.2, textColor=HexColor('#444444'))
note_st = ParagraphStyle('Note', fontName='DaimonCJK', fontSize=9,
                         leading=13, textColor=LIGHT)
part_st = ParagraphStyle('Part', fontName='DaimonCJK-Bold', fontSize=14,
                         leading=19, textColor=CYAN, spaceBefore=4, spaceAfter=2)

SLIDES = [
    # ---------------- Part 1: intro, fast pass ----------------
    {
        'part': '第一部分：背景与实验设置（快速带过，约 1 分 40 秒）',
        'no': 1, 'en_title': 'Cover', 'cn_title': '封面',
        'time': '0:00–0:05', 'dur': '5 秒',
        'en': "Good morning, everyone. Our project is School Photos Usage. We use AI models to help a school make better use of its campus photos. I will talk about the background and the image generation part.",
        'cn': "大家早上好。我们的项目是“校园照片的应用”——用 AI 模型帮助学校更好地利用校园照片。由我来讲项目背景和图像生成部分。",
    },
    {
        'no': 2, 'en_title': 'Missions', 'cn_title': '两大任务',
        'time': '0:05–0:20', 'dur': '15 秒',
        'en': "There are two missions. One: generate images of school facilities, for example, ideas for renovation. Two: search and match activity photos in a huge school photo library. I will give the background first, then focus on image generation.",
        'cn': "项目有两个任务：一是生成学校设施的图片，比如翻新方案；二是在海量的学校相册里搜索、匹配活动照片。我先讲背景，然后重点讲图像生成。",
    },
    {
        'no': 3, 'en_title': 'Facility Generation', 'cn_title': '设施生成动机',
        'time': '0:20–0:35', 'dur': '15 秒',
        'en': "Why generate facility images? When a school plans a renovation, it is hard to imagine where new facilities should go, or how they should look. Generated images give people concrete options, for example, adding a lift in the lobby.",
        'cn': "为什么要生成设施图片？学校规划翻新时，很难想象新设施该放在哪里、应该长什么样。生成的图片能给出具体方案，比如在大堂加装电梯。",
    },
    {
        'no': 4, 'en_title': 'Activity Matching', 'cn_title': '活动匹配（一句带过）',
        'time': '0:35–0:45', 'dur': '10 秒',
        'en': "The second mission is photo matching. A school has thousands of activity photos. The ImageBind model can find the ten most relevant photos for a query like \u201cathletics competition\u201d, so no one needs to look through photos one by one. My teammate will explain this part in detail.",
        'cn': "第二个任务是照片匹配：学校有成千上万张活动照片，ImageBind 模型能按查询（例如“运动会”）找出最相关的十张图，不用逐张翻找。这部分由队友稍后详细讲。",
    },
    {
        'no': 5, 'en_title': 'Overview', 'cn_title': '整体流程',
        'time': '0:45–1:00', 'dur': '15 秒',
        'en': "This is the overall pipeline. For facility images, we compare baseline and fine-tuned versions of Stable Diffusion XL and NExT-GPT. For photo matching, we compare baseline and fine-tuned ImageBind. Everything is a before-versus-after comparison.",
        'cn': "这是整体流程：设施图像部分对比 Stable Diffusion XL 和 NExT-GPT 的基座与微调版本；照片匹配部分对比 ImageBind 的基座与微调版本。所有实验都是前后对照。",
    },
    {
        'no': 6, 'en_title': 'Test Set', 'cn_title': '测试集',
        'time': '1:00–1:10', 'dur': '10 秒',
        'en': "For evaluation, we built a test set: ten facility types, like the computer lab, entrance lobby, and music room, with five real photos each, downloaded from Pexels.",
        'cn': "评估方面，我们准备了测试集：10 类设施，例如计算机房、入口大堂、音乐教室，每类 5 张真实照片，来自 Pexels。",
    },
    {
        'no': 7, 'en_title': 'Testing Prompts', 'cn_title': '测试提示词',
        'time': '1:10–1:20', 'dur': '10 秒',
        'en': "We wrote ten prompts, one for each facility type, and generated five images per prompt, with both the baseline and the tuned models, under identical settings.",
        'cn': "我们写了 10 条提示词，每类设施一条，用基座和微调模型在完全相同的条件下各生成 5 张图。",
    },
    {
        'no': 8, 'en_title': 'Quantitative Evaluations', 'cn_title': '量化指标',
        'time': '1:20–1:40', 'dur': '20 秒',
        'en': "We use two metrics. FID measures how close the generated images are to real photos, lower is better. CLIP Score measures whether the image matches the prompt, higher is better. One caveat: with only 50 images on each side, FID is a rough estimate.",
        'cn': "我们用两个指标：FID 衡量生成图与真实照片有多接近，越低越好；CLIP Score 衡量图片是否符合提示词，越高越好。提醒一点：两边各只有 50 张图，FID 只是个粗略估计。",
    },
    # ---------------- Part 2: SDXL LoRA results ----------------
    {
        'part': '第二部分：SDXL LoRA 实验与结果（重点，约 3 分 10 秒）',
        'no': 9, 'en_title': 'Goal & Research Question', 'cn_title': '目标与研究问题',
        'time': '1:40–2:00', 'dur': '20 秒',
        'en': "Now my part in detail. The question is simple: can a small LoRA adapter make SDXL better at drawing school facilities? We freeze the base SDXL model and only train a small adapter on facility photos. Before and After use identical prompts, seeds, and settings.",
        'cn': "下面详细讲我负责的部分。问题很简单：一个小型 LoRA 适配器能否让 SDXL 把学校设施画得更好？我们冻结 SDXL 基座，只在设施照片上训练一个小适配器。前后两次生成使用完全相同的提示词、种子和设置。",
    },
    {
        'no': 10, 'en_title': 'Data and Ground Truth', 'cn_title': '数据与基准真值',
        'time': '2:00–2:30', 'dur': '30 秒',
        'en': "We cleaned the data first. From 300 candidate images, we removed 5 that were exact copies of the test set, and filtered out low-resolution ones. That left 108 training images. The test set is separate: 50 real photos, 10 scenarios, 5 each. We wrote an English caption for every training image by hand, because SDXL works much better with English text. This is a small-sample experiment on purpose.",
        'cn': "我们先清洗了数据：300 张候选图里去掉 5 张与测试集完全重复的，再过滤低分辨率图片，剩下 108 张训练图。测试集是独立的：50 张真实照片，10 个场景各 5 张。每张训练图都人工写了英文描述，因为 SDXL 对英文的反应好得多。我们有意把它做成小样本实验。",
    },
    {
        'no': 11, 'en_title': 'Baseline', 'cn_title': '基线结果',
        'time': '2:30–3:00', 'dur': '30 秒',
        'en': "Before LoRA, the base model already draws reasonable facility rooms, but the quality is uneven. The mean CLIP Score is 29.23, okay but not great. The FID is 208.01, quite far from real photos. And it varies by category: the canteen scores above 32, but the lecture hall only 24.6. That is the baseline the LoRA needs to beat.",
        'cn': "加载 LoRA 之前，基座模型画的设施房间已经算合理，但质量不均。平均 CLIP Score 29.23，还行但不算好；FID 208.01，离真实照片还很远。类别差异也明显：餐厅超过 32 分，演讲厅只有 24.6。这就是 LoRA 需要超越的基线。",
    },
    {
        'no': 12, 'en_title': 'LoRA Training', 'cn_title': 'LoRA 训练',
        'time': '3:00–3:35', 'dur': '35 秒',
        'en': "Training ran fully on a laptop, an RTX 4070 with 8 GB of VRAM. To fit in memory, we trained only the UNet part, with LoRA rank 16, batch size 1, and bf16 precision. We first ran a 5-step test to make sure nothing crashes. Then the full run finished all 500 steps in about three and a half hours. The final adapter is only 47 MB.",
        'cn': "训练完全在笔记本上完成，RTX 4070，8 GB 显存。为了装进显存，我们只训练 UNet 部分，LoRA rank 16、batch size 1、bf16 精度。先跑了 5 步测试确保不会崩，然后正式跑完 500 步，约 3 个半小时。最终的适配器只有 47 MB。",
    },
    {
        'no': 13, 'en_title': 'Final Results', 'cn_title': '最终结果',
        'time': '3:35–4:20', 'dur': '45 秒',
        'en': "After training, we generated all 50 images again with the adapter, using identical settings. CLIP Score went up a little, from 29.23 to 29.72. Six out of ten prompts improved. The biggest gains are the lecture hall, music room, and computer lab. But FID did not improve, 208 to 209.66, basically flat. And with only 50 images, that difference means little. So the honest conclusion: LoRA helped the model follow the prompts a bit better, but the images did not become more realistic.",
        'cn': "训练完成后，我们用适配器在相同条件下重新生成了全部 50 张图。CLIP Score 小幅上升，从 29.23 到 29.72，10 条提示词里 6 条提升，提升最大的是演讲厅、音乐教室和计算机房。但 FID 没有改善，208 到 209.66，基本持平；而且只有 50 张图，这点差异意义不大。所以诚实的结论是：LoRA 让模型更听得懂提示词了一点，但图片并没有变得更真实。",
    },
    {
        'no': 14, 'en_title': "What Worked, What Didn't", 'cn_title': '成败对比与结论',
        'time': '4:20–4:50', 'dur': '30 秒',
        'en': "The examples match the numbers. The lecture hall now looks like a real auditorium with tiered seats. The music room has a clear piano and guitars. But the hallway still has no accessible lift, and the modern classroom looks messier. So: a small LoRA works even on a laptop, and it helps prompt alignment a little, but 108 mixed images are not enough to make photos look more real. Better data is the clear next step. Thank you. My teammate will continue.",
        'cn': "示例和数字是一致的：演讲厅现在像真正有阶梯座椅的礼堂，音乐教室有清晰的钢琴和吉他；但走廊里仍没有无障碍电梯，现代教室反而更乱。所以结论是：小型 LoRA 在笔记本上也能跑，提示词对齐略有提升，但 108 张成分混杂的图不足以让照片更真实，更好的数据是明确的下一步。谢谢，下面交给我的队友。",
    },
]

TIMING_ROWS = [
    ['Pages', 'Section', 'Time', 'Pace'],
    ['P1–P4', 'Cover, missions, motivation', '0:00–0:45', 'Fast'],
    ['P5–P8', 'Overview, test set, prompts, metrics', '0:45–1:40', 'Fast'],
    ['P9–P10', 'Goal, data', '1:40–2:30', 'Normal'],
    ['P11–P12', 'Baseline, LoRA training', '2:30–3:35', 'Normal'],
    ['P13', 'Final results', '3:35–4:20', 'Slow down'],
    ['P14', 'Before/After, takeaway, handover', '4:20–4:50', 'Normal'],
]


def header_footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFont('DaimonCJK', 8.5)
    canvas.setFillColor(LIGHT)
    canvas.drawString(2.5 * cm, h - 1.3 * cm,
                      'MSBD6000Q · School Photos Usage · 演讲稿 P1–P14（中英对照）')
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
        title='MSBD6000Q 5-Minute Script P1-P14 (EN/CN, simple English)',
        author='MSBD6000Q Project Group',
        subject='School Photos Usage — pages 1-14',
    )
    story = []
    story.append(Paragraph('五分钟演讲稿 P1–P14（中英对照）', title_st))
    story.append(Paragraph(
        'School Photos Usage — MSBD6000Q Final Project · November 26, 2026 · TIAN Fengrui',
        sub_st))
    story.append(Spacer(1, 8))

    tbl = Table(TIMING_ROWS, colWidths=[2.2 * cm, 7.6 * cm, 2.6 * cm, 2.0 * cm],
                hAlign='LEFT')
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
        '总时长约 4 分 50 秒，留 10 秒缓冲。P1–P8 快速带过（每页 5–20 秒），P13 结果页放慢。英文为上台词（简单口语版），中文只供理解。'
        '注意：P8 页标题有笔误 “Evaluationsv”，建议提醒做 PPT 的同学改掉。', note_st))

    for s in SLIDES:
        if 'part' in s:
            story.append(Spacer(1, 6))
            story.append(Paragraph(s['part'], part_st))
        story.append(HRFlowable(width='100%', thickness=0.6,
                                color=HexColor('#DDDDDD'), spaceBefore=6))
        story.append(Paragraph(
            f'P{s["no"]} — {s["en_title"]} · {s["cn_title"]}'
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
