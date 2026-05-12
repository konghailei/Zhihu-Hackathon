@echo off
chcp 65001 >nul
echo =========================================
echo    知乎灵感引擎 Web界面 启动器
echo =========================================
echo.
echo [1] 启动新版本 Web界面 v2 (推荐)
echo [2] 启动旧版本 Web界面 v1
echo [3] 启动公网分享模式（生成外网访问链接）
echo [Q] 退出
echo.
set /p choice=请选择 (1-3, Q退出):

if "%choice%"=="1" goto v2
if "%choice%"=="2" goto v1
if "%choice%"=="3" goto share
if "%choice%"=="q" goto end
if "%choice%"=="Q" goto end

:v2
echo.
echo 正在启动 Web界面 v2...
python web_app_v2.py
goto end

:v1
echo.
echo 正在启动 Web界面 v1...
python web_app.py
goto end

:share
echo.
echo 正在启动公网分享模式...
echo 启动后，请在终端中复制 "Running on public URL:" 后的链接
echo 该链接有效期约72小时，可发给评委远程体验
python web_app_v2.py --share --port 7861
goto end

:end
pause
