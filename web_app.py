"""
知乎灵感引擎 - Web界面
基于Gradio的交互式创作助手
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import gradio as gr
from stages.inspiration.stage import InspirationStage
from stages.outline.stage import OutlineStage
from stages.polish.stage import PolishStage
from stages.debate.stage import DebateStage
from stages.visual.stage import VisualStage


def generate_inspiration(topic, target_type):
    """灵感激发"""
    runner = InspirationStage(Path(__file__).parent)
    result = runner.run(topic=topic, target_type=target_type)
    if result and result.path:
        with open(result.path, "r", encoding="utf-8") as f:
            return f.read()
    return "生成中..."


def generate_outline(topic, original_content):
    """结构化梳理"""
    runner = OutlineStage(Path(__file__).parent)
    # 如果用户提供了原始内容，通过 user_content 传入，让 OutlineStage 参考
    ctx_data = None
    if original_content and original_content.strip():
        ctx_data = {"user_content": {"content": original_content.strip()}}
    result = runner.run(topic=topic, ctx_data=ctx_data)
    if result and result.path:
        with open(result.path, "r", encoding="utf-8") as f:
            return f.read()
    return "生成中..."


def polish_content(topic, original):
    """内容精加工"""
    runner = PolishStage(Path(__file__).parent)
    # 将用户输入的原文通过 user_content["content"] 传递给 Stage
    ctx_data = {"user_content": {"content": original}} if original and original.strip() else None
    result = runner.run(topic=topic, ctx_data=ctx_data)
    if result and result.path:
        with open(result.path, "r", encoding="utf-8") as f:
            return f.read()
    return "生成中..."


def generate_debate(topic):
    """观点辩证"""
    runner = DebateStage(Path(__file__).parent)
    result = runner.run(topic=topic)
    if result and result.path:
        with open(result.path, "r", encoding="utf-8") as f:
            return f.read()
    return "生成中..."


def generate_visual(topic):
    """多模态辅助"""
    runner = VisualStage(Path(__file__).parent)
    result = runner.run(topic=topic)
    if result and result.path:
        with open(result.path, "r", encoding="utf-8") as f:
            return f.read()
    return "生成中..."


# 创建界面
with gr.Blocks(title="知乎灵感引擎") as demo:
    gr.Markdown("# 知乎灵感引擎\n*AI赋能内容创作，助力灵感激发*")
    
    with gr.Tabs():
        with gr.TabItem("灵感激发"):
            with gr.Row():
                with gr.Column():
                    topic1 = gr.Textbox(label="创作主题", placeholder="如：职场成长、副业赚钱")
                    type1 = gr.Radio(["回答", "文章", "想法"], label="目标类型", value="回答")
                    btn1 = gr.Button("生成选题", variant="primary")
                with gr.Column():
                    output1 = gr.Markdown(label="生成结果")
            btn1.click(generate_inspiration, [topic1, type1], output1)
        
        with gr.TabItem("结构化梳理"):
            with gr.Row():
                with gr.Column():
                    topic2 = gr.Textbox(label="主题")
                    content2 = gr.Textbox(label="原始内容（可选）", lines=5)
                    btn2 = gr.Button("生成大纲", variant="primary")
                with gr.Column():
                    output2 = gr.Markdown(label="大纲结果")
            btn2.click(generate_outline, [topic2, content2], output2)
        
        with gr.TabItem("内容精加工"):
            with gr.Row():
                with gr.Column():
                    topic3 = gr.Textbox(label="主题")
                    original3 = gr.Textbox(label="原始内容", lines=8)
                    btn3 = gr.Button("精加工", variant="primary")
                with gr.Column():
                    output3 = gr.Markdown(label="精加工结果")
            btn3.click(polish_content, [topic3, original3], output3)
        
        with gr.TabItem("观点辩证"):
            with gr.Row():
                with gr.Column():
                    topic4 = gr.Textbox(label="争议话题", placeholder="如：35岁职场危机")
                    btn4 = gr.Button("多角度分析", variant="primary")
                with gr.Column():
                    output4 = gr.Markdown(label="分析结果")
            btn4.click(generate_debate, [topic4], [output4])
        
        with gr.TabItem("多模态"):
            with gr.Row():
                with gr.Column():
                    topic5 = gr.Textbox(label="主题")
                    btn5 = gr.Button("生成图表", variant="primary")
                with gr.Column():
                    output5 = gr.Markdown(label="可视化结果")
            btn5.click(generate_visual, [topic5], [output5])

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        theme=gr.themes.Soft()
    )
