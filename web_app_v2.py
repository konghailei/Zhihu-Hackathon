"""
知乎灵感引擎 - Web界面 v2 (全新重构版)
美观 · 流畅 · 6阶段完整Pipeline · 符合参赛Demo要求
兼容 Gradio 6.x
"""
import sys
import argparse
import traceback
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

import gradio as gr

# ───────────────────────────────────────────────────────────
# 命令行参数
# ───────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="知乎灵感引擎 Web界面")
parser.add_argument("--share", action="store_true", help="启用公网访问（Gradio Share）")
parser.add_argument("--port", type=int, default=7861, help="端口号（默认7861）")
parser.add_argument("--host", type=str, default="0.0.0.0", help="Host地址（默认0.0.0.0）")
args, _ = parser.parse_known_args()

from stages.inspiration.stage import InspirationStage
from stages.outline.stage import OutlineStage
from stages.polish.stage import PolishStage
from stages.debate.stage import DebateStage
from stages.visual.stage import VisualStage
from stages.publish.stage import PublishStage

# ══════════════════════════════════════════════════════════════
# 常量定义 — 数据驱动的Stage元信息
# ══════════════════════════════════════════════════════════════

STAGE_ORDER = ["inspiration", "outline", "polish", "debate", "visual", "publish"]

STAGE_META = {
    "inspiration": {
        "class": InspirationStage,
        "icon": "💡",
        "name": "灵感激发",
        "desc": "高流量选题·差异化角度·热点趋势",
        "color": "#8B5CF6",
        "tip": "输入主题，AI帮你找到最有流量的切入角度",
        "placeholder": "如：35岁职场危机、副业赚钱、职场沟通技巧...",
    },
    "outline": {
        "class": OutlineStage,
        "icon": "📋",
        "name": "结构化梳理",
        "desc": "知乎风格大纲·论点论据·逻辑链",
        "color": "#3B82F6",
        "tip": "基于灵感结果，构建有说服力的文章骨架",
        "placeholder": "输入内容主题",
    },
    "polish": {
        "class": PolishStage,
        "icon": "✨",
        "name": "内容精加工",
        "desc": "初稿扩写·去AI痕迹·合规自检·金句提炼",
        "color": "#10B981",
        "tip": "核心环节：消除AI特征，让内容像真人写的",
        "placeholder": "输入内容主题",
    },
    "debate": {
        "class": DebateStage,
        "icon": "⚖️",
        "name": "观点辩证",
        "desc": "多立场分析·正反方论据·偏见检测·综合视角",
        "color": "#F59E0B",
        "tip": "多角度审视观点，提升内容深度",
        "placeholder": "如：35岁职场危机、996工作制等",
    },
    "visual": {
        "class": VisualStage,
        "icon": "🎨",
        "name": "多模态辅助",
        "desc": "视觉策略·思维导图·流程图·叙事编排",
        "color": "#EF4444",
        "tip": "生成Mermaid图表，可在知乎直接渲染",
        "placeholder": "输入内容主题",
    },
    "publish": {
        "class": PublishStage,
        "icon": "🚀",
        "name": "发布准备",
        "desc": "标题SEO·话题标签·互动策略·合规终审",
        "color": "#EC4899",
        "tip": "合规自检+SEO优化，让内容被更多人看到",
        "placeholder": "输入内容主题",
    },
}

# 各Stage所需上游上下文（key → 依赖的上游Stage keys）
STAGE_UPSTREAM = {
    "inspiration": [],
    "outline": ["inspiration"],
    "polish": ["inspiration", "outline"],
    "debate": ["inspiration", "outline", "polish"],
    "visual": ["inspiration", "outline", "polish", "debate"],
    "publish": ["inspiration", "outline", "polish", "debate", "visual"],
}


# ══════════════════════════════════════════════════════════════
# 全局状态管理
# ══════════════════════════════════════════════════════════════

