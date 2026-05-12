"""
PDCA循环引擎
Plan-Do-Check-Act: 生成 → 评审 → 重试
"""

# 触发"重置prompt"的错误关键词
_RESET_TRIGGERS = [
    "输出重复",
    "格式损坏", 
    "内容截断",
    "输出异常",
]


def _is_corruption(issues: list) -> bool:
    for issue in issues:
        for kw in _RESET_TRIGGERS:
            if kw in issue:
                return True
    return False


def run(runner, unit_id: str, system_prompt: str, user_prompt: str,
        review_fn, max_tokens: int = 2000, temperature: float = 0.7) -> dict:
    """
    PDCA循环：调用LLM → 评审 → 通过则返回，不通过则重试
    
    重试策略：
    - 正常问题：携带反馈重试
    - 损坏/复读：重置prompt重试
    """
    original_prompt = user_prompt
    last_response = ""
    last_issues = []
    prev_response = None
    
    for attempt in range(runner.max_retry):
        attempt_num = attempt + 1
        runner.show(f"  LLM调用中... (第{attempt_num}次)")
        
        # Do: 调用LLM
        llm_result = runner.llm_call(
            system_prompt, user_prompt, max_tokens, temperature
        )
        
        if not llm_result["ok"]:
            runner.log(f"LLM调用失败: {llm_result['error']}", "ERROR")
            user_prompt = original_prompt  # 重置
            continue
        
        last_response = llm_result["data"]
        runner.show(f"  评审中... (第{attempt_num}次)")
        
        # Check: 评审
        try:
            issues = review_fn(llm_result["data"])
        except Exception as e:
            issues = [f"评审函数异常: {e}"]
        
        runner.log_conversation(
            unit_id, system_prompt, user_prompt,
            last_response, attempt_num, issues
        )
        
        if not issues:
            runner.log(f"单元{unit_id}评审通过")
            return {"status": "done", "data": last_response}
        
        # Act: 决定重试策略
        runner.show(f"  发现{len(issues)}个问题:")
        for i in issues[:3]:
            print(f"    · {i}")
        
        is_same = prev_response and last_response.strip() == prev_response.strip()
        
        if is_same or _is_corruption(issues):
            # 损坏/复读：重置prompt
            runner.show("  ⚠️ 检测到输出异常，使用干净prompt重试...")
            user_prompt = original_prompt
        else:
            # 正常问题：追加反馈
            user_prompt = original_prompt + (
                f"\n\n【评审反馈】\n"
                + "\n".join(f"- {i}" for i in issues[:5])
                + "\n\n请修正后重新输出。"
            )
        
        prev_response = last_response
        last_issues = issues
    
    # 超过重试次数
    return {
        "status": "failed",
        "error": f"重试{runner.max_retry}次未通过评审。最后问题: {'; '.join(last_issues[:3])}"
    }
