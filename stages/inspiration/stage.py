"""
灵感激发模块
功能：基于热点/用户兴趣生成高流量选题
增强：接入灵感挖掘知识库（平台规则/用户需求/数据分析）
"""
from pathlib import Path
from typing import List
from foundation.planning.stage import StageRunner, ZhihuContext, MergeOutput
from foundation.skills import parse_json, parse_lines
from foundation.skills.knowledge_loader import KnowledgeLoader


class InspirationStage(StageRunner):
    """灵感激发Stage"""

    def __init__(self, agent_dir: Path):
        super().__init__(agent_dir)
        self._knowledge = KnowledgeLoader(agent_dir)

    def stage_name(self) -> str:
        return "灵感激发"

    def list_work_items(self, ctx: ZhihuContext) -> List[dict]:
        return [
            {"id": "inspiration_1", "type": "titles", "desc": "生成高流量标题"},
            {"id": "inspiration_2", "type": "angles", "desc": "分析创作角度"},
            {"id": "inspiration_3", "type": "trends", "desc": "结合热点趋势"},
        ]

    def process_one(self, item: dict, ctx: ZhihuContext) -> dict:
        topic = ctx.topic or "职场成长"
        target_type = ctx.target_type or "回答"
        item_type = item.get("type", "titles")

        if item_type == "titles":
            # ── 知识注入：灵感挖掘 + 选题定位（两个模块合力提供标题质量标准）
            knowledge_ctx = self._knowledge.get_context(["insight", "topic"])

            system_prompt = """你是一位知乎内容策划专家，精通热点分析、选题策划和流量运营。

## 你的核心能力
1. 敏锐捕捉热点趋势（社会热点/行业热点/节点热点）
2. 生成高流量选题（覆盖求知型/经验型/情绪型/猎奇型需求）
3. 差异化选题策划（竞品分析、角度切入、低竞争高潜力判断）

## 知乎平台规则约束
- 禁止在选题中出现医疗效果承诺、金融收益暗示
- 禁止涉及政治/社会敏感话题
- 禁止使用最高级词汇（最、第一、唯一）
- 禁止任何形式引流话术

## 优秀选题标准
✅ 覆盖目标人群明确痛点 | 有差异化切入角度 | 适合知乎内容形式 | 有持续长尾流量价值
❌ 太宽泛 | 受众极窄 | 已有完美答案 | 时效性过强"""

            user_prompt = f"""## 任务：为「{topic}」生成知乎高流量选题

目标类型：{target_type}

### 参考知识（灵感挖掘 + 选题定位）
{knowledge_ctx}

请生成5个适合知乎的高流量标题，并给出创作方向。

**标题质量标准：**
- 符合知乎用户阅读习惯（专业但易懂）
- 有代入感，能引发共鸣
- 有差异化，不与常见标题同质化
- 含搜索关键词（利于搜索流量）

**高流量标题特征（供参考）：**
✅ 具体数字（"3个方法"、"5步"）
✅ 情绪共鸣词（"终于"、"竟然"、"难怪"）
✅ 身份标签（"程序员"、"35岁"、"裸辞"）
✅ 反常识/悬念（"不是...而是..."）

输出格式（JSON，直接输出，不要用代码块包裹）：
{{
    "titles": [
        {{
            "title": "标题1",
            "angle": "切入角度（一句话）",
            "potential": "高/中/低",
            "hook": "开头钩子设计思路"
        }}
    ],
    "trend_analysis": "当前热点趋势分析",
    "differentiation": "你的选题差异化策略"
}}"""

            def review_fn(response: str) -> list:
                issues = []
                parsed = parse_json(response)
                if not parsed.ok:
                    issues.append("输出不是有效JSON格式")
                    return issues
                data = parsed.data
                if "titles" not in data:
                    issues.append("缺少titles字段")
                elif len(data.get("titles", [])) < 3:
                    issues.append("标题数量不足，至少需要3个")
                if "differentiation" not in data:
                    issues.append("缺少differentiation（差异化策略）字段")
                return issues

        elif item_type == "angles":
            # ── 知识注入：灵感挖掘 + 选题定位
            # 同时注入 inspiration_1 的标题选题结果，使角度分析与已选标题对齐
            knowledge_ctx = self._knowledge.get_context(["insight", "topic"])
            titles_context = ""
            titles_raw = self._results_cache.get("inspiration_1", "")
            if titles_raw:
                parsed_titles = parse_json(titles_raw)
                if parsed_titles.ok and isinstance(parsed_titles.data, dict):
                    title_list = parsed_titles.data.get("titles", [])
                    if title_list:
                        titles_context = "\n".join(
                            f"- {t.get('title', '')}（潜力：{t.get('potential', '?')}）"
                            for t in title_list[:5] if isinstance(t, dict)
                        )
                        diff = parsed_titles.data.get("differentiation", "")
                        if diff:
                            titles_context += f"\n差异化方向：{diff}"

            system_prompt = """你是一位知乎爆款内容研究专家，专注分析创作角度与差异化策略。

## 核心能力
- 目标人群痛点分析（职业、年龄、痛点、情绪触发点）
- 差异化切入角度挖掘（反常识/身份/阶段/代价/量化）
- 竞品内容分析（识别内容缺口）

## 知乎内容红线
- 禁止医疗效果承诺、金融收益暗示
- 禁止最高级词汇（最、第一、唯一）
- 禁止外部引流话术"""

            user_prompt = f"""## 任务：为「{topic}」分析知乎内容的最佳创作角度

目标类型：{target_type}

### 上一步已选标题（供参考，角度分析需与之对齐）
{titles_context if titles_context else "（标题生成阶段暂无结果，请根据话题独立分析）"}

### 参考知识（灵感挖掘 + 选题定位）
{knowledge_ctx}

请从以下维度分析并给出具体建议：
1. **目标读者人群画像**（职业、年龄、核心痛点）
2. **3-5个最容易引发共鸣的切入角度**（每个角度包含：名称、为何有效、示例开头钩子）
3. **竞争分析**：同类热门内容的共性 + 现有回答的不足（你的切入机会）
4. **推荐的差异化方向**

输出格式（JSON，直接输出，不要用代码块包裹）：
{{
    "audience": {{
        "profile": "目标人群描述",
        "pain_points": ["痛点1", "痛点2", "痛点3"]
    }},
    "angles": [
        {{
            "name": "角度名称",
            "reason": "为何有效（结合上方痛点）",
            "example_hook": "示例开头（2-3句话）"
        }}
    ],
    "gap": "市场空白点（现有内容缺少什么）",
    "recommended": "推荐的差异化方向"
}}"""

            def review_fn(response: str) -> list:
                issues = []
                parsed = parse_json(response)
                if not parsed.ok:
                    issues.append("输出不是有效JSON格式")
                    return issues
                data = parsed.data
                if "angles" not in data:
                    issues.append("缺少angles字段")
                elif len(data.get("angles", [])) < 2:
                    issues.append("角度数量过少，至少需要2个")
                if "audience" not in data:
                    issues.append("缺少audience（目标人群）字段")
                if "gap" not in data:
                    issues.append("缺少gap（市场空白点）字段")
                return issues

        else:  # trends
            # ── 知识注入：灵感挖掘 + 发布运营（发布时机策略在 publish_ops 中）
            knowledge_ctx = self._knowledge.get_context(["insight", "publish_ops"])
            # 注入 inspiration_1 中的趋势分析和 inspiration_2 的推荐方向
            upstream_context = ""
            titles_raw = self._results_cache.get("inspiration_1", "")
            if titles_raw:
                pt = parse_json(titles_raw)
                if pt.ok and isinstance(pt.data, dict):
                    ta = pt.data.get("trend_analysis", "")
                    if ta:
                        upstream_context += f"**上一步的趋势分析摘要：**\n{ta}\n\n"
            angles_raw = self._results_cache.get("inspiration_2", "")
            if angles_raw:
                pa = parse_json(angles_raw)
                if pa.ok and isinstance(pa.data, dict):
                    rec = pa.data.get("recommended", "")
                    if rec:
                        upstream_context += f"**上一步推荐的差异化方向：**\n{rec}\n"

            system_prompt = """你是一位内容趋势分析师，熟悉知乎平台热点走向和传播规律。

## 核心能力
- 热度趋势判断（社会热点/行业热点/节点热点的时间窗口）
- 关键词挖掘（搜索热词、高互动词汇）
- 发布时机策略（知乎用户活跃时段、话题绑定策略）

## 分析要求
- 趋势判断需结合时效性（什么时候写最有流量）
- 关键词需同时考虑搜索流量和热榜曝光
- 发布建议需落地到具体时间段"""

            user_prompt = f"""## 任务：为「{topic}」分析当前内容热点趋势

目标类型：{target_type}

### 上游信息（已完成的选题与角度分析）
{upstream_context if upstream_context else "（暂无上游分析结果，请根据话题独立判断）"}

### 参考知识（灵感挖掘 + 发布运营）
{knowledge_ctx}

请提供以下分析：
1. **该话题在知乎的近期热度走向**（上升/平稳/下降，及原因）
2. **相关热点事件/关键词（3-5个）**（每个关键词说明流量价值）
3. **最佳发布时机建议**（具体到星期几+时间段）
4. **可借势的关联话题**（2-4个，说明借势方式）

输出格式（Markdown）：

### 热度趋势
[分析热度走向及原因]

### 近期热点关键词
- **关键词1**：[流量价值说明]
- **关键词2**：[流量价值说明]

### 最佳借势时机
[具体时间段建议及理由]

### 可关联的话题
- **话题1**：[如何借势]
- **话题2**：[如何借势]"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 150:
                    issues.append("趋势分析内容过少，需更详细")
                if "热点" not in response and "趋势" not in response:
                    issues.append("缺少热点/趋势相关分析")
                if "关键词" not in response:
                    issues.append("缺少热点关键词分析")
                if "时机" not in response and "时间" not in response:
                    issues.append("缺少发布时机建议")
                return issues

        return self.llm_generate_with_review(
            unit_id=item["id"],
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            review_fn=review_fn,
            max_tokens=2000,
        )

    def merge_results(self, ctx: ZhihuContext) -> MergeOutput:
        output_file = self.output_dir / "inspiration_result.md"
        from datetime import datetime

        sections = []
        item_labels = {
            "inspiration_1": "📌 高流量标题选题",
            "inspiration_2": "🔍 创作角度分析",
            "inspiration_3": "🔥 热点趋势分析",
        }
        for unit_id, label in item_labels.items():
            content = self._results_cache.get(unit_id, "")
            sections.append(f"## {label}\n\n{content if content else '（本单元未成功生成）'}\n")

        report = f"""# 灵感激发报告
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}
主题：{ctx.topic}

