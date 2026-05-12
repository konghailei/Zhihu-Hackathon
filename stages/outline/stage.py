"""
结构化梳理模块
功能：自动生成知乎风格层级大纲 + 接入选题定位+AI成文知识
增强：
  - 充分消费 InspirationStage 输出的 audience/angles/gap/trends_text
  - 3个工作单元形成递进链条（主大纲 → 论点扩展 → 逻辑链）
  - 差异化知识注入（writing+topic / writing+compliance / writing+topic）
  - merge_results 输出精细化结构字段供 PolishStage 使用
"""
from pathlib import Path
from typing import List
from foundation.planning.stage import StageRunner, ZhihuContext, MergeOutput
from foundation.skills import parse_json
from foundation.skills.knowledge_loader import KnowledgeLoader


class OutlineStage(StageRunner):
    """结构化梳理Stage"""

    def __init__(self, agent_dir: Path):
        super().__init__(agent_dir)
        self._knowledge = KnowledgeLoader(agent_dir)

    def stage_name(self) -> str:
        return "结构化梳理"

    def list_work_items(self, ctx: ZhihuContext) -> List[dict]:
        insp = ctx.inspiration_result
        # ── 优先用灵感阶段提取的最佳标题
        selected = insp.get("selected_title", "").strip()
        topic = selected or ctx.topic or "职场成长"
        target_type = ctx.target_type or "回答"

        # ── 从灵感阶段读取结构化输出，传给 process_one
        audience = insp.get("audience", {})
        angles = insp.get("angles", [])
        gap = insp.get("gap", "")
        trends_text = insp.get("trends_text", "")
        differentiation = insp.get("differentiation", "")

        return [
            {
                "id": "outline_1",
                "task": "main_outline",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "angles": angles,
                "gap": gap,
                "trends_text": trends_text,
                "differentiation": differentiation,
                "desc": "生成主大纲",
            },
            {
                "id": "outline_2",
                "task": "expand_points",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "angles": angles,
                "gap": gap,
                "desc": "扩展论点论据",
            },
            {
                "id": "outline_3",
                "task": "logic_chain",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "trends_text": trends_text,
                "desc": "梳理逻辑链",
            },
        ]

    # ── 辅助：将 audience dict 格式化为 prompt 可读字符串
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

    # ── 辅助：将 angles list 格式化为 prompt 可读字符串
    @staticmethod
    def _fmt_angles(angles: list) -> str:
        if not angles:
            return ""
        parts = []
        for a in angles[:5]:
            if isinstance(a, dict):
                name = a.get("name", "")
                reason = a.get("reason", "")
                hook = a.get("example_hook", "")
                line = f"- **{name}**：{reason}"
                if hook:
                    line += f"\n  示例开头：{hook}"
                parts.append(line)
        return "\n".join(parts)

    def process_one(self, item: dict, ctx: ZhihuContext) -> dict:
        topic = item["topic"]
        task = item["task"]
        target_type = item.get("target_type", "回答")

        # ── 读取灵感阶段传入的结构化信息
        audience_str = self._fmt_audience(item.get("audience", {}))
        angles_str = self._fmt_angles(item.get("angles", []))
        gap = item.get("gap", "")
        trends_text = item.get("trends_text", "")
        differentiation = item.get("differentiation", "")

        if task == "main_outline":
            # ── 知识注入：writing（行文规范） + topic（内容赛道/差异化）
            knowledge_ctx = self._knowledge.get_context(["writing", "topic"])

            # ── 组装灵感上下文摘要
            inspiration_summary = ""
            if audience_str:
                inspiration_summary += f"**目标受众：**\n{audience_str}\n\n"
            if angles_str:
                inspiration_summary += f"**灵感阶段推荐的切入角度：**\n{angles_str}\n\n"
            if gap:
                inspiration_summary += f"**市场空白点（你的差异化机会）：**\n{gap}\n\n"
            if differentiation:
                inspiration_summary += f"**差异化策略：**\n{differentiation}\n\n"
            if trends_text:
                # 只取前300字，避免 prompt 过长
                inspiration_summary += f"**热点趋势参考（节选）：**\n{trends_text[:300]}\n"

            system_prompt = """你是一位知乎深度内容创作者，专注于构建有说服力、有血肉的文章大纲。

## 核心能力
1. 知乎爆款结构设计（开头钩子 → 层次分明的论点 → 总结升华）
2. 内容类型判断（干货文/经验文/避坑文/观点文 → 对应不同大纲结构）
3. 受众痛点嵌入（让每个章节都对应目标读者的实际痛点）
4. 去AI腔大纲（不是"首先其次最后"套模板，而是有个性、有情感的结构）

## 知乎大纲质量标准
✅ 开头有明确钩子（悬念/共鸣/反常识/数据冲击）
✅ 3-4个核心章节，每章有独立观点，不重叠
✅ 每章节标题能让人"光看标题就想点进来"
✅ 有收藏价值（干货/方法论/清单/模板）
✅ 结尾设计互动引导（自然提问，非诱导互动）

## 知乎内容红线
- 禁止医疗效果承诺、金融收益暗示
- 禁止最高级词汇（最、第一、唯一）
- 禁止外部引流话术"""

            user_prompt = f"""## 任务：为「{topic}」生成知乎{target_type}大纲

### 灵感阶段分析结果（必须基于此设计大纲）
{inspiration_summary if inspiration_summary else "（灵感阶段暂无结构化结果，请根据话题独立设计）"}

### 参考知识（AI成文规范 + 选题定位）
{knowledge_ctx}

请生成一份完整的知乎{target_type}大纲。

**大纲设计要求：**
1. 内容类型选择：根据话题性质选择干货文/经验文/避坑文/观点文（说明选择原因）
2. 开头钩子：必须设计明确的钩子类型（悬念型/痛点共鸣型/反常识型/数据型），并给出示例内容
3. 章节设计：3-4个主章节，每章节需说明：
   - 小标题（能引发兴趣的标题，非"第一点/第二点"）
   - 章节核心观点（一句话）
   - 支撑内容提示（举什么例子、讲什么故事、给什么数据）
4. 结尾设计：互动引导问题（自然提问，非套路话术）

输出格式（Markdown，直接输出，不要用代码块包裹）：

## 内容类型
[选择的类型及原因]

## 开头钩子设计
**钩子类型**：[类型]
**示例开头**：[2-3句示例]

## 大纲结构

### [章节一标题]
- 核心观点：[一句话]
- 内容支撑：[具体素材/案例/数据方向]

### [章节二标题]
- 核心观点：[一句话]
- 内容支撑：[具体素材/案例/数据方向]

### [章节三标题]
- 核心观点：[一句话]
- 内容支撑：[具体素材/案例/数据方向]

（如有第四章节，继续补充）

## 结尾设计
**互动问题**：[自然提问，引导评论]"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 200:
                    issues.append("大纲内容过少，至少需要200字")
                if "##" not in response and "###" not in response:
                    issues.append("缺少Markdown章节结构（## 或 ###）")
                if "钩子" not in response and "开头" not in response:
                    issues.append("缺少开头钩子设计")
                if "核心观点" not in response and "内容支撑" not in response:
                    issues.append("缺少章节内容提示（核心观点/内容支撑）")
                return issues

        elif task == "expand_points":
            # ── 知识注入：writing（行文规范） + compliance（合规约束）
            # 论点扩展需要合规检查，避免生成违规素材
            knowledge_ctx = self._knowledge.get_context(["writing", "compliance"])

            # ── 注入 outline_1 的大纲结果，使论点与章节结构对齐
            outline_raw = self._results_cache.get("outline_1", "")
            outline_context = ""
            if outline_raw:
                # 截取前500字避免prompt过长
                outline_context = outline_raw.strip()[:500]

            # ── 受众痛点信息
            audience_block = ""
            if audience_str:
                audience_block = f"\n### 目标受众信息\n{audience_str}\n"
            if angles_str:
                audience_block += f"\n### 推荐切入角度\n{angles_str}\n"

            system_prompt = """你是一位知乎内容素材专家，擅长为文章章节提供有血有肉的论点和论据。

