"""
知乎灵感引擎 - 分享PPT生成脚本
使用: python create_ppt.py
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
import os

# 创建演示文稿
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(5.625)

# 配色方案
COLORS = {
    'primary': RGBColor(2, 128, 144),
    'secondary': RGBColor(0, 168, 150),
    'accent': RGBColor(2, 195, 154),
    'dark': RGBColor(26, 26, 46),
    'light': RGBColor(248, 249, 250),
    'text': RGBColor(45, 55, 72),
    'muted': RGBColor(113, 128, 150),
    'white': RGBColor(255, 255, 255),
}


def add_bg(slide, color):
    """设置背景色"""
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text(slide, text, left, top, w, h, size=14, bold=False, color=None, align='left'):
    """添加文本"""
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    if color:
        p.font.color.rgb = color
    if align == 'center':
        p.alignment = PP_ALIGN.CENTER
    return box


def add_rect(slide, left, top, w, h, fill_color, line=None):
    """添加矩形"""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line:
        shape.line.color.rgb = line
    else:
        shape.line.fill.background()
    return shape


def add_oval(slide, left, top, w, h, fill_color):
    """添加圆形"""
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape


# ============================================
# Slide 1: 封面
# ============================================
s1 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s1, COLORS['dark'])
add_oval(s1, -1.5, -1, 4, 4, COLORS['primary'])
add_oval(s1, 7.5, 3.5, 4, 4, COLORS['secondary'])
add_text(s1, "知乎灵感引擎", 0.5, 1.8, 9, 1, 48, True, COLORS['white'], 'center')
add_text(s1, "AI 赋能内容创作，从灵感到发布的一站式解决方案", 0.5, 2.9, 9, 0.6, 20, False, COLORS['accent'], 'center')
add_rect(s1, 3, 4.8, 4, 0.03, COLORS['accent'])
add_text(s1, "让AI成为你的创作助手", 0.5, 5.0, 9, 0.4, 14, False, COLORS['muted'], 'center')


# ============================================
# Slide 2: 痛点分析
# ============================================
s2 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s2, COLORS['light'])
add_text(s2, "创作者的困扰", 0.5, 0.4, 9, 0.7, 36, True, COLORS['primary'])

pain_points = [
    ("选题困难", "不知道写什么，犹豫不决"),
    ("结构混乱", "有想法但写出来逻辑不清"),
    ("AI味太重", "生成的内容生硬、不自然"),
    ("观点片面", "只从单一角度分析，缺乏深度"),
]

for i, (title, desc) in enumerate(pain_points):
    x = 0.5 + (i % 2) * 4.7
    y = 1.4 + (i // 2) * 1.9
    add_rect(s2, x, y, 4.3, 1.6, COLORS['white'])
    add_rect(s2, x, y, 0.08, 1.6, COLORS['primary'])
    add_oval(s2, x + 0.2, y + 0.25, 0.4, 0.4, COLORS['secondary'])
    add_text(s2, str(i + 1), x + 0.2, y + 0.25, 0.4, 0.4, 18, True, COLORS['white'], 'center')
    add_text(s2, title, x + 0.8, y + 0.2, 3.3, 0.4, 18, True, COLORS['text'])
    add_text(s2, desc, x + 0.8, y + 0.7, 3.3, 0.6, 14, False, COLORS['muted'])


# ============================================
# Slide 3: 解决方案
# ============================================
s3 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s3, COLORS['dark'])
add_text(s3, "解决方案", 0.5, 0.4, 9, 0.7, 36, True, COLORS['white'])
add_oval(s3, 4, 2.0, 2, 2, COLORS['primary'])
add_text(s3, "知乎\n灵感引擎", 4, 2.5, 2, 1, 14, True, COLORS['white'], 'center')

modules = [("灵感激发", 0), ("结构梳理", 60), ("内容精加工", 120),
           ("观点辩证", 180), ("多模态", 240), ("发布准备", 300)]
import math
for name, angle in modules:
    rad = math.radians(angle)
    cx, cy, r = 5, 3, 2.3
    x = cx + r * math.cos(rad) - 0.6
    y = cy + r * math.sin(rad) - 0.4
    add_oval(s3, x, y, 1.2, 1.2, COLORS['secondary'])
    add_text(s3, name, x, y + 0.3, 1.2, 0.6, 10, True, COLORS['white'], 'center')


# ============================================
# Slide 4: 灵感激发
# ============================================
s4 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s4, COLORS['light'])
add_rect(s4, 0, 0, 10, 1.2, COLORS['primary'])
add_text(s4, "灵感激发 - 解决不知道写什么", 0.5, 0.35, 9, 0.6, 28, True, COLORS['white'])

features = [
    ("高流量选题生成", "基于热点分析，生成吸引眼球的主题"),
    ("创作角度分析", "分析目标读者，找到最佳切入角度"),
    ("热点趋势追踪", "结合时事热点，借势获取流量"),
]
for i, (title, desc) in enumerate(features):
    y = 1.6 + i * 1.2
    add_oval(s4, 0.5, y, 0.5, 0.5, COLORS['secondary'])
    add_text(s4, str(i + 1), 0.5, y + 0.05, 0.5, 0.4, 18, True, COLORS['white'], 'center')
    add_text(s4, title, 1.2, y - 0.05, 4, 0.4, 18, True, COLORS['text'])
    add_text(s4, desc, 1.2, y + 0.4, 4, 0.4, 14, False, COLORS['muted'])

add_rect(s4, 5.5, 1.6, 4, 3.5, COLORS['white'])
add_rect(s4, 5.5, 1.6, 4, 0.5, COLORS['accent'])
add_text(s4, "示例输出", 5.5, 1.65, 4, 0.4, 14, True, COLORS['dark'], 'center')
add_text(s4, '标题："35岁还没升职？可能是你踩了这3个职场雷区"\n\n角度：从职场老黄牛逆袭的角度切入\n\n热点：结合"35岁职场危机"话题', 5.7, 2.3, 3.6, 2.5, 12, False, COLORS['text'])


# ============================================
# Slide 5: 内容精加工
# ============================================
s5 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s5, COLORS['light'])
add_rect(s5, 0, 0, 10, 1.2, COLORS['secondary'])
add_text(s5, "内容精加工 - 消除AI味，让内容更自然", 0.5, 0.35, 9, 0.6, 28, True, COLORS['white'])

polish = [
    ("消除AI痕迹", ["去除机械表达", "增加口语化", "自然过渡句"]),
    ("语言优化", ["优化句式结构", "精准用词", "节奏把控"]),
    ("情感共鸣", ["加入真实故事", "读者视角", "引发互动"]),
]
for i, (title, items) in enumerate(polish):
    x = 0.5 + i * 3.1
    add_rect(s5, x, 1.6, 2.9, 3.5, COLORS['white'])
    add_text(s5, title, x, 2.5, 2.9, 0.5, 16, True, COLORS['text'], 'center')
    add_text(s5, "\n".join(f"• {item}" for item in items), x + 0.3, 3.1, 2.3, 1.6, 12, False, COLORS['muted'])


# ============================================
# Slide 6: 观点辩证
# ============================================
s6 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s6, COLORS['light'])
add_rect(s6, 0, 0, 10, 1.2, COLORS['primary'])
add_text(s6, "观点辩证 - 多角度深度分析", 0.5, 0.35, 9, 0.6, 28, True, COLORS['white'])

add_rect(s6, 0.5, 1.6, 4.3, 3.5, COLORS['primary'])
add_text(s6, "支持观点", 0.5, 1.8, 4.3, 0.5, 18, True, COLORS['white'], 'center')
add_text(s6, "• 提供有力论据支撑\n• 引用权威数据案例\n• 分析支持者的立场逻辑", 0.8, 2.5, 3.7, 2.2, 14, False, COLORS['white'])

add_rect(s6, 5.2, 1.6, 4.3, 3.5, COLORS['secondary'])
add_text(s6, "反对观点", 5.2, 1.8, 4.3, 0.5, 18, True, COLORS['white'], 'center')
add_text(s6, "• 指出潜在问题风险\n• 揭示不同角度解读\n• 展现客观理性分析", 5.5, 2.5, 3.7, 2.2, 14, False, COLORS['white'])

add_text(s6, "帮助创作者形成客观、深度的论述", 0.5, 5.2, 9, 0.4, 14, False, COLORS['muted'], 'center')


# ============================================
# Slide 7: 技术架构
# ============================================
s7 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s7, COLORS['dark'])
add_text(s7, "技术架构", 0.5, 0.4, 9, 0.7, 36, True, COLORS['white'])

tech = [("Python", "核心逻辑"), ("Gradio", "Web界面"), ("DeepSeek", "LLM引擎")]
for i, (name, desc) in enumerate(tech):
    x = 0.8 + i * 3.1
    add_rect(s7, x, 1.4, 2.7, 1.2, COLORS['primary'])
    add_text(s7, name, x, 1.5, 2.7, 0.6, 18, True, COLORS['white'], 'center')
    add_text(s7, desc, x, 2.1, 2.7, 0.4, 12, False, COLORS['accent'], 'center')

feats = ["模块化设计 - 每个功能独立Stage", "Pipeline模式 - 支持完整流程一键生成",
         "上下文传递 - 各阶段数据无缝衔接", "异步执行 - Web界面不卡顿", "知识库增强 - 接入灵感挖掘知识"]
add_text(s7, "\n".join(feats), 0.8, 2.9, 8.4, 2.4, 16, False, COLORS['white'])


# ============================================
# Slide 8: 使用方式
# ============================================
s8 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s8, COLORS['light'])
add_text(s8, "使用方式", 0.5, 0.4, 9, 0.7, 36, True, COLORS['primary'])

add_rect(s8, 0.5, 1.3, 4.3, 2.0, COLORS['primary'])
add_text(s8, "Web界面（推荐）", 0.5, 1.5, 4.3, 0.5, 18, True, COLORS['white'], 'center')
add_text(s8, "python web_app_v2.py\n访问 http://localhost:7861", 0.7, 2.1, 3.9, 1.0, 14, False, COLORS['white'])

add_rect(s8, 5.2, 1.3, 4.3, 2.0, COLORS['secondary'])
add_text(s8, "命令行模式", 5.2, 1.5, 4.3, 0.5, 18, True, COLORS['white'], 'center')
add_text(s8, 'python main.py -m full -t "主题"', 5.4, 2.1, 3.9, 1.0, 14, False, COLORS['white'])

add_text(s8, "命令行参数说明：", 0.5, 3.6, 9, 0.4, 16, True, COLORS['text'])
add_text(s8, "-t, --topic    创作主题（必填）\n--type         内容类型：回答/文章/想法\n-m, --module   运行模块", 0.5, 4.1, 9, 1.2, 13, False, COLORS['muted'])


# ============================================
# Slide 9: 效果对比
# ============================================
s9 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s9, COLORS['light'])
add_text(s9, "使用效果对比", 0.5, 0.4, 9, 0.7, 36, True, COLORS['primary'])

table_data = [
    ["指标", "传统方式", "使用Agent"],
    ["选题时间", "30分钟+", "3分钟"],
    ["内容结构", "随意", "专业框架"],
    ["AI味道", "明显", "自然流畅"],
    ["多角度分析", "单一", "辩证全面"],
    ["配图制作", "需要额外工具", "自动生成"],
]

tbl = s9.shapes.add_table(6, 3, Inches(1), Inches(1.3), Inches(8), Inches(3.2)).table
tbl.columns[0].width = Inches(2.5)
tbl.columns[1].width = Inches(2.75)
tbl.columns[2].width = Inches(2.75)

for i, row in enumerate(table_data):
    for j, val in enumerate(row):
        cell = tbl.cell(i, j)
        cell.text = val
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(14)
        p.alignment = PP_ALIGN.CENTER
        if i == 0:
            p.font.bold = True
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLORS['primary']
            p.font.color.rgb = COLORS['white']
        else:
            p.font.color.rgb = COLORS['text']

add_rect(s9, 2, 4.8, 6, 0.5, COLORS['accent'])
add_text(s9, "效率提升 10倍+，内容质量更有保障！", 2, 4.85, 6, 0.4, 16, True, COLORS['dark'], 'center')


# ============================================
# Slide 10: 结束页
# ============================================
s10 = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s10, COLORS['dark'])
add_oval(s10, -2, -2, 5, 5, COLORS['primary'])
add_oval(s10, 7, 3, 5, 5, COLORS['secondary'])
add_text(s10, "谢谢大家！", 0.5, 1.8, 9, 1, 48, True, COLORS['white'], 'center')
add_text(s10, "欢迎交流探讨", 0.5, 3.0, 9, 0.6, 24, False, COLORS['accent'], 'center')
add_rect(s10, 3.5, 3.8, 3, 0.03, COLORS['accent'])
add_text(s10, "知乎灵感引擎 - 让AI成为你的创作助手", 0.5, 4.2, 9, 0.4, 14, False, COLORS['muted'], 'center')


# 保存
output_path = "D:\\工作\\2026\\workbuddy\\AI\\zhihu_agent\\zhihu_engine\\知乎灵感引擎分享.pptx"
prs.save(output_path)
print(f"[OK] PPT generated: {output_path}")
