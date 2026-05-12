@echo off
chcp 65001 >nul
cd /d "%~dp0"
python main.py --module inspiration --topic "职场成长" --type "回答"
pause
