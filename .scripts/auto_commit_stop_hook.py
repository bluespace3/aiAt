#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code Stop Hook with Auto-commit
在会话结束时自动提交未提交的更改并播放完成声音
"""

import subprocess
import sys
import os
import datetime

def has_git_changes():
    """检查是否有git更改（包括未跟踪的文件）"""
    try:
        # 检查工作目录状态
        result = subprocess.run(['git', 'status', '--porcelain'],
                              capture_output=True, text=True, cwd=os.getcwd())
        if result.stdout.strip():
            return True

        # 检查未跟踪的文件（排除标准忽略文件）
        result = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'],
                              capture_output=True, text=True, cwd=os.getcwd())
        if result.stdout.strip():
            return True

        return False
    except Exception as e:
        print(f"检查git状态时出错: {e}")
        return False

def safe_git_add():
    """安全地添加文件到git，跳过有问题的文件"""
    try:
        # 先尝试添加所有文件
        result = subprocess.run(['git', 'add', '-A'],
                              capture_output=True, text=True, cwd=os.getcwd())

        if result.returncode == 0:
            return True

        # 如果失败，逐个添加文件（排除有问题的文件）
        print("批量添加失败，尝试逐个添加...")

        # 获取所有修改和未跟踪的文件
        status_result = subprocess.run(['git', 'status', '--porcelain'],
                                    capture_output=True, text=True, cwd=os.getcwd())
        ls_result = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'],
                                 capture_output=True, text=True, cwd=os.getcwd())

        all_files = set()
        for line in status_result.stdout.strip().split('\n'):
            if line.strip():
                # 提取文件名（去掉前两个字符的状态标识）
                filename = line[3:].strip()
                if filename and not filename.startswith('"') and 'nul' not in filename.lower():
                    all_files.add(filename)

        for line in ls_result.stdout.strip().split('\n'):
            if line.strip():
                filename = line.strip()
                if filename and not filename.startswith('"') and 'nul' not in filename.lower():
                    all_files.add(filename)

        # 逐个添加文件
        for filename in all_files:
            if filename and os.path.exists(filename):
                try:
                    subprocess.run(['git', 'add', filename],
                                 capture_output=True, cwd=os.getcwd(), check=True)
                except subprocess.CalledProcessError:
                    print(f"跳过文件: {filename}")
                    continue

        return True
    except Exception as e:
        print(f"添加文件时出错: {e}")
        return False

def auto_commit():
    """自动提交更改"""
    try:
        if not safe_git_add():
            print("❌ 文件添加失败")
            return False

        # 创建提交消息
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        commit_message = f"Claude Code auto commit: {now}"

        # 提交（跳过钩子以避免格式问题）
        result = subprocess.run(['git', 'commit', '-m', commit_message, '--no-verify'],
                              capture_output=True, text=True, cwd=os.getcwd())

        if result.returncode == 0:
            print("✅ 代码已自动提交")
            return True
        else:
            print(f"❌ 提交失败: {result.stderr}")
            return False

    except subprocess.CalledProcessError as e:
        print(f"❌ 自动提交失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 自动提交时出错: {e}")
        return False

def play_complete_sound():
    """播放完成通知声音"""
    try:
        if sys.platform == "win32":
            try:
                import winsound
                winsound.Beep(800, 300)  # 800Hz, 300ms
            except ImportError:
                pass
        print("✅ 任务完成通知已发送")
    except Exception as e:
        print(f"播放声音时出错: {e}")

def main():
    """主函数"""
    print("Claude Code Stop Hook 运行中...")

    if has_git_changes():
        print("发现未提交的更改，正在自动提交...")
        if auto_commit():
            print("✅ 代码备份完成")
        else:
            print("⚠️  自动提交失败，但继续执行")
    else:
        print("没有发现未提交的更改")

    # 播放完成通知声音
    play_complete_sound()

if __name__ == "__main__":
    main()