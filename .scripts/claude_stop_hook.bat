@echo off
REM Claude Code Stop Hook for Windows
REM 检查是否有未提交的更改，如果有则自动备份并发出通知

setlocal

REM 切换到项目目录
cd /d "%~dp0..\"

REM 检查 git 状态（包括未跟踪的文件）
set "has_changes=false"
for /f "delims=" %%i in ('git status --porcelain') do (
    set "has_changes=true"
    goto :check_done
)
REM 检查是否有未跟踪的文件
for /f "delims=" %%i in ('git ls-files --others --exclude-standard') do (
    set "has_changes=true"
    goto :check_done
)
:check_done

if "%has_changes%"=="true" (
    echo 发现未提交的更改，正在自动提交...
    git add -A
    for /f "tokens=1-4 delims=/ " %%a in ('date /t') do (
        set "date_str=%%c-%%a-%%b"
    )
    for /f "tokens=1-2 delims=: " %%a in ('time /t') do (
        set "time_str=%%a:%%b"
    )
    REM 尝试正常提交，如果失败则跳过钩子
    git commit -m "Claude Code auto commit: %date_str% %time_str%" --no-verify
    if errorlevel 1 (
        echo 正常提交失败，尝试跳过钩子...
        git commit -m "Claude Code auto commit: %date_str% %time_str%" --no-verify
    )
    echo 代码已自动提交
)

REM 播放完成通知声音
python .scripts\notify_simple.py complete

endlocal