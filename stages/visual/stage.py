"""
视觉设计模块
功能：视觉策略分析 → 思维导图 → 流程/对比图 → 视觉叙事整合
增强：
  - 充分消费 DebateStage 的 stances/pros_cons_text/bias_report/synthesis_text/debate_text
  - 充分消费 PolishStage 的 polished_text/compliance_report/summary
  - 充分消费 OutlineStage 的 main_outline/points/logic_chain/outline_text
  - 充分消费 InspirationStage 的 audience/angles/gap/differentiation
  - 4个工作单元形成递进链条（视觉策略 → 思维导图 → 流程/对比图 → 视觉叙事整合）
  - 差异化知识注入（visual+writing / visual+topic / visual+compliance / visual+writing）
  - merge_results 输出精细化结构字段供 PublishStage 使用
"""
from pathlib import Path
from typing import List
from foundation.planning.stage import StageRunner, ZhihuContext, MergeOutput
from foundation.skills.knowledge_loader import KnowledgeLoader


class VisualStage(StageRunner):
    """视觉设计Stage"""

    def __init__(self, agent_dir: Path):
        super().__init__(agent_dir)
        self._knowledge = KnowledgeLoader(agent_dir)

    def stage_name(self) -> str:
        return "视觉设计"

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
        debate = ctx.debate_result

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

        # ── 从辩证阶段读取结构化数据
        stances = debate.get("stances", [])
        pros_cons_text = debate.get("pros_cons_text", "")
        bias_report = debate.get("bias_report", "")
        synthesis_text = debate.get("synthesis_text", "")
        debate_text = debate.get("debate_text", "")

        return [
            {
                "id": "visual_1",
                "task": "strategy",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "angles": angles,
                "gap": gap,
                "differentiation": differentiation,
                "main_outline": main_outline,
                "points": points,
                "logic_chain": logic_chain,
                "outline_text": outline_text,
                "polished_text": polished_text,
                "compliance_report": compliance_report,
                "stances": stances,
                "pros_cons_text": pros_cons_text,
                "bias_report": bias_report,
                "desc": "视觉策略分析",
            },
            {
                "id": "visual_2",
                "task": "mindmap",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "main_outline": main_outline,
                "points": points,
                "logic_chain": logic_chain,
                "stances": stances,
                "desc": "思维导图生成",
            },
            {
                "id": "visual_3",
                "task": "flowchart",
                "topic": topic,
                "target_type": target_type,
                "polished_text": polished_text,
                "pros_cons_text": pros_cons_text,
                "desc": "流程/对比图生成",
            },
            {
                "id": "visual_4",
                "task": "narrative",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "gap": gap,
                "polished_text": polished_text,
                "synthesis_text": synthesis_text,
                "compliance_report": compliance_report,
                "desc": "视觉叙事整合",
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

        if task == "strategy":
            # ============================================================
            # visual_1：视觉策略分析（基于全部上游数据 → 确定视觉设计方案）
            # ============================================================
            # 知识注入：visual（可视化规范）+ writing（排版技巧）
            knowledge_ctx = self._knowledge.get_context(["visual", "writing"])

            # ── 组装上游上下文
            polished_text = item.get("polished_text", "")
            main_outline = item.get("main_outline", "")
            points = item.get("points", [])
            logic_chain = item.get("logic_chain", "")
            compliance_report = item.get("compliance_report", "")
            stances = item.get("stances", [])
            pros_cons_text = item.get("pros_cons_text", "")
            bias_report = item.get("bias_report", "")

            # 内容概要上下文
            content_block = ""
            if polished_text:
                content_block = f"**正文摘要（前600字）：**\n{polished_text.strip()[:600]}\n\n"
            elif main_outline:
                content_block = f"**主大纲结构：**\n{main_outline.strip()[:400]}\n\n"

            # 结构上下文
            structure_block = ""
            if main_outline:
                structure_block = f"**大纲结构（节选）：**\n{main_outline.strip()[:300]}\n\n"
            points_str = self._fmt_points(points)
            if points_str:
                structure_block += f"**核心论点：**\n{points_str}\n\n"
            if logic_chain:
                structure_block += f"**逻辑链（节选）：**\n{logic_chain.strip()[:200]}\n"

            # 辩证分析上下文
            debate_block = ""
            if stances:
                stance_names = [s.get("name", "") for s in stances[:5] if isinstance(s, dict)]
                if stance_names:
                    debate_block = f"**已识别的立场：**{'、'.join(stance_names)}\n\n"
            if pros_cons_text:
                debate_block += f"**正反方论据（节选前200字）：**\n{pros_cons_text.strip()[:200]}\n\n"
            if bias_report:
                debate_block += f"**偏见检测结果（节选前200字）：**\n{bias_report.strip()[:200]}\n"

            # 合规上下文
            compliance_block = ""
            if compliance_report:
                compliance_block = f"**合规检查报告（节选）：**\n{compliance_report.strip()[:300]}\n\n"

            # 灵感上下文
            inspiration_block = ""
            if audience_str:
                inspiration_block += f"**目标受众：**\n{audience_str}\n\n"
            if angles_str:
                inspiration_block += f"**推荐切入角度：**\n{angles_str}\n\n"
            if gap:
                inspiration_block += f"**市场空白点：**\n{gap}\n"

            system_prompt = """你是一位知乎内容视觉策略师，擅长根据内容特点和受众需求，制定最优的可视化方案。

## 核心能力
1. 内容类型判断：根据话题性质判断适合哪种可视化类型（思维导图/流程图/对比表/时间线/数据图）
2. 受众视觉偏好分析：不同受众群体对不同视觉形式的接受度差异
3. 知乎平台适配：知乎支持的视觉格式、最佳放置位置、手机端适配
4. 合规视觉检查：配图合规、图表不含敏感信息、Mermaid语法规范

## 知乎视觉策略质量标准
✅ 每种图表都有明确的放置位置和目的（不是为了图而图）
✅ 思维导图：用于全局认知，放在文章开头或结尾
✅ 流程图：用于步骤/决策，放在对应章节
✅ 对比表格：用于方案对比，放在需要对比的章节
✅ 数据图表：用于数据支撑，放在有数据论据的章节
✅ 配图建议：基于受众画像推荐配图类型
✅ 排版节奏：视觉元素与文字的穿插策略

## 知乎内容红线
- 禁止配图包含水印/二维码/联系方式
- 禁止图表包含敏感数据
- 禁止使用过大的图表（手机端不可读）"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}制定视觉设计策略

{content_block if content_block else ""}
{structure_block if structure_block else ""}
{debate_block if debate_block else ""}
{compliance_block if compliance_block else ""}
{inspiration_block if inspiration_block else ""}

### 参考知识（可视化规范 + 排版技巧）
{knowledge_ctx}

请基于上方内容和分析，制定完整的视觉设计策略：

**1. 内容类型判断**
- 这篇内容属于什么类型（干货文/经验文/避坑文/观点文/对比分析文）？
- 什么类型的可视化最适合这种内容类型？

**2. 视觉元素规划**（至少规划3个视觉元素）
对每个视觉元素说明：
- 类型（思维导图/流程图/对比表/数据图/配图建议）
- 目的（为什么这里需要这个视觉元素）
- 建议放置位置（开头/某章节/结尾）
- 核心内容（图表应该包含什么信息）
- 受众价值（目标读者从中获得什么）

**3. 排版节奏设计**
- 视觉元素与正文的穿插位置
- 加粗策略（哪些观点需要加粗，约5-8个加粗点）
- 引用块使用建议（哪些金句/数据适合用引用块）
- 分割线使用建议（章节之间的视觉分隔）

**4. 配图建议**（2-3张配图）
- 配图类型和风格
- 配图位置
- 配图目的

输出格式（JSON，直接输出，不要用代码块包裹）：
{{
    "content_type": "内容类型判断",
    "visual_elements": [
        {{
            "type": "思维导图/流程图/对比表/数据图/配图",
            "purpose": "目的说明",
            "placement": "建议位置",
            "core_content": "核心内容描述",
            "audience_value": "受众价值"
        }}
    ],
    "typography": {{
        "bold_strategy": "加粗策略描述",
        "quote_blocks": "引用块使用建议",
        "dividers": "分割线使用建议"
    }},
    "image_suggestions": [
        {{
            "type": "配图类型",
            "style": "风格描述",
            "placement": "位置",
            "purpose": "目的"
        }}
    ]
}}"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 100:
                    issues.append("视觉策略内容过少，至少需要100字")
                if "visual_elements" not in response and "视觉" not in response:
                    issues.append("缺少视觉元素规划")
                if "排版" not in response and "typography" not in response:
                    issues.append("缺少排版节奏设计")
                if "配图" not in response and "image" not in response:
                    issues.append("缺少配图建议")
                return issues

        elif task == "mindmap":
            # ============================================================
            # visual_2：思维导图生成（基于大纲+论点+立场 → 全局认知图）
            # ============================================================
            # 知识注入：visual（Mermaid语法规范）+ topic（内容类型/差异化）
            knowledge_ctx = self._knowledge.get_context(["visual", "topic"])

            # ── 读取 visual_1 的视觉策略结果
            strategy_raw = self._results_cache.get("visual_1", "")

            # ── 组装内容上下文
            main_outline = item.get("main_outline", "")
            points = item.get("points", [])
            logic_chain = item.get("logic_chain", "")
            stances = item.get("stances", [])

            # 大纲结构
            outline_block = ""
            if main_outline:
                outline_block = f"**主大纲结构：**\n{main_outline.strip()[:500]}\n\n"
            points_str = self._fmt_points(points)
            if points_str:
                outline_block += f"**核心论点：**\n{points_str}\n\n"
            if logic_chain:
                outline_block += f"**逻辑链（节选）：**\n{logic_chain.strip()[:300]}\n"

            # 立场信息（用于思维导图的多视角分支）
            stance_block = ""
            if stances:
                stance_parts = []
                for s in stances[:5]:
                    if isinstance(s, dict):
                        name = s.get("name", "")
                        viewpoint = s.get("viewpoint", "")
                        stance_parts.append(f"- **{name}**：{viewpoint}")
                if stance_parts:
                    stance_block = f"**不同立场视角：**\n" + "\n".join(stance_parts) + "\n"

            system_prompt = """你是一位知乎内容可视化专家，擅长用思维导图呈现文章的全局认知结构。

## 核心能力
1. 结构提取：从大纲和论点中提取最核心的层级关系
2. 分支设计：一级分支3-7个，二级分支2-4个，层次清晰
3. 关键词凝练：节点文字控制在10字以内，用关键词而非长句
4. 多视角整合：将不同立场/角度整合到同一张思维导图中

## 知乎思维导图质量标准
✅ 中心节点是主题（简短有力，不超过10字）
✅ 一级分支3-7个，对应文章主要章节/角度
✅ 二级分支2-4个，对应核心论点/要点
✅ 层级不超过4层
✅ 节点文字控制在10字以内
✅ 分支命名有逻辑，能让人"光看图就懂文章结构"
✅ Mermaid语法正确，知乎可渲染

## Mermaid语法规范
- 使用mindmap语法
- root((中心主题))
- 分支用缩进表示层级
- 禁止使用特殊字符（如括号、引号等需转义）
- 节点ID不能重复"""

            user_prompt = f"""## 任务：为「{topic}」生成知乎{target_type}的Mermaid思维导图

### 上一步视觉策略分析
{strategy_raw.strip()[:400] if strategy_raw else "（视觉策略暂未生成，请基于内容独立设计）"}

### 内容结构（思维导图需与此对齐）
{outline_block if outline_block else "（暂无大纲结构，请基于主题独立设计）"}

{stance_block if stance_block else ""}

### 参考知识（可视化规范 + 内容类型）
{knowledge_ctx}

请生成一张完整的Mermaid思维导图，要求：

1. **中心节点**：文章主题（简短有力，不超过10字）
2. **一级分支**（3-7个）：对应文章的主要章节/角度
3. **二级分支**（每条2-4个）：对应核心论点/要点
4. **三级分支**（可选）：关键细节/案例关键词
5. 如有不同立场视角，用独立分支呈现

输出格式：
```mermaid
mindmap
  root((主题))
    分支1
      子节点1
      子节点2
    分支2
      子节点3
    ...
```"""

            def review_fn(response: str) -> list:
                issues = []
                if "```mermaid" not in response:
                    issues.append("缺少Mermaid代码块")
                if "mindmap" not in response:
                    issues.append("缺少mindmap语法声明")
                if len(response.strip()) < 80:
                    issues.append("思维导图内容过少，至少需要3个一级分支")
                # 检查分支数量
                lines = response.split("\n")
                indent4_lines = [l for l in lines if l.startswith("    ") and not l.startswith("      ") and l.strip()]
                if len(indent4_lines) < 3:
                    issues.append("一级分支数量不足，至少需要3个")
                return issues

        elif task == "flowchart":
            # ============================================================
            # visual_3：流程/对比图生成（基于润色文本+正反方论据 → 流程/对比可视化）
            # ============================================================
            # 知识注入：visual（Mermaid语法+表格规范）+ compliance（合规约束）
            knowledge_ctx = self._knowledge.get_context(["visual", "compliance"])

            # ── 读取 visual_1 的视觉策略 + visual_2 的思维导图
            strategy_raw = self._results_cache.get("visual_1", "")
            mindmap_raw = self._results_cache.get("visual_2", "")

            # ── 组装内容上下文
            polished_text = item.get("polished_text", "")
            pros_cons_text = item.get("pros_cons_text", "")

            # 正文上下文
            content_hint = ""
            if polished_text:
                content_hint = f"**正文摘要（前500字）：**\n{polished_text.strip()[:500]}\n\n"

            # 正反方论据（适合做对比表或流程图）
            debate_hint = ""
            if pros_cons_text:
                debate_hint = f"**正反方论据（节选前400字）：**\n{pros_cons_text.strip()[:400]}\n\n"

            system_prompt = """你是一位知乎内容可视化专家，擅长生成流程图、对比图和时间线。

## 核心能力
1. 流程图设计：将步骤/决策/因果逻辑转为清晰的Mermaid流程图
2. 对比表格设计：将正反方/多方案对比转为Markdown对比表
3. 图表类型判断：根据内容特点选择最适合的可视化形式
4. 合规图表检查：确保图表不含敏感信息、联系方式等

## 知乎图表质量标准
✅ 流程图：步骤不超过8个主节点，判断不超过3个分支
✅ 对比表：维度清晰，关键差异加粗，行列对齐
✅ 每个图表都有明确的"看图价值"——读者能从图中获得比文字更直观的理解
✅ Mermaid语法正确，知乎可渲染
✅ 节点文字简洁（流程图节点不超过15字）

## Mermaid流程图语法规范
- 方向：TD(上下)/LR(左右)
- [] 矩形（普通步骤）
- () 圆角矩形（开始/结束）
- {} 菱形（判断）
- --> 实线箭头 / -.-> 虚线箭头
- -->|标签| 带标签箭头

## 对比表格规范
- 表头清晰，说明对比维度
- 关键差异用**加粗**标注
- 适合知乎直接复制使用"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}生成流程图和/或对比表格

### 上一步视觉策略分析
{strategy_raw.strip()[:300] if strategy_raw else "（视觉策略暂未生成）"}

### 上一步思维导图（供参考逻辑结构）
{mindmap_raw.strip()[:300] if mindmap_raw else "（思维导图暂未生成）"}

{content_hint}
{debate_hint}

### 参考知识（可视化规范 + 合规约束）
{knowledge_ctx}

请根据内容特点，生成1-2个适合的可视化图表：

**选择标准：**
- 如果内容有步骤/流程/决策逻辑 → 生成流程图
- 如果内容有方案对比/正反方论据 → 生成对比表格
- 如果两者都有 → 都生成

**流程图要求：**
- 步骤不超过8个主节点
- 判断节点用菱形{{}}
- 添加连接词说明
- 考虑分支和异常情况

**对比表格要求：**
- 表头清晰，3-5个对比维度
- 关键差异加粗
- 行列对齐，格式美观

输出格式（直接输出，Mermaid用代码块，表格用Markdown）："""

            def review_fn(response: str) -> list:
                issues = []
                has_mermaid = "```mermaid" in response
                has_table = "|" in response and "---" in response
                if not has_mermaid and not has_table:
                    issues.append("缺少可视化内容（需要Mermaid流程图或Markdown对比表格）")
                if has_mermaid:
                    if "flowchart" not in response and "graph" not in response:
                        issues.append("Mermaid流程图缺少flowchart/graph声明")
                if len(response.strip()) < 50:
                    issues.append("输出内容过少")
                return issues

        else:  # narrative
            # ============================================================
            # visual_4：视觉叙事整合（基于所有前置视觉+内容 → 完整视觉叙事方案）
            # ============================================================
            # 知识注入：visual（可视化规范）+ writing（行文规范）
            knowledge_ctx = self._knowledge.get_context(["visual", "writing"])

            # ── 读取 visual_1/2/3 的结果，形成完整递进上下文
            strategy_raw = self._results_cache.get("visual_1", "")
            mindmap_raw = self._results_cache.get("visual_2", "")
            flowchart_raw = self._results_cache.get("visual_3", "")

            # ── 上游核心内容
            polished_text = item.get("polished_text", "")
            synthesis_text = item.get("synthesis_text", "")
            compliance_report = item.get("compliance_report", "")

            # ── 灵感上下文
            inspiration_hint = ""
            if audience_str:
                inspiration_hint += f"目标受众：{audience_str}\n"
            if gap:
                inspiration_hint += f"市场空白点：{gap}\n"

            system_prompt = """你是一位知乎内容排版与视觉叙事专家，擅长将文字和视觉元素编排成流畅的阅读体验。

## 核心能力
1. 视觉叙事设计：视觉元素与文字的节奏编排（图-文-图-文的穿插策略）
2. 排版优化：段落长度、加粗策略、引用块、分割线的精确定位
3. 封面图方案：知乎专栏文章/回答的视觉开场设计
4. 合规视觉审查：确保所有视觉元素符合知乎规范

## 知乎排版与视觉叙事质量标准
✅ 开头3行必须有视觉冲击力（加粗核心观点/引用块标注金句）
✅ 视觉元素与正文穿插，每3-5段出现一个视觉锚点
✅ 加粗点5-8个，分布在关键观点上
✅ 引用块用于金句/数据/他人观点，2-3处最佳
✅ 分割线---用于大章节之间，不超过3条
✅ 配图与内容高度匹配，每张图都有存在理由
✅ 手机端友好：段落不超过8行，图表大小适中

## 知乎内容红线
- 禁止配图包含水印/二维码/联系方式
- 禁止使用超过3个分割线（视觉疲劳）
- 禁止大段加粗（影响阅读体验）
- 禁止图表包含敏感信息或违禁词"""

            # 组装合规上下文
            compliance_block = ""
            if compliance_report:
                compliance_report_text = compliance_report.strip()[:200]
                compliance_block = "\n**合规检查提醒（节选）：**\n" + compliance_report_text + "\n"

            # 预提取含换行符的变量（Python≤3.11 f-string表达式不允许反斜杠）
            synthesis_block = ""
            if synthesis_text:
                synthesis_block = "### 综合辩证视角（节选）\n" + synthesis_text.strip()[:200] + "\n"
            visual_hint = ""
            if inspiration_hint:
                visual_hint = "### 润色方向提示\n" + inspiration_hint

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}设计完整的视觉叙事方案

### 前置视觉分析结果

**视觉策略分析（节选）：**
{strategy_raw.strip()[:300] if strategy_raw else "（视觉策略暂未生成）"}

**思维导图（节选）：**
{mindmap_raw.strip()[:200] if mindmap_raw else "（思维导图暂未生成）"}

**流程/对比图（节选）：**
{flowchart_raw.strip()[:200] if flowchart_raw else "（流程/对比图暂未生成）"}

### 正文参考（节选前400字）
{polished_text.strip()[:400] if polished_text else "（暂无正文内容）"}

{synthesis_block}

{visual_hint}
{compliance_block}

### 参考知识（可视化规范 + 行文规范）
{knowledge_ctx}

请设计一个完整的视觉叙事整合方案：

**1. 视觉叙事节奏**（从开头到结尾的图文穿插策略）
- 开头（第1-3段）：如何视觉化开场
- 正文（每3-5段）：视觉锚点的放置策略
- 结尾（最后2-3段）：视觉化收尾

**2. 精确排版指令**
- 哪些观点需要加粗（列出5-8个加粗点）
- 哪些金句/数据需要用引用块
- 哪些章节之间需要分割线
- 段落长度控制建议

**3. 配图具体方案**（2-3张配图的详细说明）
- 配图1：类型/风格/内容/位置
- 配图2：类型/风格/内容/位置

**4. 封面图方案**（如果是专栏文章）
- 封面图风格/色调/元素建议

输出格式（Markdown，直接输出，不要用代码块包裹）：

### 视觉叙事节奏
[从开头到结尾的图文穿插策略]

### 排版指令
**加粗点**：[列出5-8个需要加粗的观点]
**引用块**：[列出2-3处需要引用块的位置]
**分割线**：[列出章节分割位置]

### 配图方案
1. [配图1详细说明]
2. [配图2详细说明]

### 封面图方案
[封面图设计建议]"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 150:
                    issues.append("视觉叙事方案内容过少，至少需要150字")
                if "叙事" not in response and "节奏" not in response:
                    issues.append("缺少视觉叙事节奏设计")
                if "加粗" not in response:
                    issues.append("缺少排版指令（加粗点规划）")
                if "配图" not in response and "图片" not in response:
                    issues.append("缺少配图方案")
                return issues

        return self.llm_generate_with_review(
            unit_id=item["id"],
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            review_fn=review_fn,
            max_tokens=2500,
        )

    def merge_results(self, ctx: ZhihuContext) -> MergeOutput:
        output_file = self.output_dir / "visual_result.md"
        from datetime import datetime

        sections = []
        item_labels = {
            "visual_1": "🎨 视觉策略分析",
            "visual_2": "🧠 思维导图（Mermaid）",
            "visual_3": "📊 流程图 / 对比表格",
            "visual_4": "📖 视觉叙事整合方案",
        }
        for unit_id, label in item_labels.items():
            content = self._results_cache.get(unit_id, "")
            sections.append(f"## {label}\n\n{content if content else '（本单元未成功生成）'}\n")

        report = f"""# 视觉设计报告
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}
主题：{ctx.topic}

> 提示：下方 Mermaid 代码块可在 Typora、VSCode Preview、知乎编辑器等工具中直接渲染。

{'---'.join(sections)}
---
*由灵感引擎自动生成*
"""
        output_file.write_text(report, encoding="utf-8")

        # ── 提取结构化数据，供下游 PublishStage 使用 ──────────────
        structured: dict = {}

        # === visual_1：视觉策略分析（JSON结构）===
        strategy_raw = self._results_cache.get("visual_1", "").strip()
        structured["visual_strategy"] = strategy_raw

        # === visual_2：思维导图（Mermaid代码块）===
        mindmap_text = self._results_cache.get("visual_2", "").strip()
        structured["mindmap"] = mindmap_text

        # === visual_3：流程图/对比表（混合格式）===
        flowchart_text = self._results_cache.get("visual_3", "").strip()
        structured["flowchart"] = flowchart_text

        # === visual_4：视觉叙事整合（Markdown文本）===
        narrative_text = self._results_cache.get("visual_4", "").strip()
        structured["visual_narrative"] = narrative_text

        # === 综合文本：供下游直接引用的视觉设计全文 ===
        visual_text = "\n\n".join(
            self._results_cache.get(uid, "") for uid in ["visual_1", "visual_2", "visual_3", "visual_4"]
        ).strip()
        structured["visual_text"] = visual_text

        return MergeOutput(
            path=str(output_file),
            checksum=report[:100],
            data=structured,
        )
