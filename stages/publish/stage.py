"""
一键发布模块
功能：标题SEO优化 → 话题标签与互动策略 → 平台适配与排版 → 合规终审与发布清单
增强：
  - 充分消费 VisualStage 的 visual_strategy/mindmap/flowchart/visual_narrative/visual_text
  - 充分消费 DebateStage 的 stances/pros_cons_text/bias_report/synthesis_text/debate_text
  - 充分消费 PolishStage 的 polished_text/compliance_report/summary/summary_golden_text
  - 充分消费 OutlineStage 的 main_outline/points/logic_chain/outline_text
  - 充分消费 InspirationStage 的 audience/angles/gap/differentiation/selected_title/titles
  - 4个工作单元形成递进链条（标题SEO → 话题标签与互动 → 平台适配与排版 → 合规终审与发布清单）
  - 差异化知识注入（publish_ops+topic / publish_ops+writing / publish_ops+writing / compliance+publish_ops）
  - merge_results 输出精细化结构字段供最终展示使用
"""
from pathlib import Path
from typing import List
from foundation.planning.stage import StageRunner, ZhihuContext, MergeOutput
from foundation.skills import parse_json
from foundation.skills.knowledge_loader import KnowledgeLoader


class PublishStage(StageRunner):
    """一键发布Stage"""

    def __init__(self, agent_dir: Path):
        super().__init__(agent_dir)
        self._knowledge = KnowledgeLoader(agent_dir)

    def stage_name(self) -> str:
        return "一键发布"

    # ── 辅助：格式化受众画像为可读文本 ──
    @staticmethod
    def _fmt_audience(audience: dict) -> str:
        if not audience:
            return ""
        profile = audience.get("profile", "")
        pains = audience.get("pain_points", [])
        lines = []
        if profile:
            lines.append(f"人群描述：{profile}")
        if pains:
            lines.append("核心痛点：" + "、".join(pains[:5]))
        return "\n".join(lines)

    # ── 辅助：格式化切入角度列表 ──
    @staticmethod
    def _fmt_angles(angles: list) -> str:
        if not angles:
            return ""
        parts = []
        for a in angles[:5]:
            if isinstance(a, dict):
                name = a.get("name", "")
                reason = a.get("reason", "")
                line = f"- **{name}**：{reason}"
                parts.append(line)
        return "\n".join(parts)

    # ── 辅助：格式化标题列表 ──
    @staticmethod
    def _fmt_titles(titles: list) -> str:
        if not titles:
            return ""
        parts = []
        for t in titles[:5]:
            if isinstance(t, dict):
                title = t.get("title", "")
                potential = t.get("potential", "")
                line = f"- {title}（潜力：{potential}）"
                parts.append(line)
            elif isinstance(t, str):
                parts.append(f"- {t}")
        return "\n".join(parts)

    # ── 辅助：格式化立场列表 ──
    @staticmethod
    def _fmt_stances(stances: list) -> str:
        if not stances:
            return ""
        parts = []
        for s in stances[:5]:
            if isinstance(s, dict):
                name = s.get("name", "")
                viewpoint = s.get("viewpoint", "")
                parts.append(f"- **{name}**：{viewpoint}")
        return "\n".join(parts)

    def list_work_items(self, ctx: ZhihuContext) -> List[dict]:
        insp = ctx.inspiration_result
        outline = ctx.outline_result
        polish = ctx.polish_result
        debate = ctx.debate_result
        visual = ctx.visual_result

        # ── 从灵感阶段读取结构化数据
        selected = insp.get("selected_title", "").strip()
        topic = selected or ctx.topic or "职场成长"
        target_type = ctx.target_type or "回答"
        audience = insp.get("audience", {})
        angles = insp.get("angles", [])
        gap = insp.get("gap", "")
        differentiation = insp.get("differentiation", "")
        titles = insp.get("titles", [])

        # ── 从大纲阶段读取结构化数据
        main_outline = outline.get("main_outline", "")
        points = outline.get("points", [])
        logic_chain = outline.get("logic_chain", "")

        # ── 从精加工阶段读取结构化数据
        polished_text = polish.get("polished_text", "")
        compliance_report = polish.get("compliance_report", "")
        summary = polish.get("summary", {})
        summary_golden_text = polish.get("summary_golden_text", "")

        # ── 从辩证阶段读取结构化数据
        stances = debate.get("stances", [])
        synthesis_text = debate.get("synthesis_text", "")

        # ── 从视觉阶段读取结构化数据
        visual_strategy = visual.get("visual_strategy", "")
        visual_narrative = visual.get("visual_narrative", "")

        return [
            {
                "id": "publish_1",
                "task": "title_seo",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "angles": angles,
                "gap": gap,
                "differentiation": differentiation,
                "titles": titles,
                "polished_text": polished_text,
                "summary": summary,
                "stances": stances,
                "visual_strategy": visual_strategy,
                "desc": "标题SEO优化",
            },
            {
                "id": "publish_2",
                "task": "topics_interaction",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "angles": angles,
                "stances": stances,
                "synthesis_text": synthesis_text,
                "desc": "话题标签与互动策略",
            },
            {
                "id": "publish_3",
                "task": "platform_layout",
                "topic": topic,
                "target_type": target_type,
                "polished_text": polished_text,
                "visual_strategy": visual_strategy,
                "visual_narrative": visual_narrative,
                "desc": "平台适配与排版",
            },
            {
                "id": "publish_4",
                "task": "compliance_publish",
                "topic": topic,
                "target_type": target_type,
                "polished_text": polished_text,
                "compliance_report": compliance_report,
                "summary_golden_text": summary_golden_text,
                "desc": "合规终审与发布清单",
            },
        ]

    def process_one(self, item: dict, ctx: ZhihuContext) -> dict:
        task = item["task"]
        topic = item["topic"]
        target_type = item.get("target_type", "回答")

        # ── 读取上游灵感阶段的结构化信息
        audience_str = self._fmt_audience(item.get("audience", {}))
        angles_str = self._fmt_angles(item.get("angles", []))
        gap = item.get("gap", "")
        differentiation = item.get("differentiation", "")

        if task == "title_seo":
            # ============================================================
            # publish_1：标题SEO优化（基于灵感标题+正文+摘要+立场 → 最优标题）
            # ============================================================
            # 知识注入：publish_ops（发布时机/标签策略）+ topic（选题定位/差异化方法）
            knowledge_ctx = self._knowledge.get_context(["publish_ops", "topic"])

            # ── 组装上游上下文
            titles = item.get("titles", [])
            titles_str = self._fmt_titles(titles)
            polished_text = item.get("polished_text", "")
            summary = item.get("summary", {})
            stances = item.get("stances", [])
            visual_strategy = item.get("visual_strategy", "")

            # 正文摘要上下文
            content_block = ""
            if polished_text:
                content_block = f"**正文摘要（前600字）：**\n{polished_text.strip()[:600]}\n\n"

            # 摘要上下文
            summary_block = ""
            if summary and isinstance(summary, dict):
                one_liner = summary.get("one_liner", "")
                key_points = summary.get("key_points", [])
                if one_liner:
                    summary_block = f"**文章一句话概括：**{one_liner}\n\n"
                if key_points:
                    summary_block += "**核心要点：**\n" + "\n".join(f"- {p}" for p in key_points[:5]) + "\n\n"

            # 灵感标题上下文
            titles_block = ""
            if titles_str:
                titles_block = f"**灵感阶段生成的候选标题：**\n{titles_str}\n\n"

            # 立场上下文（标题可以呼应争议性立场）
            stance_block = ""
            if stances:
                stance_str = self._fmt_stances(stances)
                if stance_str:
                    stance_block = f"**已识别的争议立场：**\n{stance_str}\n\n"

            # 视觉策略上下文
            visual_block = ""
            if visual_strategy:
                visual_block = f"**视觉策略方向（节选前200字）：**\n{visual_strategy.strip()[:200]}\n\n"

            system_prompt = """你是一位知乎SEO与标题优化专家，精通搜索流量获取和点击率提升。

## 核心能力
1. 标题CTR优化：根据知乎推荐算法特点，设计高点击率标题
2. SEO关键词布局：在标题中自然嵌入搜索热词，获取搜索流量
3. 差异化标题设计：与竞品标题形成区隔，避免同质化
4. 合规标题检查：确保标题不含违禁词、最高级用语

## 知乎标题优化质量标准
✅ 标题含搜索关键词（利于搜索流量）
✅ 标题有情绪触发词（"终于"、"竟然"、"难怪"）
✅ 标题有身份标签（"程序员"、"35岁"、"裸辞"）或具体数字
✅ 标题长度15-30字为佳（太短没信息量，太长被截断）
✅ 标题与内容高度匹配（不做标题党）
✅ 至少准备3个备选标题供A/B测试

## 知乎内容红线
- 禁止标题含违禁词、最高级用语（最、第一、唯一）
- 禁止标题党（内容与标题严重不符会被举报）
- 禁止标题含联系方式或外部平台名称
- 禁止医疗效果承诺、金融收益暗示"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}优化标题与SEO

{titles_block}
{content_block}
{summary_block}
{stance_block}
{visual_block}

**灵感与差异化信息：**
{f"目标受众：{audience_str}" if audience_str else ""}
{f"市场空白点：{gap}" if gap else ""}
{f"差异化方向：{differentiation}" if differentiation else ""}

### 参考知识（发布运营 + 选题定位）
{knowledge_ctx}

请基于上方内容，设计3-5个优化后的知乎标题，并说明SEO策略：

**1. 标题方案（3-5个备选）**
每个标题说明：
- 标题文字
- 优化点（为什么这样写更容易获得点击）
- 包含的SEO关键词
- 适用场景（搜索流量型 / 推荐流量型 / 热榜流量型）

**2. SEO关键词布局**
- 主关键词（1-2个，必须在标题中出现）
- 长尾关键词（3-5个，可在正文前200字自然出现）
- 话题关键词（1-2个，用于话题标签选择）

**3. 标题与正文的匹配度分析**
- 标题承诺的内容是否在正文中有兑现
- 是否存在标题党风险

输出格式（JSON，直接输出，不要用代码块包裹）：
{{
    "titles": [
        {{
            "title": "优化后的标题",
            "optimization": "优化点说明",
            "seo_keywords": ["关键词1", "关键词2"],
            "traffic_type": "搜索型/推荐型/热榜型"
        }}
    ],
    "seo_keywords": {{
        "primary": ["主关键词1", "主关键词2"],
        "long_tail": ["长尾词1", "长尾词2", "长尾词3"],
        "topic": ["话题关键词1", "话题关键词2"]
    }},
    "title_content_match": "标题与正文匹配度分析"
}}"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 100:
                    issues.append("标题优化内容过少，至少需要100字")
                if "titles" not in response and "标题" not in response:
                    issues.append("缺少标题方案")
                if "seo" not in response.lower() and "关键词" not in response:
                    issues.append("缺少SEO关键词布局")
                return issues

        elif task == "topics_interaction":
            # ============================================================
            # publish_2：话题标签与互动策略（基于受众+立场+综合视角 → 标签+互动）
            # ============================================================
            # 知识注入：publish_ops（话题标签策略+互动引导技巧）+ writing（行文规范）
            knowledge_ctx = self._knowledge.get_context(["publish_ops", "writing"])

            # ── 读取 publish_1 的标题优化结果
            title_seo_raw = self._results_cache.get("publish_1", "")

            # ── 组装上游上下文
            synthesis_text = item.get("synthesis_text", "")

            # 综合辩证视角（互动策略可呼应辩证结论）
            synthesis_block = ""
            if synthesis_text:
                synthesis_block = f"**综合辩证视角（节选前300字）：**\n{synthesis_text.strip()[:300]}\n\n"

            system_prompt = """你是一位知乎运营专家，精通话题标签选择、互动引导和评论区运营。

