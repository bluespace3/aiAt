#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code Confirmation Hook
只在需要用户确认时播放提示音
"""

import sys
import os

def play_confirmation_sound():
    """播放确认通知声音（滴滴两声）"""
    try:
        if sys.platform == "win32":
            try:
                import winsound
                # 播放两次表示需要确认
                winsound.Beep(1000, 200)  # 1000Hz, 200ms
                winsound.Beep(1000, 200)  # 重复一次
            except ImportError:
                pass
        print("🔔 需要人工确认通知已发送")
    except Exception as e:
        print(f"播放声音时出错: {e}")

def main():
    """主函数"""
    # 可以通过环境变量或其他方式判断是否需要播放声音
    # 目前直接播放，因为PreToolUse钩子只在需要时触发
    play_confirmation_sound()

if __name__ == "__main__":
    main()