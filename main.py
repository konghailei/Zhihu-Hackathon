"""
知乎灵感引擎 - 统一入口
支持独立运行各模块或完整流程
"""
import sys
import argparse
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))


def run_inspiration(topic: str = "", target_type: str = "回答"):
    """运行灵感激发模块"""
    from stages.inspiration.stage import InspirationStage
    runner = InspirationStage(Path(__file__).parent)
    return runner.run(topic=topic, target_type=target_type)


def run_outline(topic: str = "", ctx_data: dict = None):
    """运行结构化梳理模块"""
    from stages.outline.stage import OutlineStage
    runner = OutlineStage(Path(__file__).parent)
    return runner.run(topic=topic, ctx_data=ctx_data)


def run_polish(topic: str = "", ctx_data: dict = None):
    """运行内容精加工模块"""
    from stages.polish.stage import PolishStage
    runner = PolishStage(Path(__file__).parent)
    return runner.run(topic=topic, ctx_data=ctx_data)


def run_debate(topic: str = "", ctx_data: dict = None):
    """运行观点辩证模块"""
    from stages.debate.stage import DebateStage
    runner = DebateStage(Path(__file__).parent)
    return runner.run(topic=topic, ctx_data=ctx_data)


def run_visual(topic: str = "", ctx_data: dict = None):
    """运行多模态辅助模块"""
    from stages.visual.stage import VisualStage
    runner = VisualStage(Path(__file__).parent)
    return runner.run(topic=topic, ctx_data=ctx_data)


def run_publish(topic: str = "", ctx_data: dict = None):
    """运行一键发布模块"""
    from stages.publish.stage import PublishStage
    runner = PublishStage(Path(__file__).parent)
    return runner.run(topic=topic, ctx_data=ctx_data)


def run_full_pipeline(topic: str, target_type: str = "回答"):
    """运行完整流程"""
    print("\n" + "=" * 60)
    print("  知乎灵感引擎 - 完整流程")
    print("=" * 60)
    
    print("\n📊 步骤1/6: 灵感激发...")
    inspiration_result = run_inspiration(topic, target_type)
    
    # 将 MergeOutput.data（含 selected_title/titles）+ path 一起下传
    print("\n📋 步骤2/6: 结构化梳理...")
    insp_ctx: dict = {}
    if inspiration_result:
        insp_ctx = dict(inspiration_result.data)  # 含 selected_title 等字段
        insp_ctx["path"] = inspiration_result.path
    outline_result = run_outline(topic, {"inspiration": insp_ctx} if insp_ctx else None)
    
    # 将 outline_text + path 下传给润色和可视化
    print("\n✨ 步骤3/6: 内容精加工...")
    outline_ctx: dict = {}
    if outline_result:
        outline_ctx = dict(outline_result.data)   # 含 outline_text 字段
        outline_ctx["path"] = outline_result.path
    polish_result = run_polish(topic, {"outline": outline_ctx} if outline_ctx else None)
    
    polish_ctx: dict = {}
    if polish_result:
        polish_ctx = dict(polish_result.data)     # 含 polished_text 字段
        polish_ctx["path"] = polish_result.path
    
    print("\n🎯 步骤4/6: 观点辩证...")
    debate_ctx_data = {}
    if insp_ctx:
        debate_ctx_data["inspiration"] = insp_ctx
    if outline_ctx:
        debate_ctx_data["outline"] = outline_ctx
    if polish_ctx:
        debate_ctx_data["polish"] = polish_ctx
    debate_result = run_debate(topic, debate_ctx_data if debate_ctx_data else None)
    
    print("\n📈 步骤5/6: 多模态辅助...")
    visual_ctx_data = {}
    if insp_ctx:
        visual_ctx_data["inspiration"] = insp_ctx
    if outline_ctx:
        visual_ctx_data["outline"] = outline_ctx
    if polish_ctx:
        visual_ctx_data["polish"] = polish_ctx
    if debate_ctx:
        visual_ctx_data["debate"] = debate_ctx
    visual_result = run_visual(topic, visual_ctx_data if visual_ctx_data else None)
    
    # 将润色后的文本传给发布阶段
    print("\n🚀 步骤6/6: 一键发布准备...")
    debate_ctx: dict = {}
    if debate_result:
        debate_ctx = dict(debate_result.data) if debate_result.data else {}
        debate_ctx["path"] = debate_result.path
    visual_ctx: dict = {}
    if visual_result:
        visual_ctx = dict(visual_result.data) if visual_result.data else {}
        visual_ctx["path"] = visual_result.path
    publish_result = run_publish(topic, {
        "inspiration": insp_ctx,
        "outline": outline_ctx,
        "polish": polish_ctx,
        "debate": debate_ctx,
        "visual": visual_ctx,
    } if outline_ctx or polish_ctx else None)
    
    print("\n" + "=" * 60)
    print("  完整流程完成！")
    print("=" * 60)
    print(f"\n📁 产出文件位于: ./workspace/outputs/")
    
    return {
        "inspiration": inspiration_result,
        "outline": outline_result,
        "polish": polish_result,
        "debate": debate_result,
        "visual": visual_result,
        "publish": publish_result,
    }


def main():
    parser = argparse.ArgumentParser(description="知乎灵感引擎")
    parser.add_argument("--topic", "-t", default="职场成长", help="创作主题")
    parser.add_argument("--type", default="回答", choices=["回答", "文章", "想法"],
                        help="目标类型")
    parser.add_argument("--module", "-m", default="full",
                        choices=["full", "inspiration", "outline", "polish",
                                "debate", "visual", "publish"],
                        help="运行模块")
    
    args = parser.parse_args()
    
    if args.module == "full":
        run_full_pipeline(args.topic, args.type)
    elif args.module == "inspiration":
        run_inspiration(args.topic, args.type)
    elif args.module == "outline":
        run_outline(args.topic)
    elif args.module == "polish":
        run_polish(args.topic)
    elif args.module == "debate":
        run_debate(args.topic)
    elif args.module == "visual":
        run_visual(args.topic)
    elif args.module == "publish":
        run_publish(args.topic)


if __name__ == "__main__":
    main()
