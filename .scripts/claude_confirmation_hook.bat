@echo off
REM Claude Code Confirmation Hook for Windows
REM 在需要人工确认时发出通知

setlocal

REM 切换到项目目录
cd /d "%~dp0..\"

REM 播放确认通知声音
python .scripts\notify_simple.py confirmation

endlocal