@echo off
chcp 65001 >nul
echo =========================================
echo    知乎灵感引擎 - 统一启动器
echo =========================================
echo.
echo [1] 启动统一启动器（推荐）
echo [2] 启动Web界面（旧版）
echo [3] 启动Web界面 v2（旧版）
echo [Q] 退出
echo.
set /p choice=请选择 (1-3, Q退出):

if "%choice%"=="1" goto launch
if "%choice%"=="2" goto v1
if "%choice%"=="3" goto v2
if "%choice%"=="q" goto end
if "%choice%"=="Q" goto end

:launch
echo.
echo 正在启动统一启动器...
python launch.py
goto end

:v1
echo.
echo 正在启动 Web界面 v1...
python web_app.py
goto end

:v2
echo.
echo 正在启动 Web界面 v2...
python web_app_v2.py
goto end

:end
pause
