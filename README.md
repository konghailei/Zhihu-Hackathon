# 知乎灵感引擎 — 参赛 Demo 说明

> 知乎「灵感引擎」AI主题创作工具比赛参赛作品  
> 开发者：个人开发者 | 日期：2026年5月

---

## 一、Demo 体验方式（评委必读）

### 方式一：公网链接体验（推荐，最便捷）

1. 我已运行 `python web_app_v2.py --share`，生成公网可访问链接：
   
   **公网链接：`https://xxxx.gradio.live` （运行后生成，有效期72小时）**
   
   > ⚠️ 注意：Gradio Share 链接需要每次运行时重新生成。若链接已过期，请见方式二。

2. 直接打开链接即可体验，无需安装任何环境。

### 方式二：本地运行（完整功能，推荐评委深度体验）

**环境要求**：Python 3.10+，联网环境

```bash
# 1. 克隆/解压项目文件
cd zhihu_engine/

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API Key（必须）
# 编辑 config.ini，填入你的阿里云百炼 API Key
# [api]
# api_key = 你的API Key
# base_url = https://dashscope.aliyuncs.com/compatible-mode/v1
# model = qwen3.6-max-preview

# 4. 启动 Web 界面
python web_app_v2.py

# 5. 浏览器打开 http://localhost:7861
```

### 方式三：查看输出示例（无 API Key 时）

若暂时无法配置 API Key，可直接查看 `workspace/outputs/` 目录下的6个示例文件，了解各模块输出效果：

| 文件 | 内容 |
|------|------|
| `inspiration_result.md` | 高流量标题 + 创作角度分析 |
| `outline_result.md` | 知乎风格大纲 |
| `polish_result.md` | 润色后内容（消除AI痕迹） |
| `debate_result.md` | 多立场辩证分析 |
| `visual_result.md` | Mermaid 思维导图/流程图 |
| `publish_result.md` | 标题优化 + 话题标签 + 合规自检 |

---

## 二、产品核心亮点

| 亮点 | 说明 |
|------|------|
| **6阶段完整流水线** | 灵感→大纲→精加工→辩证→多模态→发布，覆盖完整创作链路 |
| **PDCA 质量循环** | 每个 Stage 内置 Plan-Do-Check-Act，自动 Review + 重试 |
| **知乎特化设计** | 所有 Prompt 针对知乎算法偏好（开头三行、高CTR标题、合规10步法） |
| **反AI痕迹** | Polish Stage 核心目标：让AI生成的内容通过知乎AI检测 |
| **递进式上下文** | 上游结构化数据自动注入下游 Prompt，不丢失信息 |
| **Mermaid 可视化** | 生成可直接在知乎编辑器渲染的思维导图/流程图 |

---

## 三、技术方案概要

- **前端**：Gradio 4.x（Python 原生 Web UI，支持公网分享）
- **后端**：Python 3.10+，OpenAI SDK 兼容接口
- **LLM**：阿里云百炼 `qwen3.6-max-preview`（可替换为任意 OpenAI 兼容接口）
- **架构**：6个 Stage 流水线 + StageRunner 基类（PDCA 循环）+ 7个知识库模块
- **部署**：支持本地运行 / Gradio Share 公网链接 / 服务器部署

---

## 四、与知乎生态的契合度

| 知乎特性 | 本产品对应设计 |
|---------|--------------|
| 推荐流偏好「开头三行」 | Outline/Polish Stage 专门优化开头钩子 |
| 搜索流量依赖关键词 | Publish Stage SEO 优化工作单元 |
| 评论互动率影响推荐 | Publish Stage 互动引导策略 |
| 知乎对AI内容限流 | Polish Stage 核心目标：消除AI痕迹 |
| 合规审核严格 | Compliance 知识库 + Publish Stage 合规自检10步法 |
| 支持 Mermaid 渲染 | Visual Stage 输出标准 Mermaid 语法 |

---

## 五、文件结构

```
zhihu_engine/
├── web_app_v2.py              # Web界面主入口（支持 --share 公网分享）
├── main.py                     # 命令行入口
├── config.ini                  # API配置（需填写你的 Key）
├── requirements.txt            # Python 依赖
├── stages/                     # 6个 Stage 实现
│   ├── inspiration/stage.py   # 灵感激发
│   ├── outline/stage.py       # 结构化梳理
│   ├── polish/stage.py        # 内容精加工
│   ├── debate/stage.py        # 观点辩证
│   ├── visual/stage.py        # 多模态辅助
│   └── publish/stage.py      # 发布准备
├── foundation/                 # 基础框架
│   └── planning/stage.py     # StageRunner 基类（PDCA循环）
├── configs/knowledge/         # 7个知识库模块（Markdown）
├── workspace/outputs/          # 输出示例（评委可直接查看）
└── 启动Web界面.bat            # Windows 一键启动脚本
```

---

## 六、参赛材料清单

| 材料 | 状态 | 文件 |
|------|------|------|
| 可运行 Demo 链接 | ✅ | 运行 `python web_app_v2.py --share` 生成 |
| 产品说明介绍 | ✅ | `知乎灵感引擎_产品说明_参赛版.md` |
| 输出示例文件 | ✅ | `workspace/outputs/*.md` |
| 源代码 | ✅ | 全部 `.py` 文件 |
| 用户手册 | ✅ | `知乎灵感引擎_用户手册_v1.0.docx` |

---

## 七、快速体验指南（评委用）

1. 打开 Web 界面（本地或公网链接）
2. 切换到「🚀 完整工作流」Tab
3. 输入主题，例如：`35岁职场危机，我该怎么办`
4. 点击「启动完整流程」
5. 等待约1-3分钟，6个模块结果陆续展示
6. 也可切换到各单模块 Tab，单独体验某个功能

**推荐体验主题**：
- `35岁职场危机` — 展示完整辩证分析能力
- `如何提升职场竞争力` — 展示灵感激发 + 大纲生成
- `AI写作如何避免被平台识别` — 展示反AI痕迹精加工
