"""
知识加载器
负责从 configs/knowledge/ 目录加载领域知识，
供各 Stage 在生成 Prompt 时注入专业知识上下文。
"""
from pathlib import Path
from typing import Dict, List, Optional


class KnowledgeLoader:
    """
    统一的知识加载接口。

    用法示例：
        loader = KnowledgeLoader(agent_dir)
        ctx = loader.get_context("inspiration")          # 单模块知识
        ctx = loader.get_context(["topic", "writing"])   # 多模块组合

    返回结构：
        {
            "insight": "...",
            "topic": "...",
            ...
        }
    """

    def __init__(self, agent_dir: Path):
        self.agent_dir = agent_dir
        self.knowledge_dir = self._resolve("configs/knowledge")
        self._cache: Dict[str, str] = {}

    def _resolve(self, path_str: str) -> Path:
        p = Path(path_str)
        if not p.is_absolute():
            p = (self.agent_dir / p).resolve()
        return p

    # ── 知识库注册表 ──────────────────────────────────────────

    # 格式：module_key -> 文件名（不含 .md）
    _REGISTRY: Dict[str, str] = {
        "insight":       "MODULE_1_insight",
        "topic":         "MODULE_2_topic_selection",
        "writing":       "MODULE_3_writing",
        "polish":        "MODULE_4_polish",
        "compliance":    "MODULE_5_compliance",
        "publish_ops":   "MODULE_6_publish_ops",
        "visual":        "MODULE_7_visual",
    }

    @property
    def available_modules(self) -> List[str]:
        """返回所有已注册的知识模块 key。"""
        return list(self._REGISTRY.keys())

    # ── 加载接口 ──────────────────────────────────────────────

    def load(self, module_key: str) -> str:
        """
        加载单个知识模块内容（带缓存）。
        :param module_key: 如 "insight", "topic", "polish" 等
        :return: Markdown 原文内容
        """
        if module_key in self._cache:
            return self._cache[module_key]

        filename = self._REGISTRY.get(module_key)
        if not filename:
            return f"[知识模块 '{module_key}' 未注册，可用模块: {self.available_modules}]"

        file_path = self.knowledge_dir / f"{filename}.md"
        if not file_path.exists():
            return f"[知识文件不存在: {file_path}]"

        try:
            content = file_path.read_text(encoding="utf-8")
            # 移除开头的 H1 标题行（避免注入 prompt 时重复）
            lines = content.splitlines()
            if lines and lines[0].startswith("# "):
                content = "\n".join(lines[1:]).lstrip()
            self._cache[module_key] = content
            return content
        except Exception as e:
            return f"[加载知识文件失败: {e}]"

    def get_context(self, modules: Optional[List[str]] = None) -> str:
        """
        获取多模块组合知识上下文。
        :param modules: 模块 key 列表，如 ["topic", "writing", "compliance"]
                       传入 None 则加载全部已注册模块。
        :return: 合并后的 Markdown 字符串
        """
        keys = modules if modules else list(self._REGISTRY.keys())
        parts = []
        for key in keys:
            content = self.load(key)
            if content and not content.startswith("["):  # 排除加载失败的情况
                header = key.upper().replace("_", " ")
                parts.append(f"\n{'='*40}\n[{header}] 知识\n{'='*40}\n{content}\n")
        return "\n".join(parts)

    def clear_cache(self):
        """清除内部缓存（下次 load 时重新读取文件）。"""
        self._cache.clear()
