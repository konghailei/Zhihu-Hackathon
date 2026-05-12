# -*- coding: utf-8 -*-
"""生成知乎灵感引擎用户操作手册（中文版）"""

from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── 页面设置 ────────────────────────────────────────────────────
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)
section.top_margin = Cm(2.5)
section.bottom_margin = Cm(2.5)

# ── 颜色常量 ────────────────────────────────────────────────────
COLOR_PURPLE = RGBColor(0x6B, 0x46, 0xC1)   # 主色
COLOR_LIGHT_PURPLE = RGBColor(0xE9, 0xD8, 0xFD)  # 浅紫背景
COLOR_DARK = RGBColor(0x1F, 0x20, 0x36)
COLOR_GRAY = RGBColor(0x6B, 0x72, 0x8C)
COLOR_GREEN = RGBColor(0x05, 0x86, 0x4A)
COLOR_GREEN_BG = RGBColor(0xD1, 0xFA, 0xE5)
COLOR_ORANGE = RGBColor(0xC2, 0x41, 0x0D)
COLOR_ORANGE_BG = RGBColor(0xFE, 0xEB, 0xE5)
COLOR_BLUE = RGBColor(0x1D, 0x4E, 0x89)
COLOR_BLUE_BG = RGBColor(0xDB, 0xE8, 0xFE)
COLOR_RED = RGBColor(0xBE, 0x12, 0x12)
COLOR_RED_BG = RGBColor(0xFE, 0xD7, 0xD7)
COLOR_YELLOW = RGBColor(0x7C, 0x3F, 0x00)
COLOR_YELLOW_BG = RGBColor(0xFF, 0xFB, 0xEB)
COLOR_CODE_BG = RGBColor(0xF3, 0xF4, 0xF6)
COLOR_CODE_BORDER = RGBColor(0xD1, 0xD5, 0xDB)

# ── 辅助函数 ────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def set_cell_border(cell, top=None, bottom=None, left=None, right=None):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for side, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        if val:
            border = OxmlElement(f'w:{side}')
            border.set(qn('w:val'), val.get('val', 'single'))
            border.set(qn('w:sz'), str(val.get('sz', 4)))
            border.set(qn('w:space'), '0')
            border.set(qn('w:color'), val.get('color', 'auto'))
            tcBorders.append(border)
    tcPr.append(tcBorders)

def page_break():
    p = doc.add_paragraph()
    run = p.add_run()
    run.add_break(WD_BREAK.PAGE)

def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run('  ' + text)
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = COLOR_PURPLE
    # 下划线装饰线
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(10)
    r = p2.add_run('─' * 50)
    r.font.color.rgb = COLOR_PURPLE
    r.font.size = Pt(8)

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(13)
    run.font.color.rgb = COLOR_DARK

def h3(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run('▶ ' + text)
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = COLOR_PURPLE

def body(text, indent=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    if indent:
        p.paragraph_format.left_indent = Cm(0.8)
    run = p.add_run(text)
    run.font.size = Pt(10.5)
    run.font.color.rgb = COLOR_DARK

def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.left_indent = Cm(0.5)
    run = p.add_run(text)
    run.font.size = Pt(10.5)
    run.font.color.rgb = COLOR_DARK

def code_block(lines):
    """代码/命令高亮框"""
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.5)
        p.paragraph_format_shading = None
        run = p.add_run(line if line else ' ')
        run.font.name = 'Consolas'
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
        # 设置单元格背景
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), 'F3F4F6')
        pPr.append(shd)