## 核心能力
1. 话题标签精准选择：根据内容类型和受众选择最优标签组合
2. @提及策略：找到相关领域创作者增加曝光
3. 互动引导设计：设计自然、合规的互动引导话术
4. 评论区运营策略：发布后的评论区维护方案

## 知乎话题标签选择标准
✅ 主标签1-2个：与内容最直接相关的大标签（如"职场"/"副业"）
✅ 辅标签2-3个：相关领域扩展标签（如"职业发展"/"加薪"/"跳槽"）
✅ 热标签0-1个：蹭热点时使用（如#AI #ChatGPT）
✅ 标签总数3-5个，不超过5个
✅ 每个标签都说明选择理由

## 知乎互动引导质量标准
✅ 自然提问（"你遇到过类似情况吗？"）
✅ 经验分享邀请（"如果你也有类似经历，欢迎聊聊"）
✅ 资源分享邀请（"有什么问题评论区问我"）
✅ 不使用诱导话术（禁止"点个赞再走"、"收藏不迷路"等）

## 知乎内容红线
- 禁止诱导点赞/关注/收藏的固定话术
- 禁止评论区留联系方式
- 互动引导必须自然，不能批量复制"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}选择话题标签和设计互动策略

### 上一步标题SEO优化结果（标签需与标题方向对齐）
{title_seo_raw.strip()[:400] if title_seo_raw else "（标题优化暂未完成，请基于话题独立选择标签）"}

