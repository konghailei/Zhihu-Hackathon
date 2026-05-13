#!/bin/bash
# 知乎灵感引擎 - Linux 部署修复脚本
# 统一使用 Gradio 6.x + Jinja2 >= 3.1.5
# 解决 Gradio 与 Jinja2 版本冲突问题

set -e  # 遇到错误立即退出

echo "=========================================="
echo "  知乎灵感引擎 - 依赖修复脚本"
echo "  方案：Gradio 6.x + Jinja2 >= 3.1.5"
echo "=========================================="
echo ""

# 检测 Python 环境
if [ -f "/www/server/pyporject_evn/versions/3.12.13/bin/python" ]; then
    PYTHON="/www/server/pyporject_evn/versions/3.12.13/bin/python"
    PIP="/www/server/pyporject_evn/versions/3.12.13/bin/pip"
    echo "✅ 检测到定制 Python 环境: $PYTHON"
elif command -v python3 &>/dev/null; then
    PYTHON="python3"
    PIP="pip3"
    echo "✅ 使用系统 Python3: $PYTHON"
else
    echo "❌ 未找到 Python！请先安装 Python 3.8+"
    exit 1
fi

echo ""
echo "📍 工作目录: $(pwd)"
echo "🐍 Python 版本: $($PYTHON --version 2>&1)"
echo ""

# 备份当前环境（可选）
echo "=========================================="
echo "📦 步骤 1: 备份当前环境（可选）"
echo "=========================================="
read -p "是否导出当前依赖列表作为备份？[y/N] " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    $PIP freeze > requirements_backup_$(date +%Y%m%d_%H%M%S).txt
    echo "✅ 备份完成"
fi
echo ""

# 升级核心依赖
echo "=========================================="
echo "📦 步骤 2: 升级核心依赖"
echo "=========================================="
echo ""
echo "🔧 正在升级 Gradio 到 6.x..."
$PIP install --upgrade 'gradio>=6.0.0'

echo ""
echo "🔧 正在升级 Jinja2 到 >= 3.1.5..."
$PIP install --upgrade 'jinja2>=3.1.5' 'markupsafe>=2.1.0'

echo ""
echo "🔧 正在安装/升级 Pandas..."
$PIP install --upgrade 'pandas>=1.3.0'

echo ""
echo "🔧 正在安装/升级 OpenAI 客户端..."
$PIP install --upgrade 'openai>=1.0.0'

echo ""
echo "✅ 核心依赖安装完成！"
echo ""

# 验证安装
echo "=========================================="
echo "🧪 步骤 3: 验证安装"
echo "=========================================="
echo ""
echo "📋 已安装的版本："
$PIP show gradio jinja2 markupsafe pandas openai | grep -E "^(Name|Version):" || true
echo ""

echo "🧪 测试导入..."
$PYTHON -c "
import sys
try:
    import gradio
    print(f'✅ Gradio {gradio.__version__}')
except ImportError as e:
    print(f'❌ Gradio 导入失败: {e}')
    sys.exit(1)

try:
    import jinja2
    print(f'✅ Jinja2 {jinja2.__version__}')
except ImportError as e:
    print(f'❌ Jinja2 导入失败: {e}')
    sys.exit(1)

try:
    import pandas
    print(f'✅ Pandas {pandas.__version__}')
except ImportError as e:
    print(f'⚠️  Pandas 导入失败（可选）: {e}')

try:
    import openai
    print(f'✅ OpenAI {openai.__version__}')
except ImportError as e:
    print(f'⚠️  OpenAI 导入失败（可选）: {e}')

print('')
print('✅ 所有核心依赖验证通过！')
" || {
    echo "❌ 依赖验证失败！"
    exit 1
}

echo ""
echo "=========================================="
echo "🚀 步骤 4: 启动测试"
echo "=========================================="
echo ""
echo "执行以下命令启动："
echo "  $PYTHON web_app_v2.py --port 7861"
echo "或（公网分享）："
echo "  $PYTHON web_app_v2.py --share --port 7861"
echo ""

# 检查端口占用
if command -v lsof &>/dev/null; then
    if lsof -i:7861 >/dev/null 2>&1; then
        echo "⚠️  警告: 端口 7861 已被占用"
        echo "占用进程："
        lsof -i:7861 | grep LISTEN || true
        echo ""
        read -p "是否终止占用进程？[y/N] " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            lsof -ti:7861 | xargs kill -9 2>/dev/null || true
            echo "✅ 已终止占用进程"
        fi
    fi
fi

echo ""
echo "=========================================="
echo "✅ 修复完成！"
echo "=========================================="
echo ""
echo "下一步："
echo "1. 启动界面: $PYTHON web_app_v2.py --port 7861"
echo "2. 公网分享: $PYTHON web_app_v2.py --share --port 7861"
echo "3. 访问: http://你的服务器IP:7861"
echo ""
echo "📖 详细文档: WEB界面使用说明.md"
echo ""
