#!/usr/bin/env python3
"""
知乎灵感引擎 - LLM 客户端诊断脚本
用于排查 OpenAI 客户端初始化问题
"""

import sys
import traceback

print("=" * 60)
print("  知乎灵感引擎 - LLM 客户端诊断")
print("=" * 60)
print()

# 1. 检查 OpenAI SDK 版本
print("📦 1. 检查 OpenAI SDK 版本")
print("-" * 60)
try:
    import openai
    print(f"✅ OpenAI SDK 版本: {openai.__version__}")
    
    # 检查版本是否 >= 1.0.0
    version_parts = openai.__version__.split('.')
    major_version = int(version_parts[0])
    if major_version >= 1:
        print(f"✅ 版本正确 (>= 1.0.0)，支持新的 API")
    else:
        print(f"⚠️  版本过旧 (< 1.0.0)，请升级: pip install --upgrade openai")
except ImportError as e:
    print(f"❌ OpenAI SDK 未安装: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ 检查失败: {e}")
    sys.exit(1)

print()

# 2. 检查配置文件
print("📋 2. 检查配置文件 (config.ini)")
print("-" * 60)
try:
    import configparser
    config = configparser.ConfigParser()
    config.read('config.ini')
    
    if 'api' not in config:
        print("❌ 未找到 [api] 配置节")
        sys.exit(1)
    
    api_key = config.get('api', 'api_key', fallback='YOUR_KEY')
    base_url = config.get('api', 'base_url', fallback='')
    
    if api_key == 'YOUR_KEY' or not api_key:
        print("⚠️  api_key 未配置或使用默认值 'YOUR_KEY'")
        print("   请编辑 config.ini，设置正确的 api_key")
    else:
        print(f"✅ api_key: {api_key[:10]}...（已隐藏）")
    
    if base_url:
        print(f"✅ base_url: {base_url}")
    else:
        print("⚠️  base_url 未配置，将使用默认 OpenAI API")
    
    # 检查是否有 proxies 配置
    proxies = config.get('api', 'proxies', fallback=None)
    if proxies:
        print(f"⚠️  检测到 proxies 配置: {proxies}")
        print("   OpenAI SDK 1.0.0+ 已移除 proxies 参数")
        print("   如需使用代理，请通过 http_client 参数设置")
    
except Exception as e:
    print(f"❌ 读取配置文件失败: {e}")
    traceback.print_exc()

print()

# 3. 测试 OpenAI 客户端初始化
print("🧪 3. 测试 OpenAI 客户端初始化")
print("-" * 60)
try:
    from openai import OpenAI
    
    # 测试不同的初始化方式
    test_cases = [
        {
            "name": "基本初始化（无代理）",
            "params": {
                "api_key": api_key if 'api_key' in locals() else "test-key",
                "base_url": base_url if 'base_url' in locals() else None,
                "timeout": 60.0,
            }
        },
        {
            "name": "使用 httpx.Timeout（正确方式）",
            "params": {
                "api_key": api_key if 'api_key' in locals() else "test-key",
                "base_url": base_url if 'base_url' in locals() else None,
                "timeout": 60.0,  # OpenAI SDK 1.x 直接使用秒数
            }
        },
    ]
    
    for test in test_cases:
        print(f"\n🧪 测试: {test['name']}")
        print(f"   参数: {list(test['params'].keys())}")
        try:
            client = OpenAI(**test['params'])
            print(f"   ✅ 初始化成功")
        except TypeError as e:
            print(f"   ❌ 初始化失败: {e}")
            if "unexpected keyword argument" in str(e):
                print(f"   💡 提示: 某个参数不被支持，请检查 OpenAI SDK 版本")
        except Exception as e:
            print(f"   ⚠️  初始化异常（可能是网络问题）: {e}")
    
except ImportError as e:
    print(f"❌ 导入 OpenAI 失败: {e}")
except Exception as e:
    print(f"❌ 测试失败: {e}")
    traceback.print_exc()

print()

# 4. 检查代码中的初始化方式
print("📝 4. 检查代码中的初始化方式")
print("-" * 60)
import os
import re

found_issues = []
for root, dirs, files in os.walk('.'):
    # 跳过隐藏目录和缓存
    dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
    
    for file in files:
        if file.endswith('.py'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # 检查是否有 proxies 参数
                    if re.search(r'proxies\s*=', content):
                        found_issues.append(f"⚠️  {filepath}: 检测到 'proxies=' 参数（OpenAI SDK 1.x 不支持）")
                    
                    # 检查 Timeout 导入方式
                    if 'from httpx import Timeout' in content:
                        found_issues.append(f"⚠️  {filepath}: 使用 'from httpx import Timeout'（OpenAI SDK 1.x 不需要）")
                    
            except Exception as e:
                print(f"   ⚠️  读取 {filepath} 失败: {e}")

if found_issues:
    print("发现潜在问题：")
    for issue in found_issues:
        print(f"   {issue}")
else:
    print("✅ 代码中未检测到明显的初始化问题")

print()

# 5. 给出修复建议
print("💡 5. 修复建议")
print("-" * 60)
print("""
如果看到 "got an unexpected keyword argument 'proxies'" 错误：

1. 检查 config.ini 是否有 proxies 配置
   - 如有，删除或注释掉

2. 检查代码中的 OpenAI() 初始化
   - 确保没有传入 proxies 参数
   - OpenAI SDK 1.x 的正确初始化方式：
     
     from openai import OpenAI
     client = OpenAI(
         api_key="your-key",
         base_url="https://...",  # 可选
         timeout=60.0,  # 直接使用秒数，不需要 httpx.Timeout
     )

3. 如需使用代理，通过 http_client 参数：
   
   import httpx
   client = OpenAI(
       api_key="your-key",
       http_client=httpx.Client(
           proxies="http://proxy.example.com:8080",
       ),
   )

4. 升级到最新的 OpenAI SDK：
   pip install --upgrade openai>=1.0.0

5. 在服务器上运行此脚本：
   python diagnose_llm.py
""")

print("=" * 60)
print("✅ 诊断完成")
print("=" * 60)
print()
