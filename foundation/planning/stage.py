"""
知乎灵感引擎 - StageRunner基类
基于bdd_agent_01的成熟架构，针对知乎内容创作场景定制
"""
import configparser
import io
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from openai import OpenAI

# Windows UTF-8 编码兼容
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
elif sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


# ── 产出摘要 ────────────────────────────────────────────────

@dataclass
class MergeOutput:
    """统一的产出返回类型"""
    path: str = ""
    checksum: str = ""
    entries: Optional[List[dict]] = None
    data: Dict[str, Any] = field(default_factory=dict)
    """data 用于向下游传递结构化信息，例如:
      - InspirationStage → {"selected_title": "...", "titles": [...]}
      - OutlineStage     → {"outline_text": "..."}
      - PolishStage      → {"polished_text": "..."}
    """


# ── 上下文数据类 ──────────────────────────────────────────────

@dataclass
class ZhihuContext:
    """知乎创作上下文"""
    topic: str = ""           # 当前主题
    target_type: str = ""      # 回答/文章/想法
    target_platform: str = "知乎"
    keywords: List[str] = field(default_factory=list)
    tone: str = "专业易懂"    # 语气风格
    user_history: List[Dict] = field(default_factory=list)  # 历史创作
    
    # 跨模块数据传递
    inspiration_result: Dict = field(default_factory=dict)  # 灵感激发结果
    outline_result: Dict = field(default_factory=dict)       # 大纲结果
    polish_result: Dict = field(default_factory=dict)        # 精加工结果
    debate_result: Dict = field(default_factory=dict)        # 辩证分析结果
    visual_result: Dict = field(default_factory=dict)         # 多模态结果
    publish_result: Dict = field(default_factory=dict)       # 发布准备结果
    # user_content: 用户直接提供的原文（供润色/精加工使用）
    # 结构：{"content": "原文内容"} 或空 dict
    user_content: Dict = field(default_factory=dict)


# ── StageRunner 基类 ─────────────────────────────────────────