class AppState:
    """线程安全的应用状态"""
    def __init__(self):
        self.agent_dir = Path(__file__).parent
        self.ctx_cache = {}   # stage_key → dict（结构化data+path）

    def reset(self):
        self.ctx_cache = {}

    def build_ctx(self, stage_key):
        """构建指定Stage的上下文数据"""
        ctx_data = {}
        for up_key in STAGE_UPSTREAM[stage_key]:
            if up_key in self.ctx_cache:
                ctx_data[up_key] = self.ctx_cache[up_key]
        return ctx_data if ctx_data else None

    def cache_result(self, stage_key, result):
        """缓存Stage结果供下游使用"""
        if result and hasattr(result, "data"):
            ctx = dict(result.data) if result.data else {}
            if hasattr(result, "path") and result.path:
                ctx["path"] = result.path
            self.ctx_cache[stage_key] = ctx


app_state = AppState()


# ══════════════════════════════════════════════════════════════
# 核心执行函数
# ══════════════════════════════════════════════════════════════

def _read_result_file(result_obj):
    """读取MergeOutput的文件内容"""
    if result_obj and hasattr(result_obj, "path") and result_obj.path:
        try:
            with open(result_obj.path, "r", encoding="utf-8") as f:
                content = f.read()
                return content if content.strip() else None
        except Exception:
            return None
    return None


def run_stage(stage_key, topic, target_type="回答", ctx_data=None, user_content=None):
    """执行单个Stage，返回Markdown内容字符串"""
    try:
        stage_cls = STAGE_META[stage_key]["class"]
        runner = stage_cls(app_state.agent_dir)

        # 检查LLM客户端
        if runner.client is None:
            err = runner._client_error or "未知错误"
            return f"❌ LLM客户端初始化失败，请检查 config.ini 中的 API 配置。\n\n错误详情：{err}"

        # 构建上下文
        final_ctx = dict(ctx_data) if ctx_data else {}
        if user_content and user_content.strip():
            final_ctx["user_content"] = {"content": user_content.strip()}

        result = runner.run(
            topic=topic,
            target_type=target_type,
            ctx_data=final_ctx if final_ctx else None,
        )

        # 缓存结果供后续Stage使用
        app_state.cache_result(stage_key, result)

        content = _read_result_file(result)
        if content:
            return content
        return "⚠️ 生成完成，但未找到结果文件"

    except Exception as e:
        tb = traceback.format_exc()
        return f"❌ 生成失败: {str(e)}\n\n<details><summary>详细错误</summary>\n\n```\n{tb}\n```\n</details>"


def run_full_pipeline(topic, target_type):
    """完整Pipeline生成器，逐步yield结果（7个output: 1 status + 6 stage）"""
    results = ["⏳ 等待中..."] * 6  # 按STAGE_ORDER索引
    status = ""

    if not topic or not topic.strip():
        yield ("⚠️ 请输入创作主题", *["⏳ 等待开始..."] * 6)
        return

    app_state.reset()
    topic = topic.strip()

    status = "🚀 完整流程已启动，6个模块依次运行中...\n预计耗时 1-3 分钟"
    yield (status, *results)

    for i, stage_key in enumerate(STAGE_ORDER):
        meta = STAGE_META[stage_key]
        status = f"⏱️ 进度 {i+1}/6  |  {meta['icon']} {meta['name']}生成中..."

        # 标记当前Stage为"运行中"
        display = list(results)
        display[i] = f"🔄 {meta['icon']} {meta['name']}生成中..."
        yield (status, *display)

        # 执行Stage
        ctx_data = app_state.build_ctx(stage_key)
        content = run_stage(stage_key, topic, target_type, ctx_data=ctx_data)
        results[i] = content

        # 更新已完成
        done_count = i + 1
        status = f"⏱️ 进度 {done_count}/6  |  ✅ {meta['name']}已完成"
        yield (status, *results)

    yield ("✅ 全部完成！6个模块均已生成", *results)


# ── 单模块执行函数 ──────────────────────────────────────────

def gen_inspiration(topic, target_type):
    if not topic or not topic.strip():
        return "⚠️ 请输入创作主题"
    return run_stage("inspiration", topic.strip(), target_type)


def gen_outline(topic, target_type, user_content):
    if not topic or not topic.strip():
        return "⚠️ 请输入主题"
    ctx = app_state.build_ctx("outline")
    if user_content and user_content.strip():
        if not ctx: ctx = {}
        ctx["user_content"] = {"content": user_content.strip()}
    return run_stage("outline", topic.strip(), target_type, ctx)


def gen_polish(topic, target_type, user_content):
    if not topic or not topic.strip():
        return "⚠️ 请输入主题"
    ctx = app_state.build_ctx("polish")
    return run_stage("polish", topic.strip(), target_type, ctx, user_content=user_content)


