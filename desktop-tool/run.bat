@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动知识库桌面工具...
pip install -r requirements.txt -q
python main.py
pause