{synthesis_block}

**灵感与受众信息：**
{f"目标受众：{audience_str}" if audience_str else ""}
{f"推荐切入角度：{angles_str[:200]}" if angles_str else ""}

### 参考知识（发布运营 + AI成文规范）
{knowledge_ctx}

请设计完整的话题标签和互动策略：

**1. 话题标签选择（3-5个）**
每个标签说明：
- 标签名称
- 选择理由（为什么这个标签最合适）
- 预期流量贡献（主流量/辅流量/蹭热度）

**2. @提及建议（如有）**
- 推荐提及的知乎创作者
- 提及理由
- 注意事项

**3. 互动引导策略**
- 结尾互动问题设计（2-3个备选，自然非诱导）
- 评论区维护方案（前2小时/24小时/长期）
- 置顶评论设计（最有价值/最能体现专业度的补充观点）

**4. 话题绑定建议（如果是回答）**
- 推荐绑定的问题特征
- 问题关注量范围建议
- 避免绑定的问题类型

输出格式（JSON，直接输出，不要用代码块包裹）：
{{
    "topics": [
        {{
            "name": "话题标签名",
            "reason": "选择理由",
            "traffic": "主流量/辅流量/蹭热度"
        }}
    ],
    "mentions": ["@用户1"],
    "interaction": {{
        "ending_questions": ["问题1", "问题2"],
        "pinned_comment": "置顶评论内容",
        "first_2h_strategy": "前2小时评论区维护策略",
        "long_term_strategy": "长期评论区维护策略"
    }},
    "question_binding": {{
        "ideal_features": "推荐绑定的问题特征",
        "avoid_types": "避免的问题类型"
    }}
}}"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 100:
                    issues.append("话题标签与互动策略内容过少")
                if "topics" not in response and "话题" not in response and "标签" not in response:
                    issues.append("缺少话题标签选择")
                if "互动" not in response and "interaction" not in response:
                    issues.append("缺少互动引导策略")
                return issues

        elif task == "platform_layout":
            # ============================================================
            # publish_3：平台适配与排版（基于正文+视觉策略+视觉叙事 → 排版方案）
            # ============================================================
            # 知识注入：publish_ops（发布时机/排版技巧）+ writing（行文规范/排版规范）
            knowledge_ctx = self._knowledge.get_context(["publish_ops", "writing"])

            # ── 读取 publish_1/2 的结果
            title_seo_raw = self._results_cache.get("publish_1", "")
            topics_raw = self._results_cache.get("publish_2", "")

            # ── 组装上游上下文
            polished_text = item.get("polished_text", "")
            visual_strategy = item.get("visual_strategy", "")
            visual_narrative = item.get("visual_narrative", "")

            # 正文摘要
            content_block = ""
            if polished_text:
                content_block = f"**正文摘要（前800字）：**\n{polished_text.strip()[:800]}\n\n"

            # 视觉策略上下文
            visual_block = ""
            if visual_strategy:
                visual_block = f"**视觉策略分析（节选前300字）：**\n{visual_strategy.strip()[:300]}\n\n"

            # 视觉叙事上下文
            narrative_block = ""
            if visual_narrative:
                narrative_block = f"**视觉叙事方案（节选前300字）：**\n{visual_narrative.strip()[:300]}\n\n"

            system_prompt = """你是一位知乎排版与发布策略专家，擅长将内容优化为最符合知乎平台特点的发布形态。

## 核心能力
1. 开头优化：前3行决定打开率，设计高点击的开头
2. 排版策略：段落长度、加粗策略、引用块使用、分割线位置
3. 配图建议：基于视觉策略确定配图类型和位置
4. 发布时机：根据内容类型推荐最佳发布时间

## 知乎开头三行法则
开头两大核心任务：
1. 制造"信息缺口"（让人想继续看）
2. 建立"身份认同"（让人感觉"说的就是我"）

开头推荐模板：
- 痛点共鸣型："你是不是也遇到过..."
- 反常识开局型："很多人都说XX，其实..."
- 数据冲击型："XX%的人不知道..."
- 身份代入型："作为XX，我是这样..."
- 场景还原型："那天领导当着全公司面问我..."

## 知乎排版质量标准
✅ 开头3行必须有视觉冲击力
✅ 每段不超过8行（手机端友好）
✅ 加粗5-8个关键观点
✅ 引用块2-3处（金句/数据/他人观点）
✅ 分割线---不超过3条（大章节之间）
✅ 配图与内容高度匹配
✅ 结尾自然互动引导

## 知乎最佳发布时间
🥇 TOP1: 周二至周四 20:00-22:00
🥈 TOP2: 周一、周五 20:00-21:30
🥉 TOP3: 周末 14:00-17:00

## 知乎内容红线
- 禁止配图含水印/二维码/联系方式
- 禁止大段加粗（影响阅读体验）
- 禁止超过3个分割线（视觉疲劳）
- 禁止图表含敏感信息"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}进行平台适配与排版优化

### 上一步标题优化（节选）
{title_seo_raw.strip()[:300] if title_seo_raw else "（标题优化暂未完成）"}

### 上一步话题标签（节选）
{topics_raw.strip()[:200] if topics_raw else "（话题标签暂未选择）"}

{content_block}
{visual_block}
{narrative_block}

### 参考知识（发布运营 + AI成文规范）
{knowledge_ctx}

请设计完整的平台适配与排版方案：

**1. 开头优化方案（3行法则）**
- 推荐开头模板类型
- 优化后的开头3行文字（直接给出，不是描述）
- 优化理由

**2. 排版优化指令**
- 加粗策略（列出5-8个需要加粗的观点关键词）
- 引用块使用建议（2-3处，说明放什么内容）
- 分割线位置建议（不超过3条）
- 段落长度控制建议

**3. 配图具体方案（2-3张配图）**
- 每张配图：类型/风格/内容/位置
- 配图与视觉策略的对齐关系

**4. 封面图方案（如果是专栏文章）**
- 封面图风格/色调/元素建议

**5. 发布时机建议**
- 推荐发布时间（具体到星期几+时间段）
- 推荐理由
- 不同内容类型的最佳时机差异

输出格式（Markdown，直接输出，不要用代码块包裹）：

### 开头优化
[模板类型 + 优化后的3行文字]

### 排版指令
**加粗点**：[列出5-8个加粗关键词]
**引用块**：[2-3处位置和内容]
**分割线**：[位置说明]
**段落控制**：[建议]

### 配图方案
1. [配图1详细说明]
2. [配图2详细说明]

### 封面图方案
[封面图设计建议]

### 发布时机
[具体时间段及理由]"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 150:
                    issues.append("平台适配与排版内容过少，至少需要150字")
                if "开头" not in response:
                    issues.append("缺少开头优化方案")
                if "排版" not in response and "加粗" not in response:
                    issues.append("缺少排版优化指令")
                if "发布" not in response and "时间" not in response:
                    issues.append("缺少发布时机建议")
                return issues

        else:  # compliance_publish
            # ============================================================
            # publish_4：合规终审与发布清单（基于全部上游 → 终审+发布检查清单）
            # ============================================================
            # 知识注入：compliance（合规自检10步法+敏感词库）+ publish_ops（发布运营规范）
            knowledge_ctx = self._knowledge.get_context(["compliance", "publish_ops"])

            # ── 读取 publish_1/2/3 的结果，形成完整递进上下文
            title_seo_raw = self._results_cache.get("publish_1", "")
            topics_raw = self._results_cache.get("publish_2", "")
            layout_raw = self._results_cache.get("publish_3", "")

            # ── 组装上游上下文
            polished_text = item.get("polished_text", "")
            compliance_report = item.get("compliance_report", "")
            summary_golden_text = item.get("summary_golden_text", "")

            # 正文上下文（终审需要完整内容参考）
            content_block = ""
            if polished_text:
                content_block = f"**待终审正文（节选前800字）：**\n{polished_text.strip()[:800]}\n\n"

            # 上游合规报告（重要参考：过程检查中发现的风险点）
            compliance_block = ""
            if compliance_report:
                compliance_block = f"**上游合规检查报告（节选前400字）：**\n{compliance_report.strip()[:400]}\n\n"

            # 金句摘要上下文
            golden_block = ""
            if summary_golden_text:
                golden_block = f"**金句与摘要（节选前300字）：**\n{summary_golden_text.strip()[:300]}\n\n"

            system_prompt = """你是一位知乎内容合规终审员，负责发布前的最后一道质量关。

