"""
内容精加工模块
功能：基于大纲生成初稿 → 深度润色 → 合规自检 → 摘要金句
增强：
  - 充分消费 OutlineStage 的 main_outline/points/logic_chain/outline_text
  - 充分消费 InspirationStage 的 audience/angles/differentiation
  - 4个工作单元形成递进链条（初稿 → 润色 → 合规 → 摘要金句）
  - 差异化知识注入（writing+polish / polish+writing / compliance / polish+writing）
  - merge_results 输出精细化结构字段供 DebateStage 使用
"""
from pathlib import Path
from typing import List
from foundation.planning.stage import StageRunner, ZhihuContext, MergeOutput
from foundation.skills import parse_json
from foundation.skills.knowledge_loader import KnowledgeLoader


class PolishStage(StageRunner):
    """内容精加工Stage"""

    def __init__(self, agent_dir: Path):
        super().__init__(agent_dir)
        self._knowledge = KnowledgeLoader(agent_dir)

    def stage_name(self) -> str:
        return "内容精加工"

    # ── 辅助：从上游 ctx 获取原始内容（三级优先级）──
    @staticmethod
    def _get_original_content(ctx: ZhihuContext) -> str:
        # 1. 用户直接传入的内容（最高优先级）
        if ctx.user_content.get("content"):
            return ctx.user_content["content"]
        # 2. 内存中的结构化大纲文本
        outline_text = ctx.outline_result.get("outline_text", "")
        if outline_text:
            return outline_text
        # 3. 从文件读取（兜底）
        outline_path = ctx.outline_result.get("path", "")
        if outline_path and Path(outline_path).exists():
            try:
                return Path(outline_path).read_text(encoding="utf-8")
            except Exception:
                pass
        return ""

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
                hook = a.get("example_hook", "")
                line = f"- **{name}**：{reason}"
                if hook:
                    line += f"\n  示例开头：{hook}"
                parts.append(line)
        return "\n".join(parts)

    def list_work_items(self, ctx: ZhihuContext) -> List[dict]:
        insp = ctx.inspiration_result
        outline = ctx.outline_result

        # ── 从大纲阶段读取结构化数据
        main_outline = outline.get("main_outline", "")
        points = outline.get("points", [])
        points_text = outline.get("points_text", "")
        logic_chain = outline.get("logic_chain", "")
        outline_text = outline.get("outline_text", "")

        # ── 从灵感阶段读取受众和角度
        audience = insp.get("audience", {})
        angles = insp.get("angles", [])
        differentiation = insp.get("differentiation", "")

        # ── 主题
        selected = insp.get("selected_title", "").strip()
        topic = selected or ctx.topic or "职场成长"
        target_type = ctx.target_type or "回答"

        return [
            {
                "id": "polish_1",
                "task": "draft",
                "topic": topic,
                "target_type": target_type,
                "main_outline": main_outline,
                "points": points,
                "points_text": points_text,
                "logic_chain": logic_chain,
                "audience": audience,
                "angles": angles,
                "differentiation": differentiation,
                "desc": "初稿生成",
            },
            {
                "id": "polish_2",
                "task": "polish",
                "topic": topic,
                "target_type": target_type,
                "audience": audience,
                "angles": angles,
                "desc": "深度润色",
            },
            {
                "id": "polish_3",
                "task": "compliance",
                "topic": topic,
                "target_type": target_type,
                "desc": "合规自检",
            },
            {
                "id": "polish_4",
                "task": "summary_golden",
                "topic": topic,
                "target_type": target_type,
                "desc": "摘要与金句",
            },
        ]

    def process_one(self, item: dict, ctx: ZhihuContext) -> dict:
        task = item["task"]
        topic = item["topic"]
        target_type = item.get("target_type", "回答")

        # ── 读取上游灵感阶段的结构化信息
        audience_str = self._fmt_audience(item.get("audience", {}))
        angles_str = self._fmt_angles(item.get("angles", []))
        differentiation = item.get("differentiation", "")

        if task == "draft":
            # ============================================================
            # polish_1：初稿生成（基于大纲+论点+逻辑链 → 完整正文）
            # ============================================================
            # 知识注入：writing（成文规范）+ polish（润色技巧预注入，避免初稿太粗糙）
            knowledge_ctx = self._knowledge.get_context(["writing", "polish"])

            # ── 组装大纲上下文
            main_outline = item.get("main_outline", "")
            points = item.get("points", [])
            points_text = item.get("points_text", "")
            logic_chain = item.get("logic_chain", "")

            outline_block = ""
            if main_outline:
                outline_block += f"**主大纲：**\n{main_outline.strip()[:600]}\n\n"
            if points:
                claims = []
                for p in points[:6]:
                    if isinstance(p, dict):
                        ch = p.get("chapter", "")
                        name = p.get("name", "")
                        claim = p.get("claim", "")
                        evidence = p.get("evidence", [])
                        line = f"- **{name}**：{claim}"
                        if ch:
                            line = f"- [{ch}] **{name}**：{claim}"
                        if evidence:
                            line += f"\n  论据：{'；'.join(evidence[:3])}"
                        claims.append(line)
                if claims:
                    outline_block += "**核心论点与论据：**\n" + "\n".join(claims) + "\n\n"
            elif points_text:
                outline_block += f"**论点参考（节选）：**\n{points_text.strip()[:400]}\n\n"
            if logic_chain:
                outline_block += f"**逻辑链：**\n{logic_chain.strip()[:400]}\n"

            # ── 灵感上下文
            inspiration_block = ""
            if audience_str:
                inspiration_block += f"**目标受众：**\n{audience_str}\n\n"
            if angles_str:
                inspiration_block += f"**推荐切入角度：**\n{angles_str}\n\n"
            if differentiation:
                inspiration_block += f"**差异化方向：**\n{differentiation}\n"

            # ── 用户原文（如果有）
            original_content = self._get_original_content(ctx)

            system_prompt = """你是一位知乎内容写手，擅长将大纲和论点扩展为有血有肉的完整正文。

## 核心能力
1. 大纲扩写：将结构化大纲扩展为完整的知乎回答/文章
2. 论点丰满：把干瘪的论据变成有场景、有细节、有情绪的真实叙述
3. 逻辑缝合：用过渡句把各个章节连接起来，读起来一气呵成
4. 去AI腔初稿：从源头避免"首先/其次/最后"等AI痕迹

## 知乎正文质量标准
✅ 开头3行能抓住读者（共鸣/悬念/反常识）
✅ 每段5-8行，不超过手机一屏
✅ 观点句加粗，关键数据引用块标注
✅ 案例/故事有具体场景（时间/数字/人物/感受）
✅ 过渡自然，不用"第一点/第二点"这种僵硬标记
✅ 结尾金句+自然互动引导（非诱导话术）

## 知乎内容红线
- 禁止医疗效果承诺、金融收益暗示
- 禁止最高级词汇（最、第一、唯一）
- 禁止外部引流话术
- 禁止"希望对你有帮助"等AI结尾套话"""

            if original_content and not outline_block:
                # 用户提供了原文但没有大纲 → 基于原文润色改写
                user_prompt = f"""## 任务：基于用户原文，为「{topic}」生成一篇知乎{target_type}初稿

### 用户提供原文
{original_content}

### 灵感阶段分析
{inspiration_block if inspiration_block else "（暂无灵感阶段结果）"}

### 参考知识（AI成文规范 + 润色技巧）
{knowledge_ctx}

请基于用户原文，结合灵感和知识参考，生成一篇符合知乎风格的{target_type}初稿。
保留原文的核心观点和真实经历，但需要优化结构和表达。

**写作要求：**
1. 开头：设计吸引人的钩子（2-3行）
2. 正文：按章节展开，每章节有观点句+案例/数据
3. 结尾：一句话总结 + 自然互动引导
4. 全文去AI腔（口语化、有温度、有"我"的感受）

直接输出正文，不要用代码块包裹，不要加【初稿版】等标记。"""
            else:
                # 有大纲 → 基于大纲扩写
                user_prompt = f"""## 任务：为「{topic}」生成一篇知乎{target_type}初稿

### 大纲与论点（必须基于此扩展正文）
{outline_block if outline_block else "（暂无大纲，请根据话题独立创作）"}

### 灵感阶段分析
{inspiration_block if inspiration_block else "（暂无灵感阶段结果）"}

### 参考知识（AI成文规范 + 润色技巧）
{knowledge_ctx}

请基于上方大纲和论点，扩写为完整的知乎{target_type}正文。

**扩写要求：**
1. 开头：基于逻辑链的"起"设计钩子（2-3行，给出具体文字）
2. 正文章节：每个章节按大纲展开
   - 先抛出观点（加粗）
   - 再用案例/数据/故事论证（有具体场景和细节）
   - 段末简短小结或过渡
3. 案例要求：
   - 优先用论点中的example和evidence
   - 加入具体场景（时间/数字/感受）
   - 不编造数据，用"一些"、"大多数"等模糊表述
4. 结尾：基于逻辑链的"合"设计金句 + 自然互动引导
5. 全文去AI腔：用"我发现"、"其实"、"说白了"等口语化连接词

直接输出正文，不要用代码块包裹，不要加【初稿版】等标记。"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 300:
                    issues.append("初稿内容过少，至少需要300字")
                if "##" not in response and "**" not in response:
                    issues.append("缺少章节结构（## 或 **加粗标题）")
                if "我" not in response:
                    issues.append("缺少第一人称叙述（加入'我'的感受）")
                return issues

        elif task == "polish":
            # ============================================================
            # polish_2：深度润色（基于初稿 → 润色优化 + AI痕迹消除）
            # ============================================================
            # 知识注入：polish（润色核心四步法+AI痕迹弱化）+ writing（行文规范）
            knowledge_ctx = self._knowledge.get_context(["polish", "writing"])

            # ── 读取 polish_1 的初稿结果
            draft_raw = self._results_cache.get("polish_1", "")
            if not draft_raw:
                # 初稿未生成，回退到原始大纲内容
                draft_raw = self._get_original_content(ctx)

            # ── 灵感上下文（润色时需要保持差异化方向）
            inspiration_hint = ""
            if audience_str:
                inspiration_hint += f"目标受众：{audience_str}\n"
            if angles_str:
                inspiration_hint += f"推荐角度：{angles_str[:200]}\n"

            system_prompt = """你是一位资深知乎内容编辑，专长文字打磨与AI痕迹消除。