{'---'.join(sections)}
---
*由灵感引擎自动生成*
"""
        output_file.write_text(report, encoding="utf-8")

        # ── 提取结构化数据，供下游 Stage 使用 ──────────────────────
        structured: dict = {}

        # === inspiration_1：标题与差异化策略 ===
        titles_raw = self._results_cache.get("inspiration_1", "")
        if titles_raw:
            parsed = parse_json(titles_raw)
            if parsed.ok and isinstance(parsed.data, dict):
                title_list = parsed.data.get("titles", [])
                # 选取流量潜力最高的标题（优先 "高"，否则取第一条）
                selected = ""
                for t in title_list:
                    if isinstance(t, dict) and t.get("potential") == "高":
                        selected = t.get("title", "")
                        break
                if not selected and title_list:
                    first = title_list[0]
                    selected = first.get("title", "") if isinstance(first, dict) else ""
                structured["selected_title"] = selected or ctx.topic
                structured["titles"] = [
                    t.get("title", "") for t in title_list if isinstance(t, dict)
                ]
                structured["differentiation"] = parsed.data.get("differentiation", "")
                structured["trend_analysis"] = parsed.data.get("trend_analysis", "")

        # === inspiration_2：受众画像与角度分析（供 OutlineStage 参考）===
        angles_raw = self._results_cache.get("inspiration_2", "")
        if angles_raw:
            parsed2 = parse_json(angles_raw)
            if parsed2.ok and isinstance(parsed2.data, dict):
                structured["audience"] = parsed2.data.get("audience", {})
                structured["angles"] = parsed2.data.get("angles", [])
                structured["gap"] = parsed2.data.get("gap", "")
                # 如果 differentiation 为空，用 inspiration_2 的 recommended 补充
                if not structured.get("differentiation"):
                    structured["differentiation"] = parsed2.data.get("recommended", "")

        # === inspiration_3：热点趋势文本（供 OutlineStage 参考）===
        trends_raw = self._results_cache.get("inspiration_3", "")
        if trends_raw:
            structured["trends_text"] = trends_raw.strip()

        return MergeOutput(
            path=str(output_file),
            checksum=report[:100],
            data=structured,
        )
