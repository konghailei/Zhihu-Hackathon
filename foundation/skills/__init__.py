"""
Skills工具包
"""
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class SkillResult:
    """Skill统一返回类型"""
    ok: bool
    data: any = None
    error: str = ""


def parse_json(text: str) -> SkillResult:
    """尝试解析JSON"""
    import json
    try:
        # 尝试提取markdown代码块
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            text = text[start:end].strip()
        elif "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            text = text[start:end].strip()
        
        data = json.loads(text)
        return SkillResult(ok=True, data=data)
    except Exception as e:
        return SkillResult(ok=False, error=f"JSON解析失败: {e}")


def parse_lines(text: str, separator: str = "\n") -> SkillResult:
    """按行解析"""
    lines = [l.strip() for l in text.split(separator) if l.strip()]
    return SkillResult(ok=True, data=lines)


def parse_markdown_table(text: str) -> SkillResult:
    """解析Markdown表格"""
    lines = text.strip().split("\n")
    if len(lines) < 2:
        return SkillResult(ok=False, error="表格需要至少2行")
    
    headers = [h.strip() for h in lines[0].split("|") if h.strip()]
    rows = []
    for line in lines[2:]:  # 跳过表头和分隔符
        cells = [c.strip() for c in line.split("|") if c.strip()]
        if cells:
            rows.append(cells)
    
    return SkillResult(ok=True, data={"headers": headers, "rows": rows})
