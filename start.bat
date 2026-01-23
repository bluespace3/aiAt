@echo off
REM 启动桌面AI宠物应用（混合模式：悬浮图标 + Flet聊天窗口）

cd /d %~dp0
echo ========================================
echo    桌面AI宠物应用
echo ========================================
echo.
echo 模式：悬浮图标 + Flet聊天窗口
echo 启动方式：双击悬浮图标打开聊天窗口
echo.

REM 检查虚拟环境
if exist ".venv\Scripts\activate.bat" (
    echo 使用虚拟环境...
    call .venv\Scripts\activate.bat
    python src\main.py
) else (
    echo 使用系统Python...
    python src\main.py
)

pause
