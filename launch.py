#!/usr/bin/env python3
"""
知乎灵感引擎 - 统一启动器
直接使用命令行参数启动，无交互式菜单
支持 Windows/Linux/Mac 跨平台
"""
import sys
import os
import subprocess
import argparse
from pathlib import Path

# ── 颜色支持 ──────────────────────────────────────────────
class Color:
    """终端颜色支持"""
    if sys.platform == "win32" and not os.environ.get("TERM"):
        # Windows默认终端不支持ANSI
        GREEN = YELLOW = BLUE = RED = RESET = ""
    else:
        GREEN = "\033[92m"
        YELLOW = "\033[93m"
        BLUE = "\033[94m"
        RED = "\033[91m"
        RESET = "\033[0m"

# ── 环境检测 ──────────────────────────────────────────────
def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print(f"{Color.RED}❌ Python版本过低：{sys.version}{Color.RESET}")
        print(f"   需要Python 3.8+，请升级Python")
        return False
    print(f"{Color.GREEN}✅ Python版本：{sys.version.split()[0]}{Color.RESET}")
    return True

def check_dependencies():
    """检查依赖包"""
    missing = []
    for pkg in ["gradio", "openai"]:
        try:
            __import__(pkg)
            print(f"{Color.GREEN}✅ {pkg} 已安装{Color.RESET}")
        except ImportError:
            missing.append(pkg)
            print(f"{Color.RED}❌ {pkg} 未安装{Color.RESET}")
    
    if missing:
        print(f"\n{Color.YELLOW}⚠️  缺失依赖：{', '.join(missing)}{Color.RESET}")
        print(f"   请运行：pip install {' '.join(missing)}")
        return False
    return True

def check_config():
    """检查配置文件"""
    config_path = Path(__file__).parent / "config.ini"
    if not config_path.exists():
        print(f"{Color.RED}❌ 配置文件不存在：{config_path}{Color.RESET}")
        example_path = config_path.with_suffix(".ini.example")
        if example_path.exists():
            print(f"   发现示例文件：{example_path}")
            print(f"   请复制为 config.ini 并填写API key")
        else:
            print(f"   请创建 config.ini 并填写API配置")
        return False
    
    import configparser
    cfg = configparser.ConfigParser()
    cfg.read(config_path, encoding="utf-8")
    try:
        api_key = cfg["api"]["api_key"].strip()
        if api_key == "YOUR_KEY" or not api_key:
            print(f"{Color.YELLOW}⚠️  API key未配置{Color.RESET}")
            print(f"   请编辑 config.ini，将 api_key 改为你的API key")
            return False
        print(f"{Color.GREEN}✅ 配置文件正常{Color.RESET}")
        return True
    except Exception as e:
        print(f"{Color.RED}❌ 配置文件格式错误：{e}{Color.RESET}")
        return False

def check_port(port: int):
    """检查端口是否占用"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("0.0.0.0", port))
        sock.close()
        return True
    except OSError:
        print(f"{Color.YELLOW}⚠️  端口 {port} 已被占用{Color.RESET}")
        return False

# ── 启动函数 ──────────────────────────────────────────────
def launch_web(share=False, port=7861, host="0.0.0.0"):
    """启动Web界面"""
    if not share and not check_port(port):
        print(f"   请更换端口（使用 --port <port>）或关闭占用端口的程序")
        return False
    
    cmd = [sys.executable, "web_app_v2.py"]
    if share:
        cmd.append("--share")
    cmd.extend(["--port", str(port)])
    if host != "0.0.0.0":
        cmd.extend(["--host", host])
    
    print(f"\n{Color.BLUE}🚀 启动Web界面...{Color.RESET}")
    print(f"   命令：{' '.join(cmd)}")
    print(f"   访问：http://localhost:{port}")
    if share:
        print(f"   {Color.YELLOW}公网分享模式已启用，启动后请复制公网链接{Color.RESET}")
    
    try:
        subprocess.run(cmd, cwd=Path(__file__).parent)
    except KeyboardInterrupt:
        print(f"\n{Color.YELLOW}已停止{Color.RESET}")
    return True

def launch_cli(module="full", topic="职场成长", target_type="回答"):
    """启动命令行模式"""
    cmd = [sys.executable, "main.py", "-t", topic, "--type", target_type, "-m", module]
    
    print(f"\n{Color.BLUE}🚀 启动命令行模式...{Color.RESET}")
    print(f"   命令：{' '.join(cmd)}")
    
    try:
        subprocess.run(cmd, cwd=Path(__file__).parent)
    except KeyboardInterrupt:
        print(f"\n{Color.YELLOW}已停止{Color.RESET}")
    return True

# ── 主函数 ──────────────────────────────────────────────
def check_environment():
    """检查环境（完整检测）"""
    print(f"\n{Color.BLUE}🔍 检查环境...{Color.RESET}")
    results = [
        check_python_version(),
        check_dependencies(),
        check_config(),
    ]
    if all(results):
        print(f"\n{Color.GREEN}✅ 环境检查通过！{Color.RESET}")
        return True
    else:
        print(f"\n{Color.YELLOW}⚠️  环境检查未通过，请根据上述提示修复{Color.RESET}")
        return False

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="知乎灵感引擎 - 统一启动器")
    parser.add_argument("--share", action="store_true", help="启用公网分享模式")
    parser.add_argument("--port", type=int, default=7861, help="端口号（默认7861）")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host地址（默认0.0.0.0）")
    parser.add_argument("--cli", action="store_true", help="命令行模式")
    parser.add_argument("--module", "-m", default="full", help="模块（默认full）")
    parser.add_argument("--topic", "-t", default="职场成长", help="主题（默认'职场成长'）")
    parser.add_argument("--type", default="回答", choices=["回答", "文章", "想法"], help="内容类型")
    parser.add_argument("--check", action="store_true", help="仅检查环境")
    
    args = parser.parse_args()
    
    if args.check:
        check_environment()
    elif args.cli:
        launch_cli(module=args.module, topic=args.topic, target_type=args.type)
    else:
        launch_web(share=args.share, port=args.port, host=args.host)

if __name__ == "__main__":
    main()
