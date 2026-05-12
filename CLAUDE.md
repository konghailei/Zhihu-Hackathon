# 知乎灵感引擎 - 项目架构总览

## 项目定位

**灵感引擎**是为知乎AI Hackathon打造的智能内容创作助手，基于bdd_agent_01成熟架构，针对知乎内容创作场景深度定制。

## 核心能力

| 模块 | 功能 | 知识库增强 |
|------|------|-----------|
| 灵感激发 | 热点抓取、选题生成、高流量标题 | 灵感挖掘知识（平台规则/用户需求/数据分析） |
| 结构化梳理 | 知乎风格大纲、论点论据、逻辑链 | 选题定位 + AI成文知识 |
| 内容精加工 | 润色、摘要、金句、多版本改写 | 精细化润色 + AI痕迹弱化 |
| 观点辩证 | 多立场论据、正反方生成 | 知乎平台思辨深度 |
| 多模态辅助 | 思维导图、结构可视化 | 可视化知识 + Mermaid语法 |
| 一键发布 | 发布准备、合规自检、运营优化 | 合规自检 + 发布运营实操 |

## 架构模式（借鉴bdd_agent_01）

```
zhihu_engine/
├── foundation/           ← 技术底座
│   ├── planning/         ← StageRunner基类（模板方法模式）
│   │   └── stage.py     ← MergeOutput.data 字段（结构化数据传递）
│   ├── memory/           ← 会话管理、上下文、日志
│   └── skills/           ← 通用Skill + KnowledgeLoader知识加载器
│       └── knowledge_loader.py
│
├── stages/               ← 功能模块（可扩展，含知识加载）
│   ├── inspiration/      ← 灵感激发（接入 insight 知识库）
│   ├── outline/         ← 结构化梳理（接入 topic+writing 知识库）
│   ├── polish/           ← 内容精加工（接入 polish 知识库）
│   ├── debate/           ← 观点辩证
│   ├── visual/           ← 多模态辅助（接入 visual 知识库）
│   └── publish/          ← 一键发布（接入 compliance+publish_ops 知识库）
│
├── workspace/            ← 运行时数据（自动生成）
│
├── configs/              ← 配置和知识库
│   ├── knowledge/        ← 7个领域知识文件（Markdown）
│   │   ├── MODULE_1_insight.md
│   │   ├── MODULE_2_topic_selection.md
│   │   ├── MODULE_3_writing.md
│   │   ├── MODULE_4_polish.md
│   │   ├── MODULE_5_compliance.md
│   │   ├── MODULE_6_publish_ops.md
│   │   └── MODULE_7_visual.md
│   ├── prompts/          ← 各模块增强提示词模板
│   │   ├── inspiration_knowledge.md
│   │   ├── outline_knowledge.md
│   │   ├── polish_knowledge.md
│   │   ├── publish_knowledge.md
│   │   ├── debate_knowledge.md
│   │   └── visual_knowledge.md
│   └── templates/        ← 输出模板
│
└── main.py               ← 统一入口
```

## 数据流（Knowledge + Data 双通道）

```
知识通道：configs/knowledge/*.md → KnowledgeLoader → Stage.process_one()

示例：
InspirationStage.data = {selected_title, titles, differentiation}
         ↓
OutlineStage 接收 ctx_data={"inspiration": {...}}
         ↓
PolishStage 接收 ctx_data={"outline": {outline_text, path}}
         ↓
PublishStage 接收 polished_text → 合规检查
```

## PDCA循环机制

每个Stage内部采用**Plan-Do-Check-Act**循环：
- **Plan**: 组装提示词（含上下文 + 领域知识注入）
- **Do**: 调用LLM生成
- **Check**: 评审函数校验
- **Act**: 不通过则重试，最多3次

## 各模块输入输出

| 模块 | 输入 | 输出 | data 字段 |
|------|------|------|-----------|
| inspiration | 领域/关键词 | 高流量标题+角度+趋势 | selected_title, titles |
| outline | 主题+灵感结果 | 层级大纲+论据+逻辑链 | outline_text |
| polish | 原始内容/大纲 | 润色版+摘要+金句 | polished_text |
| debate | 争议话题 | 正反方论据+综合视角 | — |
| visual | 任意内容 | 思维导图/Mermaid图 | — |
| publish | 成品内容 | 合规检查+发布策略 | — |

## 开发规范

1. **foundation/ 只读**: 技术底座禁止直接修改
2. **stages/ 独立**: 各模块独立开发，通过 ctx_data + MergeOutput.data 交换数据
3. **知识驱动**: 修改行为优先编辑 configs/knowledge/ 下的知识文件
4. **提示词增强**: 新增/修改提示词优先编辑 configs/prompts/ 下的模板
5. **评审函数**: 修改行为在各 Stage 的 process_one() 中 review_fn 内添加规则