class StageRunner:
    """知乎灵感引擎Stage基类，模板方法模式"""
    
    def __init__(self, agent_dir: Path):
        self.agent_dir = agent_dir
        self._load_config()
        self._setup_workspace()
        self._init_llm_client()
        self._results_cache: Dict[str, str] = {}  # 缓存每个工作单元的 LLM 产出
    
    def _load_config(self):
        """加载配置文件"""
        self.cfg = configparser.ConfigParser(inline_comment_prefixes=(';', '#'))
        config_path = self.agent_dir / "config.ini"
        self.cfg.read(config_path, encoding="utf-8")
        
        # API配置（strip去除多余空白）
        self.api_key = self.cfg["api"]["api_key"].strip()
        self.base_url = self.cfg["api"]["base_url"].strip()
        self.model = self.cfg["api"]["model"].strip()
        
        # 路径配置
        self.zhihu_data_dir = self._resolve(self.cfg["paths"]["zhihu_data_dir"])
        self.templates_dir = self._resolve(self.cfg["paths"]["templates_dir"])
        self.prompts_dir = self._resolve(self.cfg["paths"]["prompts_dir"])
        
        # 工作空间
        self.memory_dir = self._resolve(self.cfg["workspace"]["memory_dir"])
        self.log_dir = self._resolve(self.cfg["workspace"]["log_dir"])
        self.output_dir = self._resolve(self.cfg["workspace"]["output_dir"])
        
        # Agent配置
        self.max_retry = int(self.cfg["agent"]["max_retry"])
        self.prompt_set = self.cfg["agent"]["prompt_set"]
    
    def _resolve(self, path_str: str) -> Path:
        """路径解析（支持相对/绝对）"""
        p = Path(path_str)
        if not p.is_absolute():
            p = (self.agent_dir / p).resolve()
        return p
    
    def _setup_workspace(self):
        """创建工作空间目录"""
        for d in [self.memory_dir, self.log_dir, self.output_dir,
                  self.zhihu_data_dir, self.templates_dir, self.prompts_dir]:
            d.mkdir(parents=True, exist_ok=True)
        
        # 日志子目录
        (self.log_dir / "conversations").mkdir(exist_ok=True)
        (self.log_dir / "errors").mkdir(exist_ok=True)
    
    def _init_llm_client(self):
        """初始化LLM客户端（懒加载，调用时才创建）"""
        self._client = None
        self._client_error = None

    @property
    def client(self):
        """懒加载OpenAI客户端，避免初始化时就卡死"""
        if self._client is None and self._client_error is None:
            try:
                # OpenAI SDK 1.x: timeout 直接传秒数（不需要 httpx.Timeout）
                self._client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.base_url,
                    timeout=60.0,  # 总超时 60 秒
                )
            except Exception as e:
                self._client_error = str(e)
                print(f"  ❌ LLM客户端初始化失败: {e}")
        return self._client
    
    # ══════════════════════════════════════════════════════════
    #  子类必须实现的4个方法
    # ══════════════════════════════════════════════════════════
    
    def stage_name(self) -> str:
        """阶段名称"""
        raise NotImplementedError
    
    def list_work_items(self, ctx: ZhihuContext) -> list:
        """列出工作单元"""
        raise NotImplementedError
    
    def process_one(self, item: dict, ctx: ZhihuContext) -> dict:
        """处理单个工作单元"""
        raise NotImplementedError
    
    def merge_results(self, ctx: ZhihuContext) -> MergeOutput:
        """合并结果"""
        raise NotImplementedError
    
    # ══════════════════════════════════════════════════════════
    #  LLM调用（PDCA循环）
    # ══════════════════════════════════════════════════════════
    
    def llm_call(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> dict:
        """
        统一的LLM调用方法
        返回: {"ok": True, "data": "..."} 或 {"ok": False, "error": "..."}
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True,
            )
            
            # 收集流式响应
            content = ""
            for chunk in response:
                if chunk.choices and chunk.choices[0].delta.content:
                    content += chunk.choices[0].delta.content
            
            return {"ok": True, "data": content}
        except Exception as e:
            return {"ok": False, "error": str(e)}
    
    def llm_generate_with_review(
        self,
        unit_id: str,
        system_prompt: str,
        user_prompt: str,
        review_fn,
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> dict:
        """
        LLM调用 + 评审 + 重试循环（PDCA核心）
        """
        from foundation.skills.pdca_loop import run as pdca_run
        
        return pdca_run(
            runner=self,
            unit_id=unit_id,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            review_fn=review_fn,
            max_tokens=max_tokens,
            temperature=temperature,
        )
    
    # ══════════════════════════════════════════════════════════
    #  主循环（模板方法）
    # ══════════════════════════════════════════════════════════
    
    def run(self, topic: str = "", target_type: str = "回答", ctx_data: dict = None):
        """
        主入口方法
        :param ctx_data: 外部注入的上下文数据，用于阶段间数据传递
                         支持 {"inspiration": {...}, "outline": {...}, "content": "..."}
        """
        name = self.stage_name()
        print(f"\n{'═' * 60}")
        print(f"  📝 {name}")
        print(f"{'═' * 60}")
        
        # 构建上下文
        ctx = ZhihuContext(
            topic=topic,
            target_type=target_type,
        )
        # 注入跨阶段数据
        if ctx_data:
            if "inspiration" in ctx_data:
                ctx.inspiration_result = ctx_data["inspiration"] or {}
            if "outline" in ctx_data:
                ctx.outline_result = ctx_data["outline"] or {}
            if "polish" in ctx_data:
                ctx.polish_result = ctx_data["polish"] or {}
            if "debate" in ctx_data:
                ctx.debate_result = ctx_data["debate"] or {}
            if "visual" in ctx_data:
                ctx.visual_result = ctx_data["visual"] or {}
            if "publish" in ctx_data:
                ctx.publish_result = ctx_data["publish"] or {}
            if "user_content" in ctx_data:
                ctx.user_content = ctx_data["user_content"] or {}
            # 兼容旧键名 "polished"（deprecated，将在后续版本移除）
            elif "polished" in ctx_data:
                ctx.user_content = ctx_data["polished"] or {}
        
        # 拆分工作单元
        items = self.list_work_items(ctx)
        if not items:
            print("  ⚠️ 无工作单元")
            return None
        
        print(f"\n  拆分为 {len(items)} 个工作单元：")
        for i, item in enumerate(items):
            desc = item.get("title", item.get("desc", item.get("id", "")))
            print(f"    {i+1}. [{item['id']}] {desc}")
        
        # 处理单元
        for idx, item in enumerate(items):
            unit_id = item.get("id", f"#{idx+1}")
            print(f"\n  {'─' * 50}")
            print(f"  [{idx+1}/{len(items)}] 处理：{unit_id}")
            
            result = self.process_one(item, ctx)
            
            if result.get("status") == "done":
                print(f"  ✅ {unit_id} 完成")
                # 缓存 LLM 产出
                self._results_cache[unit_id] = result.get("data", "")
            else:
                print(f"  ❌ {unit_id} 失败: {result.get('error', '未知错误')}")
        
        # 合并结果
        merge_out = self.merge_results(ctx)
        if merge_out.path:
            print(f"\n  📄 产出文件：{merge_out.path}")
        
        return merge_out
    
    # ══════════════════════════════════════════════════════════
    #  工具方法
    # ══════════════════════════════════════════════════════════
    
    def log(self, msg: str, level: str = "INFO"):
        """写日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_file = self.log_dir / f"{self.stage_name()}.log"
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] [{level}] {msg}\n")
    
    def log_conversation(self, unit_id: str, system: str, user: str, 
                         response: str, attempt: int = 1, issues: list = None):
        """记录LLM对话"""
        conv_file = self.log_dir / "conversations" / f"{unit_id}_v{attempt}.md"
        content = f"""# 对话记录 #{unit_id} (第{attempt}次)

## System Prompt
{system}

## User Prompt
{user}

## LLM Response
{response}
"""
        if issues:
            content += f"\n## 评审问题\n" + "\n".join(f"- {i}" for i in issues)
        
        conv_file.write_text(content, encoding="utf-8")
    
    def show(self, msg: str):
        """友好输出"""
        print(f"  {msg}")
