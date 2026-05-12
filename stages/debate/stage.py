"""
观点辩证思考模块
功能：多立场分析 → 正反方论据 → 逻辑漏洞与偏见检测 → 综合辩证视角
增强：
  - 充分消费 PolishStage 的 polished_text/compliance_report/summary
  - 充分消费 OutlineStage 的 main_outline/points/logic_chain/outline_text
  - 充分消费 InspirationStage 的 audience/angles/gap/differentiation
  - 4个工作单元形成递进链条（多立场 → 正反方 → 偏见检测 → 综合辩证）
  - 差异化知识注入（writing+topic / writing+compliance / compliance+topic / writing+topic）
  - merge_results 输出精细化结构字段供 PublishStage 使用
"""
from pathlib import Path
from typing import List
from foundation.planning.stage import StageRunner, ZhihuContext, MergeOutput
from foundation.skills import parse_json
from foundation.skills.knowledge_loader import KnowledgeLoader


class DebateStage(StageRunner):
    """观点辩证Stage"""

    def __init__(self, agent_dir: Path):
        super().__init__(agent_dir)
        self._knowledge = KnowledgeLoader(agent_dir)

    def stage_name(self) -> str:
        return "观点辩证"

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

    # ── 辅助：格式化论点列表 ──
    @staticmethod
    def _fmt_points(points: list) -> str:
        if not points:
            return ""
        parts = []
        for p in points[:6]:
            if isinstance(p, dict):
                name = p.get("name", "")
                claim = p.get("claim", "")
                ch = p.get("chapter", "")
                line = f"- **{name}**：{claim}"
                if ch:
                    line = f"- [{ch}] **{name}**：{claim}"
                parts.append(line)
        return "\n".join(parts)

    def list_work_items(self, ctx: ZhihuContext) -> List[dict]:
        insp = ctx.inspiration_result
        outline = ctx.outline_result
        polish = ctx.polish_result

        # ── 从灵感阶段读取结构化数据
        selected = insp.get("selected_title", "").strip()
        topic = selected or ctx.topic or "职场成长"
        target_type = ctx.target_type or "回答"
        audience = insp.get("audience", {})
        angles = insp.get("angles", [])
        gap = insp.get("gap", "")
        differentiation = insp.get("differentiation", "")

        # ── 从大纲阶段读取结构化数据
        main_outline = outline.get("main_outline", "")
        points = outline.get("points", [])
        logic_chain = outline.get("logic_chain", "")
        outline_text = outline.get("outline_text", "")

        # ── 从精加工阶段读取结构化数据
        polished_text = polish.get("polished_text", "")
        compliance_report = polish.get("compliance_report", "")
        summary = polish.get("summary", {})

        return [
            {
                "id": "debate_1",
                "task": "stance",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "angles": angles,
                "gap": gap,
                "differentiation": differentiation,
                "main_outline": main_outline,
                "points": points,
                "logic_chain": logic_chain,
                "polished_text": polished_text,
                "desc": "多立场分析",
            },
            {
                "id": "debate_2",
                "task": "pros_cons",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "angles": angles,
                "polished_text": polished_text,
                "desc": "正反方论据",
            },
            {
                "id": "debate_3",
                "task": "bias_check",
                "topic": topic,
                "target_type": target_type,
                "compliance_report": compliance_report,
                "summary": summary,
                "desc": "逻辑漏洞与偏见检测",
            },
            {
                "id": "debate_4",
                "task": "synthesis",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "gap": gap,
                "desc": "综合辩证视角",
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

        if task == "stance":
            # ============================================================
            # debate_1：多立场分析（基于润色文本+大纲+论点 → 多角度立场）
            # ============================================================
            # 知识注入：writing（成文规范）+ topic（选题定位/差异化切入方法）
            knowledge_ctx = self._knowledge.get_context(["writing", "topic"])

            # ── 组装上游上下文
            polished_text = item.get("polished_text", "")
            main_outline = item.get("main_outline", "")
            points = item.get("points", [])
            logic_chain = item.get("logic_chain", "")

            # 润色文本上下文（这是辩证分析的核心输入）
            polish_block = ""
            if polished_text:
                polish_block = f"**待辩证分析的正文（节选）：**\n{polished_text.strip()[:800]}\n\n"

            # 大纲上下文
            outline_block = ""
            if main_outline:
                outline_block = f"**主大纲结构（节选）：**\n{main_outline.strip()[:400]}\n\n"
            points_str = self._fmt_points(points)
            if points_str:
                outline_block += f"**核心论点：**\n{points_str}\n\n"
            if logic_chain:
                outline_block += f"**逻辑链（节选）：**\n{logic_chain.strip()[:300]}\n"

            # 灵感上下文
            inspiration_block = ""
            if audience_str:
                inspiration_block += f"**目标受众：**\n{audience_str}\n\n"
            if angles_str:
                inspiration_block += f"**推荐切入角度：**\n{angles_str}\n\n"
            if gap:
                inspiration_block += f"**市场空白点：**\n{gap}\n"

            system_prompt = """你是一位知乎思辨分析师，擅长从多角度解构争议性话题，挖掘不同立场背后的逻辑。

## 核心能力
1. 多立场拆解：识别同一话题下的不同利益相关方及其核心诉求
2. 立场溯源：每个立场背后是什么价值观/经历/利益在驱动
3. 受众映射：不同立场对应哪类读者群体，他们为什么持这种立场
4. 差异化立场挖掘：找到"容易被忽略但值得说"的非常规立场

## 知乎辩证分析质量标准
✅ 每个立场有明确的受众画像（不是空泛的"有人觉得"）
✅ 论据有具体场景（不是"研究表明"而是真实情境）
✅ 立场之间有对话感（能看到立场的碰撞，不是孤立罗列）
✅ 至少有一个反常识/非主流立场（知乎用户最吃这个）
✅ 语言口语化（"说白了"、"其实"），不用"首先/其次/最后"

## 知乎内容红线
- 禁止医疗效果承诺、金融收益暗示
- 禁止最高级词汇（最、第一、唯一）
- 禁止外部引流话术
- 不偏袒任何一方，保持分析客观"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}进行多立场分析

{polish_block if polish_block else ""}
{outline_block if outline_block else ""}
{inspiration_block if inspiration_block else ""}

### 参考知识（AI成文规范 + 选题定位）
{knowledge_ctx}

请从3-5个不同角度分析，要求：
1. 至少包含一个反常识/非主流立场（知乎用户偏好）
2. 每个立场必须对应目标受众中的具体人群
3. 论据要有场景感，不能空洞

输出格式（JSON，直接输出，不要用代码块包裹）：
{{
    "stances": [
        {{
            "name": "立场名称（简洁有力）",
            "viewpoint": "核心观点（一句话，口语化）",
            "evidence": ["论据1（有具体场景）", "论据2（有具体场景）"],
            "audience": "持此立场的人群画像",
            "counter": "对立立场可能如何反驳"
        }}
    ],
    "hidden_insight": "容易被忽略但值得说的非常规角度"
}}"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 100:
                    issues.append("多立场分析内容过少，至少需要100字")
                parsed = parse_json(response)
                if parsed.ok and isinstance(parsed.data, dict):
                    stances = parsed.data.get("stances", [])
                    if len(stances) < 3:
                        issues.append("立场数量不足，至少需要3个立场")
                    if not parsed.data.get("hidden_insight"):
                        issues.append("缺少hidden_insight（非常规角度洞察）")
                else:
                    if "stances" not in response:
                        issues.append("缺少stances字段或JSON格式错误")
                return issues

        elif task == "pros_cons":
            # ============================================================
            # debate_2：正反方论据（基于多立场分析 → 构建正反论证体系）
            # ============================================================
            # 知识注入：writing（行文规范/论证结构）+ compliance（合规约束）
            knowledge_ctx = self._knowledge.get_context(["writing", "compliance"])

            # ── 读取 debate_1 的多立场分析结果
            stance_raw = self._results_cache.get("debate_1", "")

            # 润色文本上下文
            polished_text = item.get("polished_text", "")
            polish_hint = ""
            if polished_text:
                polish_hint = f"**待分析正文（节选前600字）：**\n{polished_text.strip()[:600]}\n\n"

            # 灵感上下文
            inspiration_hint = ""
            if audience_str:
                inspiration_hint += f"目标受众：{audience_str}\n"
            if angles_str:
                inspiration_hint += f"推荐角度：{angles_str[:200]}\n"

            system_prompt = """你是一位知乎辩论高手，擅长构建严密的正反方论证体系。

## 核心能力
1. 正方论证：找到最有说服力的支持论据，用真实场景和数据强化
2. 反方论证：不故意设弱靶子，给出真正有力的反对论据
3. 反驳与回应：预判对方攻击点，提前准备回应策略
4. 知乎特色论证：用"过来人"视角论证，而非学术化论述

## 正反方论证质量标准
✅ 正方论据：每条都有具体场景/数据/案例（不是空话）
✅ 反方论据：力度与正方对等（不故意设弱靶子）
✅ 反驳回应：针对反方的每条核心论据都有回应（不是回避）
✅ 论据去AI腔：用"我发现"、"说白了"等口语化表达
✅ 禁止"首先/其次/最后"等机械连接词

## 知乎内容红线
- 禁止医疗效果承诺、金融收益暗示
- 禁止最高级词汇（最、第一、唯一）
- 禁止外部引流话术"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}构建正反方论据体系

### 上一步多立场分析结果（正反方需与之对齐）
{stance_raw if stance_raw else "（多立场分析暂未生成，请根据话题独立分析）"}

{polish_hint}

### 参考知识（AI成文规范 + 合规约束）
{knowledge_ctx}

请构建完整的正反方论据体系，要求：

1. **正方观点（3-4条核心论据）**：
   - 每条论据必须有具体场景或数据支撑
   - 优先使用上一步多立场分析中的论据
   - 论据要有温度（真实感、有"我"的感受）

2. **反方观点（3-4条核心论据）**：
   - 不能故意设弱靶子，反方论据力度与正方对等
   - 反方观点来自真实质疑，而非"稻草人"
   - 每条论据同样需要具体场景支撑

3. **反驳与回应（2-3条）**：
   - 针对反方最有力的质疑，给出回应
   - 回应要实事求是，不是硬杠
   - 可以承认反方的合理之处，但指出其局限

输出格式（Markdown，直接输出，不要用代码块包裹）：

### ✅ 正方观点
核心论据：
1. [论据1（有具体场景）]
2. [论据2（有具体场景）]
3. [论据3（有具体场景）]

### ❌ 反方观点
核心论据：
1. [论据1（有具体场景）]
2. [论据2（有具体场景）]
3. [论据3（有具体场景）]

### 💡 反驳与回应
针对反方的回应：
1. [回应1]
2. [回应2]"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 200:
                    issues.append("正反方论据内容过少，至少需要200字")
                if "正方" not in response and "✅" not in response:
                    issues.append("缺少正方观点（✅ 正方观点）")
                if "反方" not in response and "❌" not in response:
                    issues.append("缺少反方观点（❌ 反方观点）")
                if "回应" not in response and "💡" not in response:
                    issues.append("缺少反驳与回应")
                return issues

        elif task == "bias_check":
            # ============================================================
            # debate_3：逻辑漏洞与偏见检测（基于正反方+合规报告 → 逻辑审视）
            # ============================================================
            # 知识注入：compliance（合规自检体系+敏感词库）+ topic（选题定位/竞品分析）
            knowledge_ctx = self._knowledge.get_context(["compliance", "topic"])

            # ── 读取 debate_2 的正反方论据结果
            pros_cons_raw = self._results_cache.get("debate_2", "")

            # ── 读取上游合规检查报告（关键输入：指出原文风险点）
            compliance_report = item.get("compliance_report", "")
            summary = item.get("summary", {})

            # ── 读取润色后文本
            polished_text = ""
            if ctx.polish_result:
                polished_text = ctx.polish_result.get("polished_text", "")

            system_prompt = """你是一位知乎内容逻辑审查员，擅长发现论证中的逻辑漏洞、认知偏见和思维盲区。

## 核心能力
1. 逻辑漏洞检测：发现因果谬误、以偏概全、虚假二分、滑坡谬误等
2. 认知偏见识别：确认偏误、幸存者偏差、锚定效应、事后诸葛亮等
3. 信息盲区发现：哪些重要信息被遗漏、哪些视角被忽略
4. 合规风险关联：合规检查发现的风险点是否暗示了论证中的深层问题

## 逻辑审查标准
✅ 逐条检查：对核心论点逐一审查，不是笼统说"整体还行"
✅ 给出具体修正建议：不是只说"有逻辑问题"，而是指出哪里有问题、怎么改
✅ 偏见标注要具体：标注偏见类型+出现位置+修正方向
✅ 承认合理性：不是全盘否定，而是指出"在什么条件下这个论点成立"

## 输出格式要求
- 逐项检查，有问题标❌，无问题标✅
- 每个问题给出：偏见/漏洞类型 + 具体位置 + 修正建议"""

            # 组装合规上下文
            compliance_block = ""
            if compliance_report:
                compliance_block = f"**上游合规检查报告（节选）：**\n{compliance_report.strip()[:400]}\n\n"

            # 组装摘要上下文
            summary_block = ""
            if summary and isinstance(summary, dict):
                one_liner = summary.get("one_liner", "")
                key_points = summary.get("key_points", [])
                if one_liner:
                    summary_block = f"**文章核心观点：**{one_liner}\n\n"
                if key_points:
                    summary_block += f"**核心要点：**\n" + "\n".join(f"- {p}" for p in key_points[:5]) + "\n\n"

            user_prompt = f"""## 任务：对「{topic}」的知乎{target_type}进行逻辑漏洞与偏见检测

### 待审查正文（节选前600字）
{polished_text.strip()[:600] if polished_text else "（暂无润色后文本，请基于话题独立审查）"}

### 上一步正反方论据
{pros_cons_raw if pros_cons_raw else "（正反方论据暂未生成，请基于话题独立审查）"}

{compliance_block}
{summary_block}

### 参考知识（合规自检体系 + 选题定位）
{knowledge_ctx}

请按照以下维度逐项审查：

**1. 因果逻辑检查**
- 是否存在因果谬误（相关≠因果）？
- 是否有滑坡推理（A→B→C→D，中间环节缺失）？
- 是否有虚假二分（非此即彼的绝对化）？

**2. 认知偏见检查**
- 是否有确认偏误（只选支持自己的证据）？
- 是否有幸存者偏差（只看到成功案例）？
- 是否有锚定效应（被某个数字/案例框住）？
- 是否有事后诸葛亮（事后看理所当然）？

**3. 信息盲区检查**
- 哪些重要信息被遗漏？
- 哪些视角被忽略？
- 是否存在"站着说话不腰疼"的问题？

**4. 合规风险关联**
- 合规检查发现的风险点是否暗示了论证偏见？
- 是否有"过度简化复杂问题"的风险？

输出格式（Markdown，直接输出，不要用代码块包裹）：

## 逻辑审查结果

### 1. 因果逻辑
✅/❌ [具体发现及修正建议]

### 2. 认知偏见
✅/❌ [具体发现及修正建议]

### 3. 信息盲区
✅/❌ [具体发现及修正建议]

### 4. 合规风险关联
✅/❌ [具体发现及修正建议]

## 审查评分
**逻辑健全度**：[1-10分]
**偏见风险等级**：[低/中/高]

## 修正建议汇总
（列出最需要修正的2-3个问题及具体改法）"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 150:
                    issues.append("逻辑审查内容过少，至少需要150字")
                if "逻辑" not in response and "因果" not in response:
                    issues.append("缺少因果逻辑检查")
                if "偏见" not in response:
                    issues.append("缺少认知偏见检查")
                if "评分" not in response and "健全度" not in response:
                    issues.append("缺少逻辑审查评分")
                if "✅" not in response and "❌" not in response:
                    issues.append("缺少逐项检查标记（✅/❌）")
                return issues

        else:  # synthesis
            # ============================================================
            # debate_4：综合辩证视角（基于所有前置分析 → 超越非此即彼的综合框架）
            # ============================================================
            # 知识注入：writing（行文规范）+ topic（选题定位/差异化方法）
            knowledge_ctx = self._knowledge.get_context(["writing", "topic"])

            # ── 读取 debate_1/2/3 的结果，形成完整递进上下文
            stance_raw = self._results_cache.get("debate_1", "")
            pros_cons_raw = self._results_cache.get("debate_2", "")
            bias_raw = self._results_cache.get("debate_3", "")

            # 灵感上下文
            inspiration_hint = ""
            if audience_str:
                inspiration_hint += f"目标受众：{audience_str}\n"
            if gap:
                inspiration_hint += f"市场空白点：{gap}\n"

            debate_hint = "### 润色方向提示\n" + inspiration_hint if inspiration_hint else ""

            system_prompt = """你是一位知乎深度思考者，擅长在正反对立之上构建"第三视角"的综合分析框架。

## 核心能力
1. 超越二元对立：不满足于"要么A要么B"，找到C、D甚至更多可能
2. 灰度思维：承认复杂性，不同情境下不同选择都有合理性
3. 实用升华：把哲学思辨落地为可操作的建议
4. 延伸思考：留下让人"还想继续聊"的问题

## 知乎综合分析质量标准
✅ 综合框架名称：一个能让人"嗯，说得对"的精辟概括
✅ 核心洞察：最深刻的那句话，能被截图传播
✅ 灰度思维：承认不同选择的合理性和局限（不是和稀泥）
✅ 实用建议：给读者一个清晰的行动指南（不是"见仁见智"）
✅ 延伸思考：一个能引发评论区讨论的好问题

## 知乎内容红线
- 禁止医疗效果承诺、金融收益暗示
- 禁止最高级词汇（最、第一、唯一）
- 禁止外部引流话术"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}生成综合辩证视角

### 前置分析结果

**多立场分析（节选）：**
{stance_raw.strip()[:400] if stance_raw else "（暂无多立场分析结果）"}

**正反方论据（节选）：**
{pros_cons_raw.strip()[:400] if pros_cons_raw else "（暂无正反方论据结果）"}

**逻辑漏洞与偏见检测（节选）：**
{bias_raw.strip()[:400] if bias_raw else "（暂无偏见检测结果）"}

{debate_hint}

### 参考知识（AI成文规范 + 选题定位）
{knowledge_ctx}

请基于以上所有分析，设计一个超越非此即彼的综合辩证框架：

1. **综合框架名称**（一句话概括，简洁有力，让人"嗯，说得对"）
2. **核心洞察**（最深刻的那句话，能被截图传播）
3. **灰度思维**（承认复杂性：不同情境下不同选择的合理性）
4. **实用建议**（给读者的具体行动指南，不能是"见仁见智"）
5. **延伸思考**（一个能引发评论区讨论的好问题）

输出格式（Markdown，直接输出，不要用代码块包裹）：

### 综合框架
[框架名称和一句话解释]

### 核心洞察
[最深刻的观点，适合截图传播]

### 灰度思维
[承认复杂性的表述]

### 实用建议
[给读者的行动指南]

### 延伸思考
[引发进一步讨论的问题]"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 150:
                    issues.append("综合辩证视角内容过少，至少需要150字")
                if "综合" not in response and "框架" not in response:
                    issues.append("缺少综合框架设计")
                if "灰度" not in response and "复杂" not in response:
                    issues.append("缺少灰度思维（承认复杂性）")
                if "建议" not in response:
                    issues.append("缺少实用建议")
                if "思考" not in response and "问题" not in response:
                    issues.append("缺少延伸思考")
                return issues

        return self.llm_generate_with_review(
            unit_id=item["id"],
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            review_fn=review_fn,
            max_tokens=3000,
        )

    def merge_results(self, ctx: ZhihuContext) -> MergeOutput:
        output_file = self.output_dir / "debate_result.md"
        from datetime import datetime

        sections = []
        item_labels = {
            "debate_1": "🎭 多立场分析",
            "debate_2": "⚖️ 正反方论据",
            "debate_3": "🔍 逻辑漏洞与偏见检测",
            "debate_4": "🌐 综合辩证视角",
        }
        for unit_id, label in item_labels.items():
            content = self._results_cache.get(unit_id, "")
            sections.append(f"## {label}\n\n{content if content else '（本单元未成功生成）'}\n")

        report = f"""# 观点辩证思考报告
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}
主题：{ctx.topic}

{'---'.join(sections)}
---
*由灵感引擎自动生成*
"""
        output_file.write_text(report, encoding="utf-8")

        # ── 提取结构化数据，供下游 PublishStage 使用 ──────────────
        structured: dict = {}

        # === debate_1：多立场分析（JSON结构）===
        stance_raw = self._results_cache.get("debate_1", "").strip()
        if stance_raw:
            parsed = parse_json(stance_raw)
            if parsed.ok and isinstance(parsed.data, dict):
                structured["stances"] = parsed.data.get("stances", [])
                structured["hidden_insight"] = parsed.data.get("hidden_insight", "")
            else:
                structured["stances"] = []
                structured["stance_text"] = stance_raw
        else:
            structured["stances"] = []

        # === debate_2：正反方论据（Markdown文本）===
        structured["pros_cons_text"] = self._results_cache.get("debate_2", "").strip()

        # === debate_3：逻辑漏洞与偏见检测（Markdown文本）===
        structured["bias_report"] = self._results_cache.get("debate_3", "").strip()

        # === debate_4：综合辩证视角（Markdown文本）===
        structured["synthesis_text"] = self._results_cache.get("debate_4", "").strip()

        # === 综合文本：供下游直接引用的辩证分析全文 ===
        debate_text = "\n\n".join(
            self._results_cache.get(uid, "") for uid in ["debate_1", "debate_2", "debate_3", "debate_4"]
        ).strip()
        structured["debate_text"] = debate_text

        return MergeOutput(
            path=str(output_file),
            checksum=report[:100],
            data=structured,
        )
