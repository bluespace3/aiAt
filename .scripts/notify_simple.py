#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的 Claude Code 通知脚本
使用最可靠的 Windows 声音通知
"""

import sys
import platform

def notify_complete():
    """任务完成通知"""
    if platform.system() == "Windows":
        try:
            import winsound
            # 使用可靠的 beep 声音
            winsound.Beep(800, 300)  # 800Hz, 300ms
        except:
            pass

def notify_confirmation():
    """人工确认通知"""
    if platform.system() == "Windows":
        try:
            import winsound
            # 使用不同的频率表示需要确认
            winsound.Beep(1000, 200)  # 1000Hz, 200ms
            winsound.Beep(1000, 200)  # 重复一次
        except:
            pass

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "complete":
            notify_complete()
            print("✅ 任务完成通知已发送")
        elif sys.argv[1] == "confirmation":
            notify_confirmation()
            print("🔔 需要人工确认通知已发送")
    else:
        notify_complete()