## 润色核心四步法
1. 删（减法）：删重复、删废话套话、删冗余修饰
2. 改（精准）：大词换小词、长句拆短句、书面语换口语
3. 加（血肉）：加具体细节、加过渡句、加情绪词
4. 调（节奏）：长短段交替、观点句后接案例、重点加粗

## AI痕迹消除要点
- 加入个人主观感受和情绪描写（"我发现"、"说白了"）
- 加入不完美元素（犹豫、困惑、弯路、踩坑）
- 使用碎片化口语（"对了"、"其实"、"唉"）
- 打破完美结构，允许口语化碎碎念
- 结尾去套路化（禁止"希望对你有帮助"）

## 润色质量标准
✅ 每段不超过8行（手机端友好）
✅ 观点句加粗，5-8个加粗点最佳
✅ 案例有具体场景（不是"有人曾经"而是"一个工作5年的工程师"）
✅ 过渡自然，不出现"第一点/第二点/最后"
✅ 情绪有温度（愤怒/委屈/后悔/惊喜 等真实情绪词）

## 知乎内容红线
- 禁止医疗效果承诺、金融收益暗示
- 禁止最高级词汇（最、第一、唯一）
- 禁止外部引流话术"""

            polish_hint = "### 润色方向提示\n" + inspiration_hint if inspiration_hint else ""
            
            user_prompt = f"""## 任务：深度润色以下知乎{target_type}