## 核心能力
- 论点设计：从读者痛点出发，而不是从框架出发
- 论据挖掘：真实案例优先（职场场景、生活细节、可量化数据）
- 去AI腔论据：避免"某研究表明"、"大量实验证实"等空洞说辞
- 例子要具体：有时间/数字/场景/人物，而不是"比如做工作"

## 论据质量标准
✅ 案例有具体场景（不是"有人曾经..."而是"一个工作5年的工程师..."）
✅ 数据用区间/约数（"大概60%"比"精确60.3%"更安全）
✅ 情绪有温度（愤怒/委屈/后悔/惊喜 等真实情绪词）
✅ 避免AI腔连接词（首先/其次/最后/因此/综上所述）"""

            user_prompt = f"""## 任务：为「{topic}」的{target_type}扩展论点论据
{audience_block}
### 上一步生成的主大纲（节选，论点需与章节对齐）
{outline_context if outline_context else "（主大纲暂未生成，请根据话题独立设计论点）"}

### 参考知识（AI成文规范 + 合规约束）
{knowledge_ctx}

请基于上方大纲章节，为每个章节设计3-5个有力论点。

**论点设计要求：**
- 每个论点必须对应目标受众的一个具体痛点（见上方受众信息）
- 论据要有具体场景，不要空洞陈述
- 例子优先用生活化/职场化场景，避免"比如说学习"这类废话
- 语言口语化，避免书面腔

