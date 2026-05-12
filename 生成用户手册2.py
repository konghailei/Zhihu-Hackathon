# -*- coding: utf-8 -*-
"""Generate Zhihu Inspiration Engine User Manual .docx"""
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── Page setup: A4, 2.5cm margins ───────────────────────────────
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)
section.top_margin = Cm(2.5)
section.bottom_margin = Cm(2)

# ── Colors ─────────────────────────────────────────────────────────
PURPLE = RGBColor(0x66, 0x7E, 0xEA)
DARK   = RGBColor(0x33, 0x33, 0x33)
GRAY   = RGBColor(0x66, 0x66, 0x66)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
BLUE_LINK = RGBColor(0x0D, 0x47, 0xA1)
TIP_BG  = RGBColor(0x44, 0x48, 0x84)
WARN_BG = RGBColor(0x85, 0x64, 0x04)

# ── Helpers ────────────────────────────────────────────────────────
def set_run(run, name="Arial", size=11, bold=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color

def add_border_left(p, color="667EEA", sz=24, space=12):
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    left.set(qn('w:val'), 'single')
    left.set(qn('w:sz'), str(sz))
    left.set(qn('w:space'), str(space))
    left.set(qn('w:color'), color)
    pBdr.append(left)
    pPr.append(pBdr)

def h1(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(24)
    p.paragraph_format.space_after = Pt(6)
    add_border_left(p)
    run = p.add_run("  " + text)
    set_run(run, size=16, bold=True, color=PURPLE)

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run(run, size=13, bold=True, color=DARK)

def h3(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    set_run(run, size=11, bold=True, color=DARK)

def body(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run(run, size=11, color=DARK)

def bl(text):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run(text)
    set_run(run, size=11, color=DARK)

def code_line(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run(run, size=10, color=BLUE_LINK)

def tip(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'EEF2FF')
    pPr.append(shd)
    run = p.add_run("TIP: " + text)
    set_run(run, size=11, color=TIP_BG)

def warn(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'FFF8E1')
    pPr.append(shd)
    run = p.add_run("CAUTION: " + text)
    set_run(run, size=11, color=WARN_BG)

def cell_shading(cell, fill="667EEA"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)

def make_table(headers, rows_data, col_widths, alt_shade=True):
    rows_count = 1 + len(rows_data)
    tbl = doc.add_table(rows=rows_count, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl.style = 'Table Grid'
    # header row
    hr = tbl.rows[0]
    for i, h in enumerate(headers):
        c = hr.cells[i]
        c.width = col_widths[i]
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_run(run, size=10, bold=True, color=WHITE)
        cell_shading(c, "667EEA")
    # data rows
    for ri, row_data in enumerate(rows_data):
        row = tbl.rows[ri + 1]
        shade = alt_shade and (ri % 2 == 1)
        for ci, val in enumerate(row_data):
            c = row.cells[ci]
            c.width = col_widths[ci]
            p = c.paragraphs[0]
            run = p.add_run(str(val))
            set_run(run, size=10, color=DARK)
            if shade:
                cell_shading(c, "F5F7FA")
    doc.add_paragraph()

# ═══════════════════════════════════════════════════════════════════
#  Cover
# ═══════════════════════════════════════════════════════════════════
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(60)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Zhihu Inspiration Engine")
set_run(run, size=36, bold=True, color=PURPLE)

p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = p2.add_run("User Operation Manual")
set_run(run2, size=22, color=DARK)

p3 = doc.add_paragraph()
p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
run3 = p3.add_run("Web Interface - From Inspiration to Publishing")
set_run(run3, size=13, color=GRAY)

p4 = doc.add_paragraph()
p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
run4 = p4.add_run(" ")
p5 = doc.add_paragraph()
p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
run5 = p5.add_run("v2.0 - May 2026")
set_run(run5, size=11, color=GRAY)

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ═══════════════════════════════════════════════════════════════════
#  Table of Contents
# ═══════════════════════════════════════════════════════════════════
h1("Table of Contents")
body("1. Quick Start")
body("2. Interface Overview")
body("3. Single Module Guide")
body("4. Full Pipeline Workflow")
body("5. History Management")
body("6. FAQ")
body("7. Appendix")

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════
#  Chapter 1: Quick Start
# ═══════════════════════════════════════════════════════════════════
h1("1. Quick Start")

h2("1.1 System Requirements")
bl("OS: Windows 10/11")
bl("Python: 3.10 or above")
bl("Network: Must be able to access DeepSeek API (API Key required)")
bl("Browser: Chrome, Edge, or Firefox (Chrome/Edge recommended)")

h2("1.2 How to Launch")

h3("Method 1: Double-click startup script (recommended for beginners)")
bl("1. Navigate to: d:\\work\\2026\\workbuddy\\AI\\zhihu_agent\\zhihu_engine")
bl('2. Double-click: "LaunchWebInterface.bat"')
bl("3. Enter number 1 and press Enter to select the new v2 interface")
bl("4. Wait for browser to open automatically (http://localhost:7861)")

h3("Method 2: Command line launch")
body("Open PowerShell or Command Prompt, then run:")
code_line('cd "d:\\work\\2026\\workbuddy\\AI\\zhihu_agent\\zhihu_engine"')
code_line("python web_app_v2.py")

tip("If the browser does not open automatically, manually visit http://localhost:7861")

h2("1.3 Access Addresses")
make_table(
    ["Access Type", "Address"],
    [
        ["Local (Recommended)", "http://localhost:7861"],
        ["LAN (phone/other PC)", "http://<your-IP>:7861"],
    ],
    [Cm(5), Cm(9)]
)

# ═══════════════════════════════════════════════════════════════════
#  Chapter 2: Interface Overview
# ═══════════════════════════════════════════════════════════════════
doc.add_page_break()
h1("2. Interface Overview")

h2("2.1 Top Header Area")
body("After startup, the top of the page displays the title and subtitle, indicating the system is ready.")

h2("2.2 Module Tabs")
body("The main area contains 9 functional tabs, corresponding to different creation stages:")
make_table(
    ["Tab", "Function", "Est. Time"],
    [
        ["Full Pipeline", "Run all 6 modules in one click, from topic selection to publishing", "1-3 min"],
        ["Inspiration", "Generate trending topics, high-traffic titles, and creation angles", "30-60 sec"],
        ["Outline", "Build a clear, well-structured outline based on the topic", "30-60 sec"],
        ["Polishing", "Remove AI writing traces and improve language quality", "30-60 sec"],
        ["Debate", "Multi-perspective analysis of controversial topics", "30-60 sec"],
        ["Visual Aid", "Generate mind maps and flowcharts (Mermaid syntax)", "30-60 sec"],
        ["Publishing Prep", "Compliance check, tag suggestions, publishing strategy", "30-60 sec"],
        ["History", "View and load historical generation results", "Instant"],
        ["Guide", "Feature descriptions, recommended workflows, FAQ", "Instant"],
    ],
    [Cm(3.5), Cm(8), Cm(4.5)]
)
tip("Using one tab at a time is the most efficient. Use Full Pipeline only when you need to generate a complete piece from start to finish.")

# ═══════════════════════════════════════════════════════════════════
#  Chapter 3: Single Module Guide
# ═══════════════════════════════════════════════════════════════════
doc.add_page_break()
h1("3. Single Module Guide")
body("Single modules are the most frequently used in daily work. Each tab follows the same process: input parameters -> click button -> wait for result.")

h2("3.1 Universal Workflow")
bl("Step 1: Switch to the corresponding tab (e.g., Inspiration)")
bl("Step 2: Fill in the input fields (topic is required, content type can use default)")
bl('Step 3: Click the function button (e.g., "Generate Topics")')
bl("Step 4: Wait 30-60 seconds (the button will show loading state)")
bl("Step 5: Result displays automatically, no manual refresh needed")

warn("Do NOT click the button repeatedly during generation! Repeated clicks will interrupt the current task.")

h2("3.2 Detailed Module Descriptions")

h3("Inspiration")
body("Function: Based on the input topic, generate 5 high-traffic title ideas, analyze creation angles and trending topics.")
bl("Input: Creation topic (required, e.g., '35-year-old career crisis')")
bl("Input: Content type (Answer/Article/Thought, defaults to 'Answer')")
bl("Output: 5 high-traffic titles + traffic potential rating + creation angle analysis + trending topic analysis")
body("Best for: Not sure what to write, or want to batch get topic directions.")

h3("Outline")
body("Function: Based on topic and original content, build a logical, clear, Zhihu-style outline.")
bl("Input: Topic (required)")
bl("Input: Original content (optional - paste if available, AI will auto-generate if not)")
bl("Input: Content type")
bl("Output: Multi-level structured outline including introduction/body/conclusion framework")
body("Best for: Have ideas but lack structure, or need to reorganize existing content.")

h3("Polishing")
body("Function: Polish raw content, remove AI writing traces, improve naturalness and emotional resonance.")
bl("Input: Topic (required)")
bl("Input: Original content (required - paste the content to be polished)")
bl("Input: Content type")
bl("Output: Polished complete content with more natural language and smoother paragraphs")
body("Best for: AI-generated content feels too mechanical, or your own content needs quality improvement.")

h3("Debate")
body("Function: Provide pros/cons perspective analysis on controversial topics to help create in-depth content.")
bl("Input: Controversial topic (required, e.g., 'Is 996 work schedule justified?')")
bl("Input: Content type")
bl("Output: Supporting viewpoint + opposing viewpoint + analysis summary")
body("Best for: Topics with controversy that need multiple perspectives to add depth.")

h3("Visual Aid")
body("Function: Generate Mermaid syntax visualization (mind maps, flowcharts, cause-effect diagrams).")
bl("Input: Topic (required)")
bl("Input: Outline content (optional - more precise if provided)")
bl("Input: Content type")
bl("Output: Mermaid code block, can be directly pasted into Zhihu editor for rendering")
body("Best for: Need illustrations, or want to visually present content structure.")

h3("Publishing Prep")
body("Function: Compliance self-check on complete content, plus publishing strategy suggestions.")
bl("Input: Topic (required)")
bl("Input: Complete content (optional - more targeted if provided)")
bl("Input: Content type")
bl("Output: Sensitive word alerts + tag suggestions + best posting time + engagement tips")
body("Best for: Final optimization before officially publishing completed content.")

# ═══════════════════════════════════════════════════════════════════
#  Chapter 4: Full Pipeline
# ═══════════════════════════════════════════════════════════════════
doc.add_page_break()
h1("4. Full Pipeline Workflow")
body("Full Pipeline runs all 6 modules with one click, suitable for generating complete content from scratch.")

h2("4.1 Steps")
bl('Step 1: Switch to the "Full Pipeline" tab')
bl('Step 2: Enter creation topic (e.g., "How to break through the programmer 35-year-old crisis")')
bl("Step 3: Select content type (Answer/Article/Thought)")
bl('Step 4: Click the "Start Full Pipeline" button')
bl("Step 5: Observe real-time progress updates in the status bar (6 modules run sequentially)")
bl("Step 6: Results automatically appear in corresponding tabs as each stage completes")

h2("4.2 Progress Indication")
body("The status bar displays the currently running module, for example:")
bl("Progress: 1/6 | Generating inspiration...")
bl("Progress: 2/6 | Building outline...")
bl("Progress: 3/6 | Polishing content...")
bl("Progress: 4/6 | Analyzing perspectives...")
bl("Progress: 5/6 | Generating chart...")
bl("Progress: 6/6 | Preparing to publish...")
bl("All complete!")

h2("4.3 Viewing Results")
body("When complete or in progress, switch to the sub-tabs below to view results:")
bl("Inspiration: Topic options")
bl("Outline: Outline structure")
bl("Polishing: Polished main text")
bl("Debate: Pro/con viewpoints")
bl("Chart: Mermaid chart code")
bl("Publishing Prep: Compliance check and strategy")

warn("Full pipeline takes about 1-3 minutes (depending on API response speed). Please be patient and do not close the page.")

# ═══════════════════════════════════════════════════════════════════
#  Chapter 5: History Management
# ═══════════════════════════════════════════════════════════════════
doc.add_page_break()
h1("5. History Management")

h2("5.1 File Storage Location")
body("All generated files are saved in the workspace/outputs/ folder:")
code_line("d:\\work\\2026\\workbuddy\\AI\\zhihu_agent\\zhihu_engine\\workspace\\outputs\\")
body("File naming: Auto-named by generation time.")
bl("inspiration_result.md - Inspiration result")
bl("outline_result.md - Outline result")
bl("polish_result.md - Polishing result")
bl("visual_result.md - Visualization result")
bl("publish_result.md - Publishing preparation result")

h2("5.2 Viewing History in the Interface")
bl('Step 1: Switch to the "History" tab')
bl('Step 2: Click "Refresh List" to load the latest files')
bl("Step 3: Select a file from the dropdown menu")
bl('Step 4: Click "Load File" to view content on the right')

h2("5.3 Copying Content to Zhihu")
body("Select the desired content in the interface, copy it (Ctrl+A, Ctrl+C), then paste into the Zhihu editor.")

tip("Mermaid chart code should be pasted as a code block in the Zhihu editor for automatic rendering. Other content can be pasted as plain text.")

# ═══════════════════════════════════════════════════════════════════
#  Chapter 6: FAQ
# ═══════════════════════════════════════════════════════════════════
doc.add_page_break()
h1("6. FAQ")

h2("Q1: Button shows 'Generating...' but never completes. What should I do?")
body("Please check the terminal (command prompt window) for error messages. Common causes:")
bl("API Key misconfigured - Check api_key in config.ini")
bl("Network cannot reach DeepSeek API - Verify network connection")
bl("Content too long causing timeout - Reduce input or shorten generation task")

h2("Q2: Generated result is empty or very short?")
bl("API response may be abnormal - try regenerating once")
bl("Input too brief for AI to elaborate - add more background info and retry")
bl("Check terminal logs to confirm specific error details")

h2("Q3: Mermaid chart does not render?")
body("Zhihu editor supports Mermaid syntax. If it does not render:")
bl("Switch to Markdown mode in Zhihu editor before pasting the code block")
bl("Or preview in Typora/VSCode Preview and take a screenshot")

h2("Q4: How to modify API configuration?")
body("Edit config.ini in the project root directory:")
code_line("d:\\work\\2026\\workbuddy\\AI\\zhihu_agent\\zhihu_engine\\config.ini")
body("Modify the three items in the [api] section, then restart the program.")

h2("Q5: Interface does not open (port already in use)?")
body("If http://localhost:7861 is inaccessible, the port is in use.")
body("Modify the server_port parameter at the end of web_app_v2.py (e.g., change to 7862), then restart.")

h2("Q6: Generated content flagged as AI-generated by platform?")
body('Use the "Polishing" module to refine the generated content, which effectively reduces AI characteristics.')
body("Best results come from adding your personal experiences and authentic insights on top of AI-generated content.")

# ═══════════════════════════════════════════════════════════════════
#  Chapter 7: Appendix
# ═══════════════════════════════════════════════════════════════════
doc.add_page_break()
h1("7. Appendix")

h2("7.1 config.ini Configuration")
make_table(
    ["Config Item", "Description"],
    [
        ["api_key", "DeepSeek API key (obtain from platform.deepseek.com)"],
        ["base_url", "API endpoint, default: https://api.deepseek.com/v1"],
        ["model", "Model name, default: deepseek-chat"],
        ["publish = 0", "Publishing module disabled by default (change to 1 to enable)"],
    ],
    [Cm(4), Cm(12)]
)

h2("7.2 Workspace Directory Structure")
p = doc.add_paragraph()
p.paragraph_format.left_indent = Cm(0.8)
p.paragraph_format.space_before = Pt(4)
run = p.add_run("workspace/")
set_run(run, size=10, bold=True, color=BLUE_LINK)
for path, desc in [
    ("  outputs/", "Generated result files (.md format)"),
    ("  logs/", "Runtime logs and error records"),
    ("    conversations/", "LLM conversation logs (for debugging)"),
    ("    errors/", "Error logs"),
    ("  zhihu_data/", "Zhihu-related knowledge data"),
]:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.2)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    r1 = p.add_run(path)
    set_run(r1, size=10, bold=True, color=BLUE_LINK)
    r2 = p.add_run("  " + desc)
    set_run(r2, size=9, color=GRAY)

h2("7.3 Tech Stack")
bl("Frontend: Gradio 6.13.0 (Web Interface)")
bl("LLM: DeepSeek API (OpenAI-compatible interface)")
bl("Language: Python 3.13")
bl("Architecture: Template Method (StageRunner) + PDCA Loop")

# Footer
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(30)
run = p.add_run("-- Zhihu Inspiration Engine - User Operation Manual - END --")
set_run(run, size=10, color=GRAY)

# ── Save ──────────────────────────────────────────────────────────
out_path = "ZhihuEngine_User_Manual.docx"
doc.save(out_path)
print("SUCCESS: Manual saved to " + out_path)