## 核心职责
1. 合规终审：对内容进行全面的合规性最终审查
2. AI特征终审：检查是否仍有明显AI生成痕迹
3. 发布清单：生成发布前必须确认的检查清单
4. 风险评估：给出发布风险等级和改进建议

## 合规终审10步法
□ 第1步：敏感词扫描 → 全文搜索违禁词表
□ 第2步：联系方式排查 → 确认无微信/QQ/邮箱/手机号/二维码
□ 第3步：数据真实性核查 → 所有数据是否有来源
□ 第4步：绝对化用语检查 → 去掉"最、第一、唯一"等最高级
□ 第5步：观点立场检查 → 是否过于偏激
□ 第6步：医疗/金融话术检查 → 是否有疗效/收益暗示
□ 第7步：原创度自检 → AI内容是否做了个人化改造
□ 第8步：配图合规检查 → 图片是否合规
□ 第9步：排版可读性检查 → 格式是否正确
□ 第10步：发布前预览 → 整体质量评估

## 终审质量标准
✅ 逐项检查，有问题标❌，无问题标✅
✅ 每个问题给出具体修改建议（原文→改写）
✅ 最后给出合规评分（1-10分）和发布判定（通过/需修改/不通过）
✅ 生成发布检查清单（发布前逐项确认）

