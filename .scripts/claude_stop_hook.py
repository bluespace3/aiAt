#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code Stop Hook for Windows
检查是否有未提交的更改，如果有则自动备份并发出通知
"""

import os
import subprocess
import sys
import datetime

def has_git_changes():
    """检查是否有git更改（包括未跟踪的文件）"""
    try:
        # 检查工作目录状态
        result = subprocess.run(['git', 'status', '--porcelain'],
                              capture_output=True, text=True, cwd=os.getcwd())
        if result.stdout.strip():
            return True

        # 检查未跟踪的文件
        result = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'],
                              capture_output=True, text=True, cwd=os.getcwd())
        if result.stdout.strip():
            return True

        return False
    except Exception as e:
        print(f"检查git状态时出错: {e}")
        return False

def auto_commit():
    """自动提交更改"""
    try:
        # 添加所有更改
        subprocess.run(['git', 'add', '-A'], cwd=os.getcwd(), check=True)

        # 创建提交消息
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        commit_message = f"Claude Code auto commit: {now}"

        # 提交（跳过钩子以避免格式问题）
        subprocess.run(['git', 'commit', '-m', commit_message, '--no-verify'],
                      cwd=os.getcwd(), check=True)
        print("代码已自动提交")
        return True
    except subprocess.CalledProcessError as e:
        print(f"自动提交失败: {e}")
        return False
    except Exception as e:
        print(f"自动提交时出错: {e}")
        return False

def play_complete_sound():
    """播放完成通知声音"""
    try:
        # 使用现有的notify_simple.py
        subprocess.run([sys.executable, '.scripts/notify_simple.py', 'complete'],
                      cwd=os.getcwd())
    except Exception as e:
        print(f"播放声音时出错: {e}")

def main():
    """主函数"""
    print("Claude Code Stop Hook 运行中...")

    if has_git_changes():
        print("发现未提交的更改，正在自动提交...")
        if auto_commit():
            print("✅ 代码已自动提交")
        else:
            print("❌ 自动提交失败")
    else:
        print("没有发现未提交的更改")

    # 播放完成通知声音
    play_complete_sound()
    print("🔔 完成通知已发送")

if __name__ == "__main__":
    main()