### 待润色原文
{draft_raw if draft_raw else "（初稿未生成，请基于主题「" + topic + "」独立创作一篇润色后的知乎回答）"}

{polish_hint}

### 参考知识（精细化润色 + AI成文规范）
{knowledge_ctx}

请对原文进行深度润色，重点关注：

1. **开头钩子优化**：确保前3行能抓住读者（共鸣/悬念/反常识/数据冲击）
2. **段落衔接流畅**：删掉僵硬的"第一/第二/第三"，用自然过渡句替代
3. **表达精准度**：删废话、删重复、长句拆短句（每句不超过20字）
4. **信息密度提升**：每段都有增量信息，不留空洞框架
5. **AI痕迹消除**：
   - 把"因此"→"所以"、"然而"→"但是"、"综上所述"→删除
   - 加入第一人称感受（"我发现"、"其实"）
   - 加入不完美元素（"中间踩了几个坑"、"其实我也不太确定"）
   - 允许口语化碎碎念（"对了，还有一点差点忘了说"）
6. **结尾去套路**：删掉"希望对你有帮助"，换成自然互动问题

直接输出润色后的完整正文，不要加【润色版】或【修改说明】等标记。"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 300:
                    issues.append("润色后内容过少，至少需要300字")
                if "综上所述" in response or "总而言之" in response:
                    issues.append("仍有AI腔结尾（综上所述/总而言之），请替换")
                if "希望对你有帮助" in response or "希望对你有所" in response:
                    issues.append("仍有套路结尾（希望对你有帮助），请替换为自然互动问题")
                if "首先" in response and "其次" in response and "最后" in response:
                    issues.append("仍有AI连接词组合（首先+其次+最后），请用自然过渡替代")
                return issues

        elif task == "compliance":
            # ============================================================
            # polish_3：合规自检（基于润色后文本 → 合规审查 + 修正建议）
            # ============================================================
            # 知识注入：compliance（合规自检10步法+敏感词库+风险改写模板）
            knowledge_ctx = self._knowledge.get_context(["compliance"])

            # ── 读取 polish_2 的润色结果
            polished_raw = self._results_cache.get("polish_2", "")
            if not polished_raw:
                polished_raw = self._results_cache.get("polish_1", "")
            if not polished_raw:
                polished_raw = self._get_original_content(ctx)

            system_prompt = """你是一位知乎内容合规审查员，精通社区规范和内容审核规则。

## 核心职责
1. 敏感词扫描：检查违禁词、绝对化用语、疑似引流
2. 风险语句识别：医疗效果承诺、金融收益暗示、过度焦虑渲染
3. AI特征检测：过于工整的结构、机械连接词、缺乏个人化细节
4. 合规修正建议：给出具体的修改方案，而非笼统提示

## 审查标准
🚫 绝对禁止：涉政/涉军、联系方式、外部引流、虚假信息
⚠️ 限流风险：AI特征明显、营销味重、诱导互动
✅ 安全合规：个人经验分享、真实感受、自然互动

## 输出要求
- 逐项检查，有问题标❌，无问题标✅
- 每个问题给出具体修改建议（原文→改写）
- 最后给出合规评分（1-10分）和整体判定（通过/需修改/不通过）"""

            user_prompt = f"""## 任务：对以下知乎{target_type}进行合规自检

### 待审查内容
{polished_raw if polished_raw else "（暂无润色后内容，请基于主题「" + topic + "」给出通用合规提示）"}

### 参考知识（合规自检体系）
{knowledge_ctx}

请按照以下维度逐项检查：

**1. 敏感词扫描**
- 是否包含违禁词（医疗/金融/绝对化用语）？
- 是否包含联系方式或外部引流？
- 是否有最高级词汇（最、第一、唯一）？

**2. 风险语句识别**
- 是否有医疗效果承诺？（"治愈"、"药到病除"）
- 是否有金融收益暗示？（"稳赚"、"收益率"）
- 是否过度渲染焦虑？

**3. AI特征检测**
- 是否结构过于工整（总分总、层层递进过于完美）？
- 是否有机械连接词（首先/其次/最后/因此/综上所述）？
- 是否缺乏个人化细节和真实感受？
- 是否有套路结尾（"希望对你有帮助"）？

**4. 诱导互动检查**
- 是否有"点个赞再走"等诱导话术？
- 是否有"关注我，每天..."等诱导关注？

输出格式（Markdown，直接输出，不要用代码块包裹）：

## 合规检查结果

### 1. 敏感词
✅/❌ [具体发现及修改建议]

### 2. 风险语句
✅/❌ [具体发现及修改建议]

### 3. AI特征
✅/❌ [具体发现及修改建议]

### 4. 诱导互动
✅/❌ [具体发现及修改建议]

## 合规评分
**评分**：[1-10分]
**判定**：[通过 / 需修改 / 不通过]

## 修正建议汇总
（如有问题，列出需要修改的具体位置和修改方案）"""

            def review_fn(response: str) -> list:
                issues = []
                if len(response.strip()) < 100:
                    issues.append("合规检查内容过少")
                if "合规评分" not in response and "评分" not in response:
                    issues.append("缺少合规评分")
                if "✅" not in response and "❌" not in response:
                    issues.append("缺少逐项检查标记（✅/❌）")
                return issues

        else:  # summary_golden
            # ============================================================
            # polish_4：摘要与金句（基于润色后文本 → 摘要+金句+要点）
            # ============================================================
            # 知识注入：polish（润色技巧，用于金句提炼）+ writing（行文规范）
            knowledge_ctx = self._knowledge.get_context(["polish", "writing"])

            # ── 读取 polish_2 的润色结果（而非原始内容！）
            polished_raw = self._results_cache.get("polish_2", "")
            if not polished_raw:
                polished_raw = self._results_cache.get("polish_1", "")
            if not polished_raw:
                polished_raw = self._get_original_content(ctx)

            system_prompt = """你是一位知乎内容提炼专家，擅长从文章中提取精华摘要和传播金句。

## 核心能力
1. 一句话概括：抓住文章最核心的洞察
2. 要点提取：提炼3-5个最有价值的干货点
3. 金句锻造：从内容中提炼/创造适合传播的短句

## 金句锻造标准
✅ 20字以内，简洁有力
✅ 有洞察力（让人"嗯，说得对"）
✅ 适合单独传播（截图就能发朋友圈）
✅ 有个人风格（非AI腔，不用"综上所述"类套话）
✅ 可带情绪（愤怒/后悔/惊喜/扎心）

## 摘要标准
✅ one_liner：50字内，一针见血
✅ key_points：3-5条，每条有增量信息
✅ shareable：1-2句，适合转发配文"""

            user_prompt = f"""## 任务：为「{topic}」的知乎{target_type}生成摘要和金句

### 润色后的正文（节选前800字）
{(polished_raw.strip()[:800]) if polished_raw else "（暂无润色后内容，请基于主题独立创作）"}

### 参考知识（润色技巧 + 成文规范）
{knowledge_ctx}

请生成以下内容：

**1. 摘要（JSON格式）：**
输出格式（JSON，直接输出，不要用代码块包裹）：
{{
    "one_liner": "一句话概括（50字内，一针见血）",
    "key_points": ["要点1（有增量信息）", "要点2", "要点3", "要点4", "要点5"],
    "shareable": "适合转发的金句（有情绪、有洞察）"
}}

**2. 金句列表（5-8个）：**
从内容中提炼或创造金句，要求：
- 简洁有力（20字以内）
- 有洞察力，能引发"说得对"的共鸣
- 适合截图传播
- 有个人风格，避免AI腔
- 可带情绪（扎心/后悔/惊喜/释然）

格式：
1. "金句1"
2. "金句2"
3. "金句3"
...

先输出摘要JSON，再输出金句列表。"""

            def review_fn(response: str) -> list:
                issues = []
                # 检查JSON摘要部分
                parsed = parse_json(response)
                if parsed.ok and isinstance(parsed.data, dict):
                    if "one_liner" not in parsed.data:
                        issues.append("摘要JSON缺少one_liner字段")
                    if "key_points" not in parsed.data:
                        issues.append("摘要JSON缺少key_points字段")
                    if len(parsed.data.get("key_points", [])) < 3:
                        issues.append("核心要点不足3条")
                    if "shareable" not in parsed.data:
                        issues.append("摘要JSON缺少shareable字段")
                else:
                    # JSON解析失败，可能是格式问题
                    if "one_liner" not in response and "一句话" not in response:
                        issues.append("缺少一句话概括")
                    if "key_points" not in response and "要点" not in response:
                        issues.append("缺少核心要点")
                # 检查金句部分
                golden_count = response.count('".*"') + response.count('"')
                if golden_count < 4 and "1." not in response and "1．" not in response:
                    issues.append("金句数量不足，至少需要5个")
                return issues

        return self.llm_generate_with_review(
            unit_id=item["id"],
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            review_fn=review_fn,
            max_tokens=3000,
        )

    def merge_results(self, ctx: ZhihuContext) -> MergeOutput:
        output_file = self.output_dir / "polish_result.md"
        from datetime import datetime

        sections = []
        item_labels = {
            "polish_1": "📝 初稿正文",
            "polish_2": "✨ 深度润色版",
            "polish_3": "🛡️ 合规自检报告",
            "polish_4": "💎 摘要与金句",
        }
        for unit_id, label in item_labels.items():
            content = self._results_cache.get(unit_id, "")
            sections.append(f"## {label}\n\n{content if content else '（本单元未成功生成）'}\n")

        report = f"""# 内容精加工报告
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}
主题：{ctx.topic}

{'---'.join(sections)}
---
*由灵感引擎自动生成*
"""
        output_file.write_text(report, encoding="utf-8")

        # ── 提取结构化数据，供下游 DebateStage 使用 ──────────────
        structured: dict = {}

        # === polish_1：初稿（Markdown文本）===
        draft_text = self._results_cache.get("polish_1", "").strip()
        structured["draft_text"] = draft_text

        # === polish_2：润色后正文（Markdown文本）===
        # 这是下游最需要的核心产出
        polished_text = self._results_cache.get("polish_2", "").strip()
        if not polished_text:
            # 回退到初稿
            polished_text = draft_text
        structured["polished_text"] = polished_text

        # === polish_3：合规检查报告（Markdown文本）===
        compliance_report = self._results_cache.get("polish_3", "").strip()
        structured["compliance_report"] = compliance_report

        # === polish_4：摘要与金句（混合格式：JSON摘要 + Markdown金句列表）===
        summary_golden_raw = self._results_cache.get("polish_4", "").strip()
        if summary_golden_raw:
            # 尝试解析 JSON 摘要部分
            parsed = parse_json(summary_golden_raw)
            if parsed.ok and isinstance(parsed.data, dict):
                structured["summary"] = parsed.data
            else:
                # JSON 可能在文本前面，尝试提取
                structured["summary"] = {
                    "raw": summary_golden_raw[:500]
                }
            structured["summary_golden_text"] = summary_golden_raw
        else:
            structured["summary"] = {}
            structured["summary_golden_text"] = ""

        # === 综合文本：供下游直接引用的润色后全文（清洁版）===
        # 核心产出是 polish_2 的润色后文本
        # 如果润色失败，回退到初稿
        structured["polish_text"] = polished_text or draft_text

        return MergeOutput(
            path=str(output_file),
            checksum=report[:100],
            data=structured,
        )