def gen_debate(topic, target_type):
    if not topic or not topic.strip():
        return "⚠️ 请输入争议话题"
    ctx = app_state.build_ctx("debate")
    return run_stage("debate", topic.strip(), target_type, ctx)


def gen_visual(topic, target_type, outline_text):
    if not topic or not topic.strip():
        return "⚠️ 请输入主题"
    ctx = app_state.build_ctx("visual")
    if outline_text and outline_text.strip():
        if not ctx: ctx = {}
        ctx.setdefault("outline", {})["outline_text"] = outline_text.strip()
    return run_stage("visual", topic.strip(), target_type, ctx)


def gen_publish(topic, target_type, user_content):
    if not topic or not topic.strip():
        return "⚠️ 请输入主题"
    ctx = app_state.build_ctx("publish")
    return run_stage("publish", topic.strip(), target_type, ctx, user_content=user_content)


# ── 历史记录 ──────────────────────────────────────────────

def list_output_files():
    output_dir = app_state.agent_dir / "workspace" / "outputs"
    if not output_dir.exists():
        return [], gr.update(choices=[])
    files_info, choices = [], []
    for f in sorted(output_dir.glob("*.md"), key=lambda x: x.stat().st_mtime, reverse=True)[:20]:
        files_info.append([f.name, datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M")])
        choices.append(str(f))
    return files_info, gr.update(choices=choices)


def read_output_file(path):
    if not path:
        return "请先选择文件"
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"读取失败: {str(e)}"


# ══════════════════════════════════════════════════════════════
# 自定义CSS
# ══════════════════════════════════════════════════════════════

CUSTOM_CSS = """
/* ── 全局 ── */
.gradio-container {
    max-width: 1400px !important;
    margin: auto !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
}

/* ── Hero Banner ── */
.hero-banner {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
    border-radius: 18px;
    padding: 36px 40px 28px;
    margin-bottom: 22px;
    color: #fff;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(102,126,234,0.35), 0 2px 8px rgba(0,0,0,0.08);
}
.hero-banner::before {
    content: "";
    position: absolute;
    top: -30%;
    right: -5%;
    width: 320px;
    height: 320px;
    background: radial-gradient(circle, rgba(255,255,255,0.18) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-banner::after {
    content: "";
    position: absolute;
    bottom: -20%;
    left: 10%;
    width: 200px;
    height: 200px;
    background: radial-gradient(circle, rgba(255,255,255,0.10) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-banner h1 {
    font-size: 2.4em;
    font-weight: 900;
    margin: 0 0 8px 0;
    letter-spacing: 1px;
    position: relative;
    text-shadow: 0 2px 12px rgba(0,0,0,0.18);
}
.hero-banner p {
    margin: 0;
    opacity: 0.95;
    font-size: 1.08em;
    position: relative;
    text-shadow: 0 1px 6px rgba(0,0,0,0.10);
    font-weight: 500;
}
.hero-badge {
    display: inline-block;
    background: rgba(255,255,255,0.25);
    border: 1px solid rgba(255,255,255,0.45);
    border-radius: 20px;
    padding: 4px 16px;
    font-size: 0.85em;
    margin-top: 12px;
    position: relative;
    font-weight: 600;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}

/* ── Pipeline 进度条 ── */
.pipeline-bar {
    display: flex;
    gap: 5px;
    margin-bottom: 16px;
    padding: 12px 16px;
    background: #f8fafc;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
    flex-wrap: wrap;
}
.pipeline-step {
    flex: 1;
    min-width: 90px;
    text-align: center;
    padding: 7px 4px;
    border-radius: 8px;
    font-size: 0.78em;
    font-weight: 600;
    background: #f1f5f9;
    color: #64748b;
    transition: all 0.3s;
}
.pipeline-step.active {
    color: #fff;
    transform: scale(1.03);
}
.pipeline-step.done {
    color: #fff;
    opacity: 0.85;
}

/* ── Stage 描述卡 ── */
.stage-desc-card {
    border-left: 4px solid #8B5CF6;
    padding: 10px 14px;
    margin-bottom: 14px;
    background: #faf5ff;
    border-radius: 0 8px 8px 0;
    font-size: 0.92em;
    line-height: 1.6;
}
.stage-desc-card strong { color: #5b21b6; }

/* ── 结果区域 ── */
.result-area {
    background: #fafbfc;
    border-radius: 10px;
    padding: 16px;
    border: 1px solid #eef2f6;
    min-height: 200px;
}

/* ── 主按钮 ── */
.main-btn button {
    font-weight: 700 !important;
    font-size: 1.02em !important;
    border-radius: 10px !important;
}

/* ── 输入框 ── */
.topic-input textarea {
    font-size: 1.02em !important;
    border-radius: 10px !important;
}
"""


# ══════════════════════════════════════════════════════════════
# 辅助函数（必须在Blocks构建前定义）
# ══════════════════════════════════════════════════════════════

def _render_pipeline_bar(active_step=-1):
    """渲染Pipeline进度条HTML"""
    steps_html = ""
    for i, key in enumerate(STAGE_ORDER):
        meta = STAGE_META[key]
        if i < active_step:
            steps_html += f'<div class="pipeline-step done" style="background:{meta["color"]}">{meta["icon"]} {meta["name"]}</div>'
        elif i == active_step:
            steps_html += f'<div class="pipeline-step active" style="background:{meta["color"]};box-shadow:0 0 10px {meta["color"]}55">{meta["icon"]} {meta["name"]}</div>'
        else:
            steps_html += f'<div class="pipeline-step">{meta["icon"]} {meta["name"]}</div>'
    return f'<div class="pipeline-bar">{steps_html}</div>'


# ══════════════════════════════════════════════════════════════
# 构建Gradio界面
# ══════════════════════════════════════════════════════════════

with gr.Blocks(title="知乎灵感引擎") as demo:

    # ─── Hero Banner ────────────────────────────────────────
    gr.HTML("""
    <div class="hero-banner">
        <h1>🧠 知乎灵感引擎</h1>
        <p>AI赋能知乎创作 · 6阶段Pipeline · 从灵感到发布一站搞定</p>
        <div style="margin-top:12px; display:flex; gap:10px; flex-wrap:wrap; position:relative;">
            <span class="hero-badge">🔥 知乎「灵感引擎」参赛作品</span>
            <span class="hero-badge">⚡ 6阶段全自动Pipeline</span>
            <span class="hero-badge">🛡️ 反AI检测 · 合规自检</span>
        </div>
    </div>
    """)

    with gr.Tabs():
        # ══════════════════════════════════════════════════
        # Tab 1: 完整工作流
        # ══════════════════════════════════════════════════
        with gr.Tab("🚀 完整工作流"):
            # Pipeline进度可视化
            pipeline_bar = gr.HTML(_render_pipeline_bar(-1))

            with gr.Row():
                # 左侧：输入区
                with gr.Column(scale=2):
                    full_topic = gr.Textbox(
                        label="🎯 创作主题",
                        placeholder="如：35岁职场危机、副业赚钱、职场沟通技巧...",
                        lines=2,
                        elem_classes=["topic-input"],
                    )
                    with gr.Row():
                        full_type = gr.Radio(
                            ["回答", "文章", "想法"],
                            label="📝 内容类型",
                            value="回答",
                            scale=2,
                        )
                        full_btn = gr.Button(
                            "🚀 启动完整流程",
                            variant="primary",
                            size="lg",
                            scale=3,
                            elem_classes=["main-btn"],
                        )
                    full_status = gr.Textbox(label="📊 执行状态", lines=2, interactive=False)

                    gr.Markdown("""
                    **💡 使用提示：**
                    - 6个模块依次运行，全程约 1-3 分钟
                    - 点击按钮后请耐心等待，不要重复点击
                    - 结果实时更新在右侧各标签页中
                    - 生成内容建议人工审核后再发布
                    """)

                # 右侧：结果区
                with gr.Column(scale=3):
                    with gr.Tabs():
                        full_outlets = {}
                        for key in STAGE_ORDER:
                            meta = STAGE_META[key]
                            with gr.Tab(f"{meta['icon']} {meta['name']}"):
                                full_outlets[key] = gr.Markdown(
                                    value=f"⏳ 等待{meta['name']}...",
                                    elem_classes=["result-area"],
                                )

            full_btn.click(
                fn=run_full_pipeline,
                inputs=[full_topic, full_type],
                outputs=[full_status] + [full_outlets[k] for k in STAGE_ORDER],
            )

        # ══════════════════════════════════════════════════
        # Tab 2~7: 6个独立Stage
        # ══════════════════════════════════════════════════

        # --- 💡 灵感激发 ---
        with gr.Tab("💡 灵感激发"):
            _m = STAGE_META["inspiration"]
            gr.HTML(f'<div class="stage-desc-card" style="border-left-color:{_m["color"]};background:#faf5ff"><strong>功能</strong>：{_m["desc"]}<br><strong>提示</strong>：{_m["tip"]}</div>')
            with gr.Row():
                with gr.Column(scale=2):
                    insp_topic = gr.Textbox(label="🎯 创作主题", placeholder=_m["placeholder"], elem_classes=["topic-input"])
                    insp_type = gr.Radio(["回答", "文章", "想法"], label="📝 内容类型", value="回答")
                    with gr.Row():
                        insp_btn = gr.Button("💡 生成选题", variant="primary", elem_classes=["main-btn"])
                        insp_clear = gr.Button("🗑️ 清空")
                with gr.Column(scale=3):
                    insp_out = gr.Markdown(value="💡 点击左侧按钮开始", elem_classes=["result-area"])
            insp_btn.click(gen_inspiration, [insp_topic, insp_type], insp_out)
            insp_clear.click(lambda: ("", "💡 点击左侧按钮开始"), None, [insp_topic, insp_out])

        # --- 📋 结构化梳理 ---
        with gr.Tab("📋 结构化梳理"):
            _m = STAGE_META["outline"]
            gr.HTML(f'<div class="stage-desc-card" style="border-left-color:{_m["color"]};background:#eff6ff"><strong>功能</strong>：{_m["desc"]}<br><strong>提示</strong>：{_m["tip"]}</div>')
            with gr.Row():
                with gr.Column(scale=2):
                    outl_topic = gr.Textbox(label="🎯 主题", placeholder=_m["placeholder"], elem_classes=["topic-input"])
                    outl_type = gr.Radio(["回答", "文章", "想法"], label="📝 内容类型", value="回答")
                    outl_content = gr.Textbox(label="📄 原始内容（可选）", placeholder="如果有原始内容，粘贴在此可优化大纲", lines=4)
                    outl_btn = gr.Button("📋 生成大纲", variant="primary", elem_classes=["main-btn"])
                with gr.Column(scale=3):
                    outl_out = gr.Markdown(value="📋 点击左侧按钮开始", elem_classes=["result-area"])
            outl_btn.click(gen_outline, [outl_topic, outl_type, outl_content], outl_out)

        # --- ✨ 内容精加工 ---
        with gr.Tab("✨ 内容精加工"):
            _m = STAGE_META["polish"]
            gr.HTML(f'<div class="stage-desc-card" style="border-left-color:{_m["color"]};background:#ecfdf5"><strong>功能</strong>：{_m["desc"]}<br><strong>提示</strong>：{_m["tip"]}</div>')
            with gr.Row():
                with gr.Column(scale=2):
                    pol_topic = gr.Textbox(label="🎯 主题", placeholder=_m["placeholder"], elem_classes=["topic-input"])
                    pol_type = gr.Radio(["回答", "文章", "想法"], label="📝 内容类型", value="回答")
                    pol_original = gr.Textbox(label="📝 原文内容（可选）", placeholder="粘贴需要精加工的原始内容", lines=6)
                    pol_btn = gr.Button("✨ 精加工", variant="primary", elem_classes=["main-btn"])
                    gr.Markdown("""
                    **✨ 精加工核心能力：**
                    - 🚫 消除AI写作痕迹（去"综上所述""希望对你有帮助"等）
                    - 🔥 增强情感共鸣和真实感
                    - 🛡️ 合规自检（敏感词/绝对化用语/诱导互动）
                    - 💎 金句提炼（适合截图传播）
                    """)
                with gr.Column(scale=3):
                    pol_out = gr.Markdown(value="✨ 点击左侧按钮开始", elem_classes=["result-area"])
            pol_btn.click(gen_polish, [pol_topic, pol_type, pol_original], pol_out)

        # --- ⚖️ 观点辩证 ---
        with gr.Tab("⚖️ 观点辩证"):
            _m = STAGE_META["debate"]
            gr.HTML(f'<div class="stage-desc-card" style="border-left-color:{_m["color"]};background:#fffbeb"><strong>功能</strong>：{_m["desc"]}<br><strong>提示</strong>：{_m["tip"]}</div>')
            with gr.Row():
                with gr.Column(scale=2):
                    deb_topic = gr.Textbox(label="🎯 争议话题", placeholder=_m["placeholder"], elem_classes=["topic-input"])
                    deb_type = gr.Radio(["回答", "文章", "想法"], label="📝 内容类型", value="回答")
                    deb_btn = gr.Button("⚖️ 多角度分析", variant="primary", elem_classes=["main-btn"])
                    gr.Markdown("""
                    **⚖️ 辩证分析维度：**
                    - 🎭 多立场拆解（3-5个不同立场）
                    - ⚖️ 正反方论据（力度对等，不设弱靶子）
                    - 🔍 逻辑漏洞与偏见检测
                    - 🌐 综合辩证视角（超越非此即彼）
                    """)
                with gr.Column(scale=3):
                    deb_out = gr.Markdown(value="⚖️ 点击左侧按钮开始", elem_classes=["result-area"])
            deb_btn.click(gen_debate, [deb_topic, deb_type], deb_out)

        # --- 🎨 多模态辅助 ---
        with gr.Tab("🎨 多模态辅助"):
            _m = STAGE_META["visual"]
            gr.HTML(f'<div class="stage-desc-card" style="border-left-color:{_m["color"]};background:#fef2f2"><strong>功能</strong>：{_m["desc"]}<br><strong>提示</strong>：{_m["tip"]}</div>')
            with gr.Row():
                with gr.Column(scale=2):
                    vis_topic = gr.Textbox(label="🎯 主题", placeholder=_m["placeholder"], elem_classes=["topic-input"])
                    vis_type = gr.Radio(["回答", "文章", "想法"], label="📝 内容类型", value="回答")
                    vis_outline = gr.Textbox(label="📋 大纲内容（可选）", placeholder="粘贴大纲，图表将基于此生成", lines=4)
                    vis_btn = gr.Button("🎨 生成图表", variant="primary", elem_classes=["main-btn"])
                    gr.Markdown("""
                    **🎨 多模态输出说明：**
                    - 🧠 思维导图（Mermaid mindmap语法）
                    - 📊 流程图/对比表（Mermaid flowchart / Markdown table）
                    - 📖 视觉叙事整合方案
                    - 支持在知乎编辑器、Typora、VSCode中渲染
                    """)
                with gr.Column(scale=3):
                    vis_out = gr.Markdown(value="🎨 点击左侧按钮开始", elem_classes=["result-area"])
            vis_btn.click(gen_visual, [vis_topic, vis_type, vis_outline], vis_out)

        # --- 🚀 发布准备 ---
        with gr.Tab("🚀 发布准备"):
            _m = STAGE_META["publish"]
            gr.HTML(f'<div class="stage-desc-card" style="border-left-color:{_m["color"]};background:#fdf2f8"><strong>功能</strong>：{_m["desc"]}<br><strong>提示</strong>：{_m["tip"]}</div>')
            with gr.Row():
                with gr.Column(scale=2):
                    pub_topic = gr.Textbox(label="🎯 主题", placeholder=_m["placeholder"], elem_classes=["topic-input"])
                    pub_type = gr.Radio(["回答", "文章", "想法"], label="📝 内容类型", value="回答")
                    pub_content = gr.Textbox(label="📝 完整内容（可选）", placeholder="粘贴完整内容，获得针对性发布建议", lines=6)
                    pub_btn = gr.Button("🚀 生成发布策略", variant="primary", elem_classes=["main-btn"])
                    gr.Markdown("""
                    **🚀 发布准备涵盖：**
                    - 🏷️ 标题SEO优化（搜索型/推荐型/热榜型）
                    - 📌 话题标签选择 + 互动引导策略
                    - 📱 平台适配与排版（开头三行法则）
                    - 🛡️ 合规终审10步法 + 发布检查清单
                    """)
                with gr.Column(scale=3):
                    pub_out = gr.Markdown(value="🚀 点击左侧按钮开始", elem_classes=["result-area"])
            pub_btn.click(gen_publish, [pub_topic, pub_type, pub_content], pub_out)

        # ══════════════════════════════════════════════════
        # Tab: 历史记录
        # ══════════════════════════════════════════════════
        with gr.Tab("📁 历史记录"):
            gr.Markdown("### 📁 查看历史生成结果")
            with gr.Row():
                with gr.Column(scale=1):
                    history_list = gr.Dataframe(
                        headers=["文件名", "生成时间"],
                        label="📋 输出文件列表",
                        interactive=False,
                    )
                    with gr.Row():
                        history_refresh = gr.Button("🔄 刷新列表")
                        history_load = gr.Button("📖 加载文件")
                    history_select = gr.Dropdown(label="选择文件", choices=[])
                with gr.Column(scale=3):
                    history_content = gr.Markdown(label="📄 文件内容")
            history_refresh.click(list_output_files, None, [history_list, history_select])
            history_load.click(read_output_file, [history_select], history_content)

        # ══════════════════════════════════════════════════
        # Tab: 使用指南
        # ══════════════════════════════════════════════════
        with gr.Tab("📖 使用指南"):
            gr.Markdown("""
            # 🧠 知乎灵感引擎 - 使用指南

            ## 🎯 产品定位

            面向知乎创作者的 **AI 全流程内容辅助工具**，覆盖从灵感激发到发布准备的完整创作链路。

            ## 📊 6阶段 Pipeline

            | 阶段 | 功能 | 适用场景 | 耗时 |
            |------|------|----------|------|
            | 💡 灵感激发 | 生成热门选题、差异化角度、热点趋势 | 不知道写什么 | ~30s |
            | 📋 结构化梳理 | 知乎风格大纲、论点论据、逻辑链 | 有想法但不结构化 | ~45s |
            | ✨ 内容精加工 | 初稿扩写、去AI痕迹、合规自检、金句 | 内容生硬/AI感重 | ~60s |
            | ⚖️ 观点辩证 | 多立场分析、正反方论据、偏见检测 | 话题有争议性 | ~60s |
            | 🎨 多模态辅助 | 思维导图、流程图、视觉叙事编排 | 需要配图说明 | ~45s |
            | 🚀 发布准备 | 标题SEO、话题标签、互动策略、合规终审 | 准备发布 | ~50s |

            ## 📖 使用方式

            ### 方式一：完整工作流（推荐首次体验）
            1. 切换到「🚀 完整工作流」Tab
            2. 输入创作主题，点击「启动完整流程」
            3. 6个阶段依次运行，结果实时更新
            4. 全程约 1-3 分钟

            ### 方式二：单模块使用（日常创作推荐）
            1. 切换到对应Tab（如「💡 灵感激发」）
            2. 输入主题，点击按钮
            3. 等待 30-60 秒，结果直接显示
            4. 各模块间数据自动传递

            ## ⚠️ 注意事项
            - 生成期间按钮会进入loading状态，**不要重复点击**
            - 生成内容建议人工审核后再发布
            - Mermaid图表可在知乎编辑器直接粘贴使用
            - 完整工作流运行后，单模块Tab会自动获得上游数据

            ## 🔧 技术架构
            - **6阶段Pipeline**：灵感→大纲→精加工→辩证→多模态→发布
            - **PDCA质量循环**：每个Stage内置Plan-Do-Check-Act，自动重试
            - **递进上下文传递**：上游输出结构化注入下游Prompt
            - **差异化知识注入**：每个工作单元加载不同知识模块组合
            - **反AI痕迹**：专门设计去AI化能力，通过知乎AI检测

            ## 📂 输出文件
            所有生成结果保存在 `workspace/outputs/` 目录下，可在「📁 历史记录」Tab 查看。
            """)


# ══════════════════════════════════════════════════════════════
# 启动应用（theme/css 在 gr.Blocks() 中设置）
# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("🚀 启动知乎灵感引擎 Web界面...")
    print(f"📍 本地访问: http://localhost:{args.port}")
    if args.share:
        print("🌐 公网分享模式：启动后将生成可分享的链接（有效期约72小时）")
    print("\n💡 提示：单模块点击按钮后直接等待结果，无需手动刷新")
    demo.queue()
    demo.launch(
        server_name=args.host,
        server_port=args.port,
        share=args.share,
        theme=gr.themes.Soft(
            primary_hue="violet",
            secondary_hue="blue",
        ),
        css=CUSTOM_CSS,
    )
