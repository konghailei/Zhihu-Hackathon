# 知乎灵感引擎 — AI 驱动的知乎内容创作工具

> 知乎「灵感引擎」AI主题创作工具比赛参赛作品  
> 开发者：个人开发者 | 最后更新：2026年5月

---

## 📋 目录

- [项目简介](#项目简介)
- [快速开始](#快速开始)
- [核心亮点](#核心亮点)
- [技术方案](#技术方案)
- [安装部署](#安装部署)
- [使用指南](#使用指南)
- [文件结构](#文件结构)
- [常见问题](#常见问题)

---

## 📖 项目简介

**知乎灵感引擎** 是一个基于 LLM 的知乎内容创作 AI Agent，提供 **6 阶段完整 Pipeline**：

```
灵感激发 → 结构化梳理 → 内容精加工 → 观点辩证 → 多模态辅助 → 一键发布
```

每个阶段内置 **PDCA 质量循环**（Plan-Do-Check-Act），自动 Review + 重试，确保输出质量。

### 🎯 目标用户

- 知乎内容创作者
- 需要批量生产高质量回答/文章的团队
- 希望提升内容 SEO 和互动率的运营人员

---

## 🚀 快速开始

### 方式一：公网链接体验（推荐，最便捷）

1. 运行以下命令生成公网可访问链接：
   ```bash
   python web_app_v2.py --share --port 7861
   ```

2. 终端会输出类似以下的公网链接（有效期约 72 小时）：
   ```
   Running on public URL: https://xxxx.gradio.live
   ```

3. 直接打开链接即可体验，无需安装任何环境。

> ⚠️ 注意：Gradio Share 链接每次运行都会重新生成。若链接已过期，请重新运行命令。

### 方式二：本地运行（完整功能，推荐深度体验）

**环境要求**：Python 3.8+，联网环境

```bash
# 1. 克隆/解压项目文件
cd zhihu_engine/

# 2. 安装依赖（自动处理 Gradio 6.x + Jinja2 兼容性问题）
pip install -r requirements.txt

# 3. 配置 API Key（必须）
# 编辑 config.ini，填入你的阿里云百炼 API Key
# [api]
# api_key = 你的API Key
# base_url = https://dashscope.aliyuncs.com/compatible-mode/v1
# model = qwen3.6-max-preview

# 4. 启动 Web 界面
python web_app_v2.py --port 7861

# 5. 浏览器打开 http://localhost:7861
```

### 方式三：一键修复依赖问题（如遇启动错误）

**Linux 服务器**：
```bash
cd /www/wwwroot/zhihu_engine
bash deploy_fix.sh
```

**Windows 本地**：
```bash
deploy_fix.bat
```

### 方式四：查看输出示例（无 API Key 时）

若暂时无法配置 API Key，可直接查看 `workspace/outputs/` 目录下的 6 个示例文件，了解各模块输出效果：

| 文件 | 内容 |
|------|------|
| `inspiration_result.md` | 高流量标题 + 创作角度分析 |
| `outline_result.md` | 知乎风格大纲 |
| `polish_result.md` | 润色后内容（消除 AI 痕迹） |
| `debate_result.md` | 多立场辩证分析 |
| `visual_result.md` | Mermaid 思维导图/流程图 |
| `publish_result.md` | 标题优化 + 话题标签 + 合规自检 |

---

## ✨ 核心亮点

| 亮点 | 说明 |
|------|------|
| **6 阶段完整流水线** | 灵感 → 大纲 → 精加工 → 辩证 → 多模态 → 发布，覆盖完整创作链路 |
| **PDCA 质量循环** | 每个 Stage 内置 Plan-Do-Check-Act，自动 Review + 重试 |
| **知乎特化设计** | 所有 Prompt 针对知乎算法偏好（开头三行、高 CTR 标题、合规 10 步法） |
| **反 AI 痕迹** | Polish Stage 核心目标：让 AI 生成的内容通过知乎 AI 检测 |
| **递进式上下文** | 上游结构化数据自动注入下游 Prompt，不丢失信息 |
| **Mermaid 可视化** | 生成可直接在知乎编辑器渲染的思维导图/流程图 |
| **跨平台兼容** | 支持 Windows/Linux/macOS，提供一键启动脚本 |

---

## 🔧 技术方案

### 技术栈

- **前端**：Gradio 6.x（Python 原生 Web UI，支持公网分享）
- **后端**：Python 3.8+，OpenAI SDK 1.x 兼容接口
- **LLM**：阿里云百炼 `qwen3.6-max-preview`（可替换为任意 OpenAI 兼容接口）
- **架构**：6 个 Stage 流水线 + StageRunner 基类（PDCA 循环）+ 7 个知识库模块
- **部署**：支持本地运行 / Gradio Share 公网链接 / 服务器部署（宝塔面板/Nginx）

### 依赖管理

项目使用以下文件管理依赖：

| 文件 | 用途 |
|------|------|
| `requirements.txt` | 传统 pip 依赖管理（推荐） |
| `pyproject.toml` | 现代 Python 打包标准（可选） |
| `deploy_fix.sh` | Linux 服务器一键修复脚本 |
| `deploy_fix.bat` | Windows 本地修复脚本 |

**关键依赖版本**（已测试兼容）：

```
gradio>=6.0.0
jinja2>=3.1.5
markupsafe>=2.1.0
openai>=1.0.0
pandas>=1.3.0
```

### 架构图

```
┌─────────────────────────────────────────────────────┐
│                  Web UI (Gradio)                   │
│  [灵感] [大纲] [精加工] [辩证] [多模态] [发布]  │
└─────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────┐
│                StageRunner 基类                     │
│           (PDCA 循环 + 自动重试)                  │
└─────────────────────────────────────────────────────┘
                      │
                      ▼
┌────────────┬────────────┬────────────┬────────────┐
│ Inspiration │  Outline   │  Polish    │  Debate   │
│   Stage    │   Stage    │   Stage    │   Stage    │
└────────────┴────────────┴────────────┴────────────┘
                      │
                      ▼
┌────────────┬────────────┬────────────┐
│  Visual    │  Publish   │  Knowledge │
│   Stage    │   Stage    │   Loader   │
└────────────┴────────────┴────────────┘
```

---

## 📦 安装部署

### 本地部署（Windows/macOS/Linux）

1. **克隆项目**：
   ```bash
   git clone https://github.com/example/zhihu-engine.git
   cd zhihu-engine
   ```

2. **安装依赖**：
   ```bash
   pip install -r requirements.txt
   ```
   
   > 如遇依赖冲突，运行一键修复脚本：
   > - Windows: `deploy_fix.bat`
   > - Linux/macOS: `bash deploy_fix.sh`

3. **配置 API Key**：
   编辑 `config.ini`：
   ```ini
   [api]
   api_key = 你的阿里云百炼 API Key
   base_url = https://dashscope.aliyuncs.com/compatible-mode/v1
   model = qwen3.6-max-preview
   ```

4. **启动**：
   ```bash
   python web_app_v2.py --port 7861
   ```

5. **访问**：
   浏览器打开 `http://localhost:7861`

### 服务器部署（Linux + 宝塔面板）

1. **上传项目到服务器**：
   ```bash
   cd /www/wwwroot/
   git clone https://github.com/example/zhihu-engine.git zhihu_engine
   ```

2. **修复依赖**（如遇启动错误）：
   ```bash
   cd /www/wwwroot/zhihu_engine
   bash deploy_fix.sh
   ```

3. **配置 Nginx 反向代理**（宝塔面板）：
   - 网站 → 添加站点 → 域名：`zhihu.example.com`
   - 站点设置 → 反向代理 → 目标 URL：`http://127.0.0.1:7861`
   - 保存

4. **后台运行**（使用 `screen` 或 `systemd`）：
   ```bash
   # 方法 1：使用 screen
   screen -S zhihu
   cd /www/wwwroot/zhihu_engine
   python web_app_v2.py --host 127.0.0.1 --port 7861
   # 按 Ctrl+A, 再按 D 离开 screen
   
   # 方法 2：使用 systemd（推荐）
   # 参考 deploy/zhihu-engine.service 文件
   ```

5. **访问**：
   浏览器打开 `http://zhihu.example.com`

### Docker 部署（可选）

```bash
# 1. 构建镜像
docker build -t zhihu-engine .

# 2. 运行容器
docker run -d \
  -p 7861:7861 \
  -v $(pwd)/config.ini:/app/config.ini \
  --name zhihu-engine \
  zhihu-engine

# 3. 访问
# 浏览器打开 http://localhost:7861
```

---

## 📖 使用指南

### 1. 完整工作流（推荐）

1. 打开 Web 界面（本地或公网链接）
2. 切换到「🚀 完整工作流」Tab
3. 输入主题，例如：`35岁职场危机，我该怎么办`
4. 点击「启动完整流程」
5. 等待约 1-3 分钟，6 个模块结果陆续展示
6. 也可切换到各单模块 Tab，单独体验某个功能

**推荐体验主题**：
- `35岁职场危机` — 展示完整辩证分析能力
- `如何提升职场竞争力` — 展示灵感激发 + 大纲生成
- `AI写作如何避免被平台识别` — 展示反 AI 痕迹精加工

### 2. 单模块使用

每个模块可以独立使用：

| 模块 | 功能 | 适用场景 |
|------|------|----------|
| 💡 灵感激发 | 生成高流量标题 + 创作角度分析 | 不知道写什么时 |
| 📋 结构化梳理 | 生成知乎风格大纲 + 论点论据 | 有主题但需要结构 |
| ✨ 内容精加工 | 初稿扩写 + 去 AI 痕迹 + 合规自检 | 有草稿但需要润色 |
| ⚖️ 观点辩证 | 多立场分析 + 正反方论据 + 偏见检测 | 需要深度内容 |
| 🎨 多模态辅助 | 视觉策略 + 思维导图 + 流程图 | 需要可视化内容 |
| 🚀 一键发布 | 标题 SEO 优化 + 话题标签 + 平台布局 | 准备发布前最后检查 |

### 3. 命令行模式（高级）

```bash
# 命令行模式（无需 Web 界面）
python launch.py --cli --module full --topic "35岁职场危机" --type 回答

# 仅检查环境
python launch.py --check

# 启动 Web 界面（默认行为）
python launch.py --port 7861 --host 0.0.0.0 --share
```

---

## 📂 文件结构

```
zhihu_engine/
├── web_app_v2.py              # Web 界面主入口（支持 --share 公网分享）
├── launch.py                  # 统一启动器（支持命令行参数）
├── main.py                    # 命令行入口
├── config.ini                 # API 配置（需填写你的 Key）
├── config.ini.example         # 配置模板（参考）
├── requirements.txt           # Python 依赖（pip）
├── pyproject.toml            # Python 依赖（现代打包标准）
├── diagnose_llm.py            # LLM 客户端诊断脚本
├── deploy_fix.sh              # Linux 一键修复脚本
├── deploy_fix.bat             # Windows 一键修复脚本
├── 启动.bat                   # Windows 一键启动脚本
│
├── stages/                     # 6 个 Stage 实现
│   ├── inspiration/stage.py   # 灵感激发
│   ├── outline/stage.py       # 结构化梳理
│   ├── polish/stage.py        # 内容精加工
│   ├── debate/stage.py        # 观点辩证
│   ├── visual/stage.py        # 多模态辅助
│   └── publish/stage.py      # 发布准备
│
├── foundation/                 # 基础框架
│   └── planning/stage.py     # StageRunner 基类（PDCA 循环）
│
├── configs/                    # 配置和知识库
│   ├── knowledge/             # 7 个知识库模块（Markdown）
│   ├── templates/             # 输出模板
│   └── prompts/               # Prompt 模板
│
├── workspace/                  # 工作空间
│   ├── outputs/               # 输出文件（评委可直接查看）
│   ├── logs/                  # 运行日志
│   └── memory/                # 对话记忆
│
└── docs/                      # 文档
    ├── 知乎灵感引擎_产品说明_参赛版.md
    ├── 知乎灵感引擎_用户手册_v1.0.docx
    └── WEB界面使用说明.md
```

---

## ❓ 常见问题

### Q1：启动时报错 `TypeError: unhashable type: 'dict'`

**原因**：Jinja2 3.1.x 与 Gradio 4.x 不兼容。

**解决**：
```bash
pip install --upgrade 'gradio>=6.0.0'
pip install --upgrade 'jinja2>=3.1.5' 'markupsafe>=2.1.0'
```
或运行一键修复脚本：`bash deploy_fix.sh`

---

### Q2：启动时报错 `Client.init() got an unexpected keyword argument 'proxies'`

**原因**：OpenAI SDK 1.0.0+ 已移除 `proxies` 参数。

**解决**：
1. 检查 `config.ini` 是否有 `proxies` 配置，如有请删除
2. 检查代码中的 `OpenAI()` 初始化，确保没有传入 `proxies` 参数
3. OpenAI SDK 1.x 的正确初始化方式：
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key="your-key",
       base_url="https://...",  # 可选
       timeout=60.0,  # 直接使用秒数，不需要 httpx.Timeout
   )
   ```

---

### Q3：启动时报错 `Pandas requires version '3.1.5' or newer of 'jinja2'`

**原因**：Pandas 需要 Jinja2 >= 3.1.5，但安装了旧版本。

**解决**：
```bash
pip install --upgrade 'jinja2>=3.1.5' 'markupsafe>=2.1.0'
```

---

### Q4：如何在服务器后台运行？

**方法 1：使用 `screen`**
```bash
screen -S zhihu
cd /www/wwwroot/zhihu_engine
python web_app_v2.py --host 127.0.0.1 --port 7861
# 按 Ctrl+A, 再按 D 离开 screen
# 恢复：screen -r zhihu
```

**方法 2：使用 `systemd`（推荐）**
创建 `/etc/systemd/system/zhihu-engine.service`：
```ini
[Unit]
Description=Zhihu Engine Web UI
After=network.target

[Service]
Type=simple
User=www
WorkingDirectory=/www/wwwroot/zhihu_engine
ExecStart=/usr/bin/python3 /www/wwwroot/zhihu_engine/web_app_v2.py --host 127.0.0.1 --port 7861
Restart=always

[Install]
WantedBy=multi-user.target
```
然后执行：
```bash
sudo systemctl daemon-reload
sudo systemctl enable zhihu-engine
sudo systemctl start zhihu-engine
sudo systemctl status zhihu-engine
```

---

### Q5：如何配置 Nginx 反向代理（宝塔面板）？

1. 宝塔面板 → 网站 → 添加站点
2. 域名：`zhihu.example.com`（替换为你的域名）
3. 站点设置 → 反向代理 → 添加反向代理
   - 代理名称：`zhihu_engine`
   - 目标 URL：`http://127.0.0.1:7861`
   - 发送域名：`$host`
4. 保存
5. 浏览器访问 `http://zhihu.example.com`

---

### Q6：如何升级到最新版本？

```bash
cd /www/wwwroot/zhihu_engine
git pull origin main  # 或 master
pip install -r requirements.txt
python diagnose_llm.py  # 验证依赖
```

---

## 📄 参赛材料清单

| 材料 | 状态 | 文件 |
|------|------|------|
| 可运行 Demo 链接 | ✅ | 运行 `python web_app_v2.py --share` 生成 |
| 产品说明介绍 | ✅ | `知乎灵感引擎_产品说明_参赛版.md` |
| 输出示例文件 | ✅ | `workspace/outputs/*.md` |
| 源代码 | ✅ | 全部 `.py` 文件 |
| 用户手册 | ✅ | `知乎灵感引擎_用户手册_v1.0.docx` |
| 参赛提交指南 | ✅ | `知乎比赛_参赛提交指南.md` |
| PPT 展示 | ✅ | `知乎灵感引擎分享.pptx` |

---

## 📞 联系与反馈

- 问题反馈：请在 GitHub Issues 提交
- 功能建议：欢迎提交 Pull Request
- 紧急问题：请通过邮箱联系

---

## 📜 许可证

MIT License

---

**最后更新**：2026年5月13日  
**版本**：v1.0.0  
**开发者**：个人开发者