输出格式（JSON，直接输出，不要用代码块包裹）：
{{
    "points": [
        {{
            "chapter": "对应的章节标题（简写）",
            "name": "论点名称",
            "claim": "核心观点（一句话，口语化）",
            "evidence": ["具体论据1（有细节）", "具体论据2（有细节）"],
            "example": "适合举的例子（有场景有细节，2-3句话）"
        }}
    ]
}}"""

            def review_fn(response: str) -> list:
                issues = []
                parsed = parse_json(response)
                if not parsed.ok:
                    issues.append("输出不是有效JSON格式")
                    return issues
                data = parsed.data
                if "points" not in data:
                    issues.append("缺少points字段")
                    return issues
                pts = data.get("points", [])
                if len(pts) < 3:
                    issues.append("论点数量不足，至少需要3个")
                for i, p in enumerate(pts[:5]):
                    if not isinstance(p, dict):
                        continue
                    if not p.get("evidence") or len(p.get("evidence", [])) < 2:
                        issues.append(f"第{i+1}个论点的论据不足，至少需要2条")
                        break
                    if not p.get("example"):
                        issues.append(f"第{i+1}个论点缺少example（举例）")
                        break
                return issues

        else:  # logic_chain
            # ── 知识注入：writing（行文规范）+ topic（内容类型/差异化）
            # 逻辑链是全文主线，需要成文规范和选题定位双重支撑
            knowledge_ctx = self._knowledge.get_context(["writing", "topic"])

            # ── 注入 outline_1 的大纲结果 + outline_2 的论点列表，使逻辑链贯穿全文
            outline_raw = self._results_cache.get("outline_1", "")
            points_raw = self._results_cache.get("outline_2", "")

            upstream_summary = ""
            if outline_raw:
                upstream_summary += f"**主大纲结构（节选）：**\n{outline_raw.strip()[:400]}\n\n"
            if points_raw:
                pts_parsed = parse_json(points_raw)
                if pts_parsed.ok and isinstance(pts_parsed.data, dict):
                    pts = pts_parsed.data.get("points", [])
                    if pts:
                        claims = [
                            f"- {p.get('name', '')}：{p.get('claim', '')}"
                            for p in pts[:5] if isinstance(p, dict)
                        ]
                        upstream_summary += f"**已扩展的核心论点：**\n" + "\n".join(claims) + "\n"

            # ── 受众信息
            audience_block = f"\n**目标受众：**\n{audience_str}\n" if audience_str else ""
            trends_block = f"\n**热点趋势参考：**\n{trends_text[:200]}\n" if trends_text else ""

            system_prompt = """你是一位知乎内容叙事专家，擅长设计有逻辑、有情感的文章主线。

## 核心能力
- 逻辑主线设计（让读者从开头到结尾都跟着走，不跑神）
- 起承转合节奏把控（起：引发兴趣 → 承：问题深入 → 转：反转/碰撞 → 合：升华）
- 开头钩子精雕（让读者在前3行就被吸引住）
- 反驳设计（知乎好内容需要回应质疑，体现思考深度）
- 结尾升华（不是"希望对你有帮助"，而是让读者有所感悟）

## 知乎叙事规律
- 好的知乎回答像一个迷你故事，有起伏，有情绪，有结论
- 转折点很关键：让人"嗯，没想到"才有记忆点
- 结尾金句要出自内容本身，不要强行煽情"""

            user_prompt = f"""## 任务：为「{topic}」的{target_type}梳理逻辑主线
{audience_block}{trends_block}
### 上游分析结果（大纲结构 + 核心论点）
{upstream_summary if upstream_summary else "（暂无上游结果，请根据话题独立设计）"}