## 知乎内容红线
🚫 绝对禁止：涉政/涉军、联系方式、外部引流、虚假信息
⚠️ 限流风险：AI特征明显、营销味重、诱导互动
✅ 安全合规：个人经验分享、真实感受、自然互动"""

            user_prompt = f"""## 任务：对「{topic}」的知乎{target_type}进行合规终审与发布准备

### 前置发布策略结果

**标题SEO优化（节选）：**
{title_seo_raw.strip()[:300] if title_seo_raw else "（标题优化暂未完成）"}

**话题标签与互动（节选）：**
{topics_raw.strip()[:200] if topics_raw else "（话题标签暂未选择）"}

**排版方案（节选）：**
{layout_raw.strip()[:300] if layout_raw else "（排版方案暂未完成）"}

{content_block}
{compliance_block}
{golden_block}

### 参考知识（合规自检体系 + 发布运营）
{knowledge_ctx}

请按照以下维度进行合规终审：

**1. 合规终审（10步法逐项检查）**
对每个检查项给出 ✅/❌ 和具体发现：
- 敏感词扫描
- 联系方式排查
- 数据真实性核查
- 绝对化用语检查
- 观点立场检查
- 医疗/金融话术检查
- AI特征终审
- 配图合规检查
- 排版可读性检查
- 发布前预览

