@echo off
REM 知乎灵感引擎 - Windows 依赖修复脚本
REM 统一使用 Gradio 6.x + Jinja2 >= 3.1.5
REM 解决 Gradio 与 Jinja2 版本冲突问题

setlocal EnableDelayedExpansion

echo ==========================================
echo   知乎灵感引擎 - 依赖修复脚本
echo   方案：Gradio 6.x + Jinja2 ^>= 3.1.5
echo ==========================================
echo.

REM 检测 Python
where python >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON=python
    goto :found_python
)

where python3 >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON=python3
    goto :found_python
)

echo ❌ 未找到 Python！请先安装 Python 3.8+
echo 下载地址: https://www.python.org/downloads/
pause
exit /b 1

:found_python
echo ✅ Python 路径:
%PYTHON% --version
echo.

REM 备份当前环境（可选）
echo ==========================================
echo 📦 步骤 1: 备份当前环境（可选）
echo ==========================================
set /p BACKUP="是否导出当前依赖列表作为备份？[y/N] "
if /i "!BACKUP!"=="y" (
    %PYTHON% -m pip freeze > requirements_backup_%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%%time:~6,2%.txt 2>nul
    echo ✅ 备份完成
)
echo.

REM 升级核心依赖
echo ==========================================
echo 📦 步骤 2: 升级核心依赖
echo ==========================================
echo.
echo 🔧 正在升级 Gradio 到 6.x...
%PYTHON% -m pip install --upgrade "gradio>=6.0.0"

echo.
echo 🔧 正在升级 Jinja2 到 ^>= 3.1.5...
%PYTHON% -m pip install --upgrade "jinja2>=3.1.5" "markupsafe>=2.1.0"

echo.
echo 🔧 正在安装/升级 Pandas...
%PYTHON% -m pip install --upgrade "pandas>=1.3.0"

echo.
echo 🔧 正在安装/升级 OpenAI 客户端...
%PYTHON% -m pip install --upgrade "openai>=1.0.0"

echo.
echo ✅ 核心依赖安装完成！
echo.

REM 验证安装
echo ==========================================
echo 🧪 步骤 3: 验证安装
echo ==========================================
echo.
echo 📋 已安装的版本：
%PYTHON% -m pip show gradio jinja2 markupsafe pandas openai 2>nul | findstr /B "Name Version"
echo.

echo 🧪 测试导入...
%PYTHON% -c "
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
" || (
    echo ❌ 依赖验证失败！
    pause
    exit /b 1
)

echo.
echo ==========================================
echo ✅ 修复完成！
echo ==========================================
echo.
echo 下一步：
echo 1. 启动界面: python web_app_v2.py --port 7861
echo 2. 公网分享: python web_app_v2.py --share --port 7861
echo 3. 访问: http://localhost:7861
echo.
echo 📖 详细文档: WEB界面使用说明.md
echo.
pause
