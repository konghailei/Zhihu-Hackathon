"""Stage测试脚本 - 逐个验证各模块是否正常工作"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def test_stage(stage_class, name, topic="职场沟通"):
    """测试单个Stage"""
    print(f"\n{'='*50}")
    print(f"测试 {name}...")
    print('='*50)
    
    try:
        agent_dir = Path(__file__).parent
        runner = stage_class(agent_dir)
        
        print(f"  ✓ Stage初始化成功")
        
        # 运行
        result = runner.run(topic=topic, target_type="回答")
        
        if result:
            print(f"  ✓ Stage执行成功")
            print(f"  输出路径: {result.path if hasattr(result, 'path') else 'N/A'}")
            if hasattr(result, 'data') and result.data:
                print(f"  数据: {str(result.data)[:200]}...")
            return True
        else:
            print(f"  ✗ Stage返回空结果")
            return False
            
    except Exception as e:
        print(f"  ✗ Stage执行失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("=" * 60)
    print("知乎灵感引擎 - Stage测试")
    print("=" * 60)
    
    # 导入各Stage
    try:
        from stages.inspiration.stage import InspirationStage
        from stages.outline.stage import OutlineStage
        from stages.polish.stage import PolishStage
        from stages.debate.stage import DebateStage
        from stages.visual.stage import VisualStage
        from stages.publish.stage import PublishStage
    except ImportError as e:
        print(f"导入失败: {e}")
        return
    
    # 测试顺序
    stages = [
        (InspirationStage, "💡 灵感激发"),
        (OutlineStage, "📋 结构化梳理"),
        (PolishStage, "✨ 内容精加工"),
        (DebateStage, "🎯 观点辩证"),
        (VisualStage, "📈 多模态"),
        (PublishStage, "🚀 发布准备"),
    ]
    
    results = {}
    for stage_class, name in stages:
        results[name] = test_stage(stage_class, name)
    
    # 汇总
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    for name, success in results.items():
        status = "✅ 通过" if success else "❌ 失败"
        print(f"  {name}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    print(f"\n通过: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 所有Stage测试通过！")
    else:
        print("\n⚠️ 部分Stage测试失败，请检查错误信息")


if __name__ == "__main__":
    main()