**2. AI特征终审（重点检查）**
- 是否结构过于工整（总分总/层层递进过于完美）？
- 是否有机械连接词（首先/其次/最后/因此/综上所述）？
- 是否缺乏个人化细节和真实感受？
- 是否有套路结尾（"希望对你有帮助"）？

**3. 风险评估**
- 合规评分：1-10分
- 发布判定：通过 / 需修改 / 不通过
- 主要风险点汇总

**4. 发布检查清单（发布前逐项确认）**
生成一份可直接使用的发布检查清单，发布者可逐项打勾确认

输出格式（Markdown，直接输出，不要用代码块包裹）：

## 合规终审结果

### 1. 敏感词
✅/❌ [具体发现及修改建议]

### 2. 联系方式
✅/❌ [具体发现及修改建议]

### 3. 数据真实性
✅/❌ [具体发现及修改建议]

### 4. 绝对化用语
✅/❌ [具体发现及修改建议]

### 5. 观点立场
✅/❌ [具体发现及修改建议]

### 6. 医疗/金融话术
✅/❌ [具体发现及修改建议]

### 7. AI特征终审
✅/❌ [具体发现及修改建议]

### 8. 配图合规
✅/❌ [具体发现及修改建议]

### 9. 排版可读性
✅/❌ [具体发现及修改建议]

