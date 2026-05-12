# MEMORY.md - 知乎Agent项目长时记忆

## 项目背景
- 项目位置: D:\工作\2026\workbuddy\AI\zhihu_agent\zhihu_engine
- 目标: 知乎内容创作AI Agent，支持多阶段Pipeline

## 技术架构
- 语言: Python
- LLM: OpenAI兼容API（通过config.ini配置）
- 核心模块: InspirationStage, OutlineStage, PolishStage, DebateStage, VisualStage, PublishStage
- 知识库: 7个Markdown知识模块 + KnowledgeLoader动态加载
- Web框架: Gradio

## 近期更新
- 2026-05-11: 全面优化全部6个Stage（Inspiration/Outline/Polish/Debate/Visual/Publish）的提示词和代码架构
  - PublishStage 扩展为4个递进单元（title_seo→topics_interaction→platform_layout→compliance_publish）
  - 统一改进：各Stage的list_work_items消费上游结构化字段、process_one差异化知识注入+递进上下文+独立SystemPrompt+独立review_fn、merge_results精细化多字段输出
  - 修复web_app_v2.py和main.py中Pipeline上下文传递Bug（VisualStage/DebateStage/PublishStage均正确传递上游数据）
- 2026-04-29: 新增web_app_v2.py - 功能完整的Web界面
- 新增启动脚本: 启动Web界面.bat
- 新增使用说明: WEB界面使用说明.md

## 代码修复记录 (2026-04-29)
### web_app.py 修复
- 第115行: btn4.click事件参数格式 `[topic4]` → `[topic4]`
- 第124行: btn5.click事件参数格式 `[topic5]` → `[topic5]`

### web_app_v2.py 修复
- 第13行: 移除未使用的 `from gradio.misc import Interval`
- 第224-225行: 移除无效闭包 `progress_callback`
- 第430-444行: 修复TabItem布局结构，使用with块语法
- 第469-474行: 合并两个click事件为链式调用 `.then()`
- 第508行: 修复清空按钮返回值数量
- 完整流程: DebateStage和PublishStage传递所有上游数据
- 2026-04-29 14:05: 修复 `on_full_start` 函数签名(移除status参数)、lambda参数、show_api参数移除
- 2026-04-29 14:32: 重构独立Tab函数为异步执行，添加刷新按钮避免UI卡顿

### foundation/planning/stage.py 修复
- ZhihuContext: 添加4个新字段 (polish_result, debate_result, visual_result, publish_result)
- run()方法: 同步支持ctx_data中所有新增字段的注入

### stages/debate/stage.py 增强
- process_one(): 读取 ctx.outline_result 和 ctx.polish_result 作为分析背景

### stages/publish/stage.py 增强
- process_one(): 读取 ctx.outline_result, ctx.polish_result, ctx.debate_result 作为发布参考

## Pipeline架构关键数据流
- InspirationStage.merge_results.data → {selected_title, titles, differentiation, trend_analysis, audience, angles, gap, trends_text}
- OutlineStage.merge_results.data → {main_outline, points, points_text, logic_chain, outline_text}
- PolishStage.merge_results.data → {draft_text, polished_text, compliance_report, summary, summary_golden_text, polish_text}
- DebateStage.merge_results.data → {stances, hidden_insight, stance_text, pros_cons_text, bias_report, synthesis_text, debate_text}
- VisualStage.merge_results.data → {visual_strategy, mindmap, flowchart, visual_narrative, visual_text}
- 下游Stage通过 ctx.inspiration_result / ctx.outline_result / ctx.polish_result / ctx.visual_result 等读取

## Web界面
- 启动方式: python web_app_v2.py（本地）或 python web_app_v2.py --share --port 7861（公网分享）
- 访问地址: http://localhost:7861
- 依赖: Gradio 6.x（当前6.13.0）
- 架构: 数据驱动，STAGE_META/STAGE_ORDER/STAGE_UPSTREAM常量表 + AppState.build_ctx()自动上下文
- Gradio 6.x注意事项: 不用GoogleFont、用parse_known_args、列表outputs不用字典outputs

## 工具偏好
- 用户偏好结构化、具体可执行的规划
- 解决问题时倾向直接行动
- 喜欢先给选项再细化