### 参考知识（AI成文规范 + 选题定位）
{knowledge_ctx}

请为这篇知乎{target_type}设计一条清晰、有张力的逻辑主线。

**设计要求：**
1. 逻辑主线要一句话能说清（不超过30字）
2. 开头钩子要具体（给出完整的2-3句示例文字，不是描述）
3. 转折点要有冲突感（反常识/质疑/意外）
4. 结尾金句要有记忆点（简短有力，能被截图转发）

输出格式（直接输出，不要用代码块包裹）：

**逻辑主线**：（一句话，不超过30字）

**起**（开头钩子 - 直接给出2-3句示例文字）：
[示例文字，让读者感受到真实效果]

**承**（问题展开 - 层层递进的分析路径）：
- 第一层：[切入角度]
- 第二层：[深化]
- 第三层：[升华准备]

**转**（观点碰撞 - 可能的质疑及回应）：
质疑：[读者可能的反驳]
回应：[你的反击逻辑]

**合**（总结升华 - 结尾金句）：
[结尾金句，简短有力，能被截图传播]"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 200:
                    issues.append("逻辑链内容过少，至少需要200字")
                if "逻辑主线" not in response:
                    issues.append("缺少逻辑主线（一句话概括）")
                if "起" not in response or "承" not in response:
                    issues.append("缺少起承转合结构")
                if "转" not in response:
                    issues.append("缺少转折（观点碰撞）设计")
                if "合" not in response and "结尾" not in response:
                    issues.append("缺少结尾/合的设计")
                return issues

        return self.llm_generate_with_review(
            unit_id=item["id"],
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            review_fn=review_fn,
            max_tokens=2500,
        )

    def merge_results(self, ctx: ZhihuContext) -> MergeOutput:
        output_file = self.output_dir / "outline_result.md"
        from datetime import datetime

        sections = []
        item_labels = {
            "outline_1": "📋 知乎风格主大纲",
            "outline_2": "💡 论点论据扩展",
            "outline_3": "🔗 逻辑链梳理",
        }
        for unit_id, label in item_labels.items():
            content = self._results_cache.get(unit_id, "")
            sections.append(f"## {label}\n\n{content if content else '（本单元未成功生成）'}\n")

        report = f"""# 结构化梳理报告
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}
主题：{ctx.topic}

{'---'.join(sections)}
---
*由灵感引擎自动生成*
"""
        output_file.write_text(report, encoding="utf-8")

        # ── 提取结构化数据，供下游 PolishStage 使用 ──────────────
        structured: dict = {}

        # === outline_1：主大纲（Markdown文本）===
        main_outline = self._results_cache.get("outline_1", "").strip()
        structured["main_outline"] = main_outline

        # === outline_2：论点论据（JSON结构）===
        points_raw = self._results_cache.get("outline_2", "")
        if points_raw:
            pts_parsed = parse_json(points_raw)
            if pts_parsed.ok and isinstance(pts_parsed.data, dict):
                structured["points"] = pts_parsed.data.get("points", [])
                # 同时保留原始文本
                structured["points_text"] = points_raw.strip()
            else:
                structured["points"] = []
                structured["points_text"] = points_raw.strip()
        else:
            structured["points"] = []
            structured["points_text"] = ""

        # === outline_3：逻辑链（Markdown文本）===
        logic_chain = self._results_cache.get("outline_3", "").strip()
        structured["logic_chain"] = logic_chain

        # === 综合 outline_text：供下游直接引用的大纲全文（清洁版）===
        # 优先组合 main_outline + logic_chain（PolishStage最需要这两部分）
        # 不直接拼接原始 JSON 的 outline_2
        combined_parts = []
        if main_outline:
            combined_parts.append(main_outline)
        if logic_chain:
            combined_parts.append(f"---\n{logic_chain}")
        if structured.get("points_text"):
            combined_parts.append(f"---\n**论点扩展参考：**\n{structured['points_text']}")
        structured["outline_text"] = "\n\n".join(combined_parts)

        return MergeOutput(
            path=str(output_file),
            checksum=report[:100],
            data=structured,
        )