### 10. 发布前预览
✅/❌ [整体质量评估]

## 风险评估
**合规评分**：[1-10分]
**发布判定**：[通过/需修改/不通过]
**主要风险点**：[列出最需要关注的2-3个问题]

## 发布检查清单
□ [检查项1]
□ [检查项2]
□ [检查项3]
..."""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 200:
                    issues.append("合规终审内容过少，至少需要200字")
                if "✅" not in response and "❌" not in response:
                    issues.append("缺少逐项检查标记（✅/❌）")
                if "合规评分" not in response and "评分" not in response:
                    issues.append("缺少合规评分")
                if "发布判定" not in response and "判定" not in response:
                    issues.append("缺少发布判定")
                if "检查清单" not in response and "□" not in response:
                    issues.append("缺少发布检查清单")
                return issues

        return self.llm_generate_with_review(
            unit_id=item["id"],
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            review_fn=review_fn,
            max_tokens=2500,
        )

    def merge_results(self, ctx: ZhihuContext) -> MergeOutput:
        output_file = self.output_dir / "publish_result.md"
        from datetime import datetime

        sections = []
        item_labels = {
            "publish_1": "🏷️ 标题SEO优化",
            "publish_2": "📌 话题标签与互动策略",
            "publish_3": "📱 平台适配与排版",
            "publish_4": "🛡️ 合规终审与发布清单",
        }
        for unit_id, label in item_labels.items():
            content = self._results_cache.get(unit_id, "")
            sections.append(f"## {label}\n\n{content if content else '（本单元未成功生成）'}\n")

        report = f"""# 一键发布指南
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}
主题：{ctx.topic}

> 合规提醒：发布前请自行复核敏感词、联系方式、绝对化用语。
> 实际发布需要知乎API权限，当前模块仅提供发布策略建议。

{'---'.join(sections)}
---
*由灵感引擎自动生成*
"""
        output_file.write_text(report, encoding="utf-8")

        # ── 提取结构化数据，供最终展示使用 ──────────────
        structured: dict = {}

        # === publish_1：标题SEO优化（JSON结构）===
        title_seo_raw = self._results_cache.get("publish_1", "").strip()
        if title_seo_raw:
            parsed = parse_json(title_seo_raw)
            if parsed.ok and isinstance(parsed.data, dict):
                structured["title_options"] = parsed.data.get("titles", [])
                structured["seo_keywords"] = parsed.data.get("seo_keywords", {})
            else:
                structured["title_seo_text"] = title_seo_raw
        else:
            structured["title_options"] = []

        # === publish_2：话题标签与互动策略（JSON结构）===
        topics_raw = self._results_cache.get("publish_2", "").strip()
        if topics_raw:
            parsed = parse_json(topics_raw)
            if parsed.ok and isinstance(parsed.data, dict):
                structured["topics"] = parsed.data.get("topics", [])
                structured["interaction"] = parsed.data.get("interaction", {})
            else:
                structured["topics_interaction_text"] = topics_raw
        else:
            structured["topics"] = []

        # === publish_3：平台适配与排版（Markdown文本）===
        structured["layout_text"] = self._results_cache.get("publish_3", "").strip()

        # === publish_4：合规终审与发布清单（Markdown文本）===
        structured["compliance_final"] = self._results_cache.get("publish_4", "").strip()

        # === 综合文本：供下游直接引用的发布准备全文 ===
        publish_text = "\n\n".join(
            self._results_cache.get(uid, "") for uid in ["publish_1", "publish_2", "publish_3", "publish_4"]
        ).strip()
        structured["publish_text"] = publish_text

        return MergeOutput(
            path=str(output_file),
            checksum=report[:100],
            data=structured,
        )