def styled_box(label, text, bg_hex='F3F4F6', label_color=None, text_color=None):
    """带标签和内容的样式框"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.3)
    if label:
        r1 = p.add_run(label)
        r1.bold = True
        r1.font.size = Pt(10)
        r1.font.color.rgb = label_color or COLOR_DARK
    r2 = p.add_run(text)
    r2.font.size = Pt(10)
    r2.font.color.rgb = text_color or COLOR_DARK
    # 左边框
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    left.set(qn('w:val'), 'single')
    left.set(qn('w:sz'), '12')
    left.set(qn('w:space'), '4')
    left.set(qn('w:color'), bg_hex if bg_hex != 'F3F4F6' else '6B46C1')
    pBdr.append(left)
    pPr.append(pBdr)
    pPr_shd = OxmlElement('w:shd')
    pPr_shd.set(qn('w:val'), 'clear')
    pPr_shd.set(qn('w:color'), 'auto')
    pPr_shd.set(qn('w:fill'), 'F9FAFB')
    pPr.append(pPr_shd)

def tip_box(text):
    styled_box('💡 提示: ', text, bg_hex='059669', label_color=COLOR_GREEN)

def warn_box(text):
    styled_box('⚠️ 注意: ', text, bg_hex='C2410D', label_color=COLOR_ORANGE)

def info_box(text):
    styled_box('ℹ️ 说明: ', text, bg_hex='1D4ED8', label_color=COLOR_BLUE)

def section_table(headers, rows, col_widths=None):
    """带表头颜色、斑马行的表格"""
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    # 表头
    hdr_row = tbl.rows[0]
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        cell.text = ''
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_bg(cell, '6B46C1')
    # 数据行
    for ri, row in enumerate(rows):
        tbl_row = tbl.rows[ri + 1]
        bg = 'F9FAFB' if ri % 2 == 0 else 'FFFFFF'
        for ci, val in enumerate(row):
            cell = tbl_row.cells[ci]
            cell.text = ''
            run = cell.paragraphs[0].add_run(str(val))
            run.font.size = Pt(10)
            run.font.color.rgb = COLOR_DARK
            set_cell_bg(cell, bg)
    # 列宽
    if col_widths:
        for ri, row in enumerate(tbl.rows):
            for ci, cell in enumerate(row.cells):
                cell.width = col_widths[ci]
    doc.add_paragraph()


# ══════════════════════════════════════════════════════════════
#  封面
# ══════════════════════════════════════════════════════════════
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(60)
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('知乎灵感引擎')
run.bold = True
run.font.size = Pt(36)
run.font.color.rgb = COLOR_PURPLE

p2 = doc.add_paragraph()
p2.paragraph_format.space_before = Pt(4)
p2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = p2.add_run('用户操作手册')
run2.bold = True
run2.font.size = Pt(24)
run2.font.color.rgb = COLOR_DARK

p3 = doc.add_paragraph()
p3.paragraph_format.space_before = Pt(20)
p3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
run3 = p3.add_run('ZhihuEngine · 用户指南')
run3.font.size = Pt(13)
run3.font.color.rgb = COLOR_GRAY

p4 = doc.add_paragraph()
p4.paragraph_format.space_before = Pt(10)
p4.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
run4 = p4.add_run('版本 1.0  |  2026年5月')
run4.font.size = Pt(11)
run4.font.color.rgb = COLOR_GRAY

page_break()


# ══════════════════════════════════════════════════════════════
#  目录（手动模拟）
# ══════════════════════════════════════════════════════════════
h1('目  录')
for item, pg in [
    ('第一章  快速开始', '3'),
    ('第二章  界面概览', '4'),
    ('第三章  单模块使用指南', '5'),
    ('第四章  完整 Pipeline 工作流', '8'),
    ('第五章  历史记录管理', '10'),
    ('第六章  常见问题（FAQ）', '11'),
    ('第七章  附录', '13'),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(item)
    run.font.size = Pt(11)
    run.font.color.rgb = COLOR_DARK
    dots = '．' * max(1, 50 - len(item))
    p.add_run(dots)
    pg_run = p.add_run(pg)
    pg_run.font.size = Pt(11)
    pg_run.font.color.rgb = COLOR_GRAY
page_break()


# ══════════════════════════════════════════════════════════════
#  第一章
# ══════════════════════════════════════════════════════════════
h1('第一章  快速开始')

h2('1.1  系统要求')
section_table(
    ['项目', '要求'],
    [
        ['操作系统', 'Windows 10/11（64位）'],
        ['内存', '建议 8GB 及以上'],
        ['Python', '3.9 ~ 3.12'],
        ['网络', '需访问 OpenAI 兼容 API（配置代理或直连）'],
    ],
    col_widths=[Cm(4), Cm(11)]
)

h2('1.2  安装依赖')
body('在项目根目录下打开终端，执行：')
code_block(['pip install -r requirements.txt'])
warn_box('如果安装失败，尝试用管理员权限打开终端，或切换到国内镜像源。')

h2('1.3  配置 API')
body('打开 config.ini，填写你的 API 配置：')
code_block([
    '[api]',
    'api_key = sk-your-api-key-here',
    'base_url = https://api.openai.com/v1  # 或你的代理地址',
    'model = gpt-4o-mini',
])
info_box('base_url 留空则默认连接 OpenAI 官方接口。代理格式示例：https://api.coding.dev/v1')

h2('1.4  启动程序')
body('双击运行以下脚本，或在终端执行命令：')
code_block([
    '# 方式一：双击运行（推荐）',
    '启动Web界面.bat',
    '',
    '# 方式二：命令行启动',
    'python web_app_v2.py',
])
tip_box('启动成功后会显示访问地址，默认是 http://localhost:7860')

h2('1.5  快速验证')
body('启动后按顺序完成以下检查，确认一切正常：')
bullet('打开 http://localhost:7860，界面正常显示')
bullet('顶部状态栏显示"已连接 API"')
bullet('任意切换 6 个模块 Tab，界面响应正常')
bullet('在灵感激发 Tab 输入一个主题，点击生成，等待结果返回')

warn_box('如果提示"API 连接失败"，先检查 config.ini 中的 api_key 和 base_url 是否正确，再确认网络是否可达。')
page_break()


# ══════════════════════════════════════════════════════════════
#  第二章
# ══════════════════════════════════════════════════════════════
h1('第二章  界面概览')

h2('2.1  顶部状态栏')
body('启动后界面最上方的状态条，显示当前系统运行状态：')
section_table(
    ['状态信息', '含义'],
    [
        ['✅ 已连接 API', 'API 配置正常，可以正常使用'],
        ['⏳ 等待输入', '各 Tab 正常，处于空闲状态'],
        ['🔄 生成中...', '后端正在处理，请耐心等待'],
        ['❌ API 连接失败', '请检查 config.ini 配置和网络'],
    ],
    col_widths=[Cm(4), Cm(11)]
)

h2('2.2  底部功能入口')
body('界面底部提供 4 个核心功能入口：')
bullet('📂 查看历史：打开历史文件目录，快速找到之前生成的内容')
bullet('📄 当前状态：查看当前会话生成的所有文件路径')
bullet('🔧 配置设置：快捷修改 config.ini 参数（需重启生效）')
bullet('📖 使用说明：打开本手册')

h2('2.3  6个模块 Tab 导航')
body('每个模块都包含相同的结构：输入区 → 操作按钮 → 结果展示区。')
section_table(
    ['Tab 名称', '功能', '适用场景'],
    [
        ['💡 灵感激发', '生成创作灵感和大纲方案', '从零开始找话题方向'],
        ['📋 结构化大纲', '将灵感扩展为详细文章结构', '有想法但不知道如何组织'],
        ['✨ 精加工润色', '提升文字质量和表达力', '初稿完成，需要提升可读性'],
        ['⚔️ 辩证思考', '提供正反两面的深入分析', '需要多元视角看待问题'],
        ['🎨 视觉设计', '生成文章配套图片素材', '需要封面图或插图'],
        ['📤 发布准备', '整合所有内容，输出发布格式', '最终发布前的整合步骤'],
    ],
    col_widths=[Cm(3.5), Cm(5.5), Cm(6)]
)
page_break()


# ══════════════════════════════════════════════════════════════
#  第三章
# ══════════════════════════════════════════════════════════════
h1('第三章  单模块使用指南')

h2('3.1  通用操作流程')
body('每个模块的使用流程完全一致，按以下步骤操作即可：')
numbered = ['切换到对应 Tab（如「💡 灵感激发」）', '在左侧输入区填写必要参数', '点击模块名称按钮开始生成（如「💡 灵感激发」）', '等待处理完成后，在右侧查看生成结果', '点击「复制」将结果复制到剪贴板', '打开知乎发布页面粘贴内容']
for i, step in enumerate(numbered, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.5)
    r1 = p.add_run(f'{i}. ')
    r1.bold = True
    r1.font.size = Pt(10.5)
    r2 = p.add_run(step)
    r2.font.size = Pt(10.5)
warn_box('点击按钮后请勿频繁重复点击。系统正在处理，重复点击会导致排队和资源浪费。')

h2('3.2  💡 灵感激发')
h3('功能说明')
body('根据你输入的创作主题，自动生成 3 个不同角度的大纲方案，供你选择和参考。')

h3('输入参数')
bullet('输入：创作主题（必填，如「35岁职场危机如何破局」）')
bullet('输入：内容类型（回答/文章/想法，默认为「回答」）')

h3('操作步骤')
bullet('第1步：切换到「💡 灵感激发」Tab')
bullet('第2步：输入创作主题（如「程序员35岁危机如何破局」）')
bullet('第3步：选择内容类型（默认为回答，可不填）')
bullet('第4步：点击「💡 灵感激发」按钮')
bullet('第5步：等待生成，阅读右侧展示的 3 个方案')
bullet('第6步：选择最合适的大纲，进入下一步骤')

h3('输出结果')
body('生成 3 个大纲方案，每个方案包含：核心观点、分段结构、开头结尾建议。')
tip_box('建议优先参考方案二，通常是最平衡、最具可读性的选择。')

h2('3.3  📋 结构化大纲')
h3('功能说明')
body('将灵感激发阶段选定的大纲方案，扩展为详细的分段落文章结构，包含每个段落的中心句和核心要点。')

h3('输入参数')
bullet('输入：灵感阶段的结果（从灵感 Tab 获得）')
bullet('输入：当前主题描述')

h3('操作步骤')
bullet('第1步：切换到「📋 结构化大纲」Tab')
bullet('第2步：将灵感激发 Tab 的结果复制到输入框（也可让系统自动读取）')
bullet('第3步：点击「📋 结构化大纲」按钮')
bullet('第4步：查看右侧展示的详细分段落结构')

h3('输出结果')
body('完整的分段落文章结构，每个段落包含：段落序号、中心句、分段要点。')

h2('3.4  ✨ 精加工润色')
h3('功能说明')
body('将大纲阶段的文字进行深度润色，提升可读性、表达力和感染力，使内容更贴近真实用户的表达风格。')

h3('输入参数')
bullet('输入：结构化大纲阶段的内容（支持自动读取）')

h3('操作步骤')
bullet('第1步：切换到「✨ 精加工润色」Tab')
bullet('第2步：确认输入框已填充内容（可手动复制粘贴）')
bullet('第3步：点击「✨ 精加工润色」按钮')
bullet('第4步：在右侧查看润色后的内容')
bullet('第5步：如需进一步调整，可重复点击再次润色')

h3('输出结果')
body('润色后的完整文章内容，保留原有结构，全面提升文字质量。')
info_box('精加工是质量提升的关键环节，建议不要跳过。')

h2('3.5  ⚔️ 辩证思考')
h3('功能说明')
body('针对当前主题，从正反两个角度进行深入分析，提供多维度的思考角度，丰富文章深度。')

h3('输入参数')
bullet('输入：争议话题（必填，如「996工作制合理吗?」）')

h3('操作步骤')
bullet('第1步：切换到「⚔️ 辩证思考」Tab')
bullet('第2步：输入一个有争议性的话题')
bullet('第3步：点击「⚔️ 辩证思考」按钮')
bullet('第4步：查看正反两面的分析内容')

h3('输出结果')
body('正面观点（3-4条论据）+ 反面观点（3-4条论据），可直接作为文章素材使用。')

h2('3.6  🎨 视觉设计')
h3('功能说明')
body('根据文章主题，自动生成配套的图片素材，包括文章封面图和内容插图。')

h3('输入参数')
bullet('输入：文章主题描述（系统可自动读取前序内容）')

h3('操作步骤')
bullet('第1步：切换到「🎨 视觉设计」Tab')
bullet('第2步：确认输入框已填充主题描述')
bullet('第3步：点击「🎨 视觉设计」按钮')
bullet('第4步：等待图片生成完成')
bullet('第5步：下载生成的图片（右键另存为，或使用界面中的下载按钮）')

h3('输出结果')
body('生成 2-4 张配套图片，保存到项目 output/visual 目录。')
warn_box('图片生成需要较长时间（30秒-2分钟），请耐心等待，不要重复点击。')

h2('3.7  📤 发布准备')
h3('功能说明')
body('整合前序所有阶段的内容，生成可直接发布到知乎的最终格式。')

h3('输入参数')
bullet('输入：灵感激发结果（自动读取）')
bullet('输入：结构化大纲（自动读取）')
bullet('输入：精加工内容（自动读取）')
bullet('输入：辩证分析（自动读取）')

h3('操作步骤')
bullet('第1步：切换到「📤 发布准备」Tab')
bullet('第2步：确认前序内容已自动填充（如未填充，手动复制粘贴）')
bullet('第3步：点击「📤 发布准备」按钮')
bullet('第4步：查看最终整合内容')
bullet('第5步：点击复制，进入知乎发布页面粘贴')
bullet('第6步：上传封面图，补充标签，完成发布')

h3('输出结果')
body('可直接发布的完整文章，包含标题、正文、标签建议，可直接粘贴到知乎编辑器。')
tip_box('发布前建议再通读一遍，手动替换你觉得生硬的部分，融入自己的真实经历会更容易通过审核。')
page_break()


# ══════════════════════════════════════════════════════════════
#  第四章
# ══════════════════════════════════════════════════════════════
h1('第四章  完整 Pipeline 工作流')

h2('4.1  6阶段完整流程')
body('一个完整的知乎内容创作周期，完整走完 6 个阶段的工作流如下：')

flow_steps = [
    ('阶段一\n灵感激发', '输入主题\n生成3个方案\n选定最合适方向', '5-10分钟'),
    ('阶段二\n结构化大纲', '扩展为详细\n分段结构', '3-5分钟'),
    ('阶段三\n精加工润色', '提升文字质量\n增强可读性', '3-5分钟'),
    ('阶段四\n辩证思考', '正反两面分析\n丰富文章深度', '3-5分钟'),
    ('阶段五\n视觉设计', '生成封面图\n生成内容插图', '2-5分钟'),
    ('阶段六\n发布准备', '整合所有内容\n生成最终发布稿', '2-3分钟'),
]

tbl = doc.add_table(rows=1 + len(flow_steps), cols=3)
tbl.style = 'Table Grid'
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

# 表头
for i, h in enumerate(['阶段', '核心操作', '预计时间']):
    cell = tbl.rows[0].cells[i]
    run = cell.paragraphs[0].add_run(h)
    run.bold = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_cell_bg(cell, '6B46C1')

for ri, (stage, ops, dur) in enumerate(flow_steps):
    row = tbl.rows[ri + 1]
    bg = 'F9FAFB' if ri % 2 == 0 else 'FFFFFF'
    for ci, text in enumerate([stage, ops, dur]):
        cell = row.cells[ci]
        run = cell.paragraphs[0].add_run(text)
        run.font.size = Pt(10)
        run.font.color.rgb = COLOR_DARK
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if ci == 0:
            run.bold = True
            run.font.color.rgb = COLOR_PURPLE
        set_cell_bg(cell, bg)
    row.height = Cm(1.2)

for col_i, w in enumerate([Cm(3.5), Cm(8), Cm(2.5)]):
    for row in tbl.rows:
        row.cells[col_i].width = w

doc.add_paragraph()

h2('4.2  各阶段结果查看')
body('每个阶段完成后，结果文件自动保存到以下位置：')
section_table(
    ['阶段', '保存路径'],
    [
        ['灵感激发', 'output/inspiration/'],
        ['结构化大纲', 'output/outline/'],
        ['精加工润色', 'output/polish/'],
        ['辩证思考', 'output/debate/'],
        ['视觉设计', 'output/visual/'],
        ['发布准备', 'output/publish/'],
    ],
    col_widths=[Cm(4), Cm(11)]
)

h2('4.3  单模块 vs 完整 Pipeline')
body('两种使用方式对比如下：')
section_table(
    ['对比项', '单模块使用', '完整 Pipeline'],
    [
        ['操作复杂度', '低，每次只用一个模块', '高，需依次完成6个阶段'],
        ['适合场景', '快速回答、补充素材', '深度长文、完整文章'],
        ['输出质量', '依赖个人后续整合', '系统整合，质量更稳定'],
        ['时间成本', '5-15分钟', '20-40分钟'],
    ],
    col_widths=[Cm(3.5), Cm(6), Cm(6)]
)
page_break()


# ══════════════════════════════════════════════════════════════
#  第五章
# ══════════════════════════════════════════════════════════════
h1('第五章  历史记录管理')

h2('5.1  文件存放位置')
body('所有生成的文件存放在项目根目录的 output 文件夹中，按阶段分类：')
code_block([
    'zhihu_engine/',
    '├── output/',
    '│   ├── inspiration/     # 灵感激发结果',
    '│   ├── outline/         # 结构化大纲',
    '│   ├── polish/          # 精加工润色',
    '│   ├── debate/          # 辩证思考',
    '│   ├── visual/          # 生成的图片',
    '│   └── publish/         # 最终发布稿',
    '│   └── history/         # 整合的历史文件',
    '└── ...',
])

h2('5.2  在界面查看历史')
body('点击界面底部的「📂 查看历史」按钮，可直接打开历史文件目录。')
bullet('在右侧面板会显示历史文件列表')
bullet('点击文件名可直接打开查看')
bullet('文件按生成时间自动命名，方便追溯')

h2('5.3  复制到知乎发布')
body('将内容发布到知乎的推荐操作步骤：')
numbered = ['在对应模块 Tab 右侧结果区，点击「复制」按钮', '打开知乎网站，进入创作中心', '新建回答或文章', '粘贴内容到编辑器', '上传封面图（从 output/visual/ 下载）', '填写标签（可参考发布准备 Tab 的标签建议）', '预览确认后点击发布']
for i, step in enumerate(numbered, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.5)
    r1 = p.add_run(f'{i}. ')
    r1.bold = True
    r1.font.size = Pt(10.5)
    r2 = p.add_run(step)
    r2.font.size = Pt(10.5)

tip_box('建议每次生成后立即发布，不要积累太多内容。内容新鲜度也是知乎推荐的重要因素。')
page_break()


# ══════════════════════════════════════════════════════════════
#  第六章
# ══════════════════════════════════════════════════════════════
h1('第六章  常见问题（FAQ）')

def faq(q, a):
    h3(q)
    body(a)

faq('Q1：点击按钮后界面一直显示「生成中」，怎么办？', '这是最常见的问题，通常有两个原因：\n① 网络问题导致请求超时。解决方法：检查 config.ini 中的 base_url 配置，或开启代理。\n② API 响应缓慢。解决方法：耐心等待 60 秒以上，如果超过 2 分钟仍无响应，重启程序。')
faq('Q2：内容生成后被知乎识别为 AI 创作怎么办？', '这是核心痛点，以下方法可有效降低 AI 特征：\n① 精加工阶段后，自己手动替换 30% 以上的句子\n② 在内容中融入真实的个人经历和感受\n③ 发布前用大白话重写开篇和结尾\n④ 分多次生成，每次少量内容，逐步组合\n⑤ 在知乎编辑器中再次调整段落长度和句式')
faq('Q3：生成的内容质量不高，不符合预期怎么办？', '尝试以下方法提升质量：\n① 在精加工阶段多迭代几次（重复点击按钮）\n② 调整 config.ini 中的 temperature 参数（0.7-0.9 效果较好）\n③ 提供更具体的主题描述，而非泛泛的话题\n④ 参考多个灵感方案，选择结构最完整的一个')
faq('Q4：提示「API 连接失败」怎么解决？', '排查步骤如下：\n① 确认 config.ini 中 api_key 填写正确，无多余空格\n② 确认 base_url 与你的 API 服务匹配\n③ 测试网络是否可达（浏览器打开 base_url）\n④ 如在国内，配置代理（设置 HTTP_PROXY 环境变量）\n⑤ 尝试更换 API 服务商（如从 OpenAI 换成 Claude 或国内模型）')
faq('Q5：如何生成知乎文章而非回答？', '在灵感激发 Tab 的「内容类型」字段中，选择「文章」而非默认的「回答」。后续所有阶段会自动适配文章格式。')
faq('Q6：图片生成失败或生成很慢怎么办？', '图片生成依赖图像生成 API（默认为即梦或文心一格）。如遇失败：\n① 确认 API Key 有额度余额\n② 检查网络是否稳定\n③ 可跳过图片阶段，后续手动上传封面图')
page_break()


# ══════════════════════════════════════════════════════════════
#  第七章
# ══════════════════════════════════════════════════════════════
h1('第七章  附录')

h2('A1  config.ini 完整参数说明')
section_table(
    ['参数名', '默认值', '说明'],
    [
        ['api_key', '(必填)', '你的 OpenAI 兼容 API Key'],
        ['base_url', '留空', 'API 端点，如使用代理地址'],
        ['model', 'gpt-4o-mini', '使用的模型，建议 gpt-4o-mini 性价比最高'],
        ['temperature', '0.8', '创造性参数，0.5-0.9 之间效果较好'],
        ['max_tokens', '2048', '单次生成最大 token 数，可根据需要调整'],
        ['api_timeout', '120', 'API 请求超时时间（秒）'],
    ],
    col_widths=[Cm(3.5), Cm(3.5), Cm(8)]
)

h2('A2  目录结构')
code_block([
    'zhihu_engine/',
    '├── web_app_v2.py       # Web 主程序（启动入口）',
    '├── config.ini          # API 配置文件',
    '├── requirements.txt    # Python 依赖清单',
    '├── 启动Web界面.bat      # Windows 快速启动脚本',
    '├── foundation/          # 核心架构层',
    '│   ├── config/          # 配置加载模块',
    '│   ├── planning/        # Stage 基类与上下文',
    '│   └── llm/             # LLM 调用封装',
    '├── stages/             # 6大业务阶段',
    '│   ├── inspiration/     # 灵感激发',
    '│   ├── outline/         # 结构化大纲',
    '│   ├── polish/         # 精加工润色',
    '│   ├── debate/         # 辩证思考',
    '│   ├── visual/         # 视觉设计',
    '│   └── publish/         # 发布准备',
    '├── knowledge/          # 7个知识库 Markdown 文件',
    '├── output/             # 生成内容输出目录',
    '│   ├── inspiration/',
    '│   ├── outline/',
    '│   ├── polish/',
    '│   ├── debate/',
    '│   ├── visual/',
    '│   ├── publish/',
    '│   └── history/',
    '└── .workbuddy/         # 工作记忆（系统文件）',
])

h2('A3  技术栈')
section_table(
    ['层级', '技术选型'],
    [
        ['前端界面', 'Gradio 6.0（Python Web 框架）'],
        ['LLM 调用', 'OpenAI Python SDK（兼容多种 API）'],
        ['知识库', 'Markdown 动态加载'],
        ['Pipeline 模式', '模板方法 + PDCA 循环'],
        ['编程语言', 'Python 3.9+'],
    ],
    col_widths=[Cm(4), Cm(11)]
)

h2('A4  推荐阅读')
bullet('知乎官方内容创作指南：https://www.zhihu.com/creator/guide')
bullet('OpenAI API 文档：https://platform.openai.com/docs')
bullet('Gradio 官方文档：https://gradio.app/docs/')
bullet('项目 GitHub（如适用）：查看项目根目录 README.md')

h2('A5  更新日志')
section_table(
    ['日期', '版本', '更新内容'],
    [
        ['2026-05-08', 'v1.0', '初始版本，6阶段 Pipeline + Web界面'],
        ['2026-04-29', 'v0.9', '新增 web_app_v2.py，6个独立Tab'],
        ['2026-04-28', 'v0.5', '核心 Pipeline 架构完成'],
    ],
    col_widths=[Cm(3), Cm(2), Cm(10)]
)

# ── 保存 ──────────────────────────────────────────────────────
out_path = '知乎灵感引擎_用户手册_v1.0.docx'
doc.save(out_path)
print(f'手册生成完成: {out_path}')
