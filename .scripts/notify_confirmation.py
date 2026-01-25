#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code 人工确认通知脚本
在需要人工确认时发出通知声音
"""

import sys
import os
import platform

def play_confirmation_sound():
    """播放确认通知声音"""
    system = platform.system()

    if system == "Windows":
        try:
            import winsound
            # 播放系统询问声音（比普通通知更明显）
            winsound.MessageBeep(winsound.MB_ICONQUESTION)
        except ImportError:
            # 备用：播放普通通知声音
            try:
                import subprocess
                subprocess.run(["powershell", "-c", "[System.Media.SystemSounds]::Question.Play()"],
                             capture_output=True, timeout=2)
            except:
                # 最后备用：终端响铃
                print("\a", end="")
    elif system == "Darwin":  # macOS
        try:
            import subprocess
            subprocess.run(["afplay", "/System/Library/Sounds/Hero.aiff"],
                         capture_output=True, timeout=2)
        except:
            pass
    else:  # Linux
        try:
            import subprocess
            subprocess.run(["paplay", "/usr/share/sounds/freedesktop/stereo/dialog-question.oga"],
                         capture_output=True, timeout=2)
        except:
            # 备用：终端响铃
            print("\a", end="")

def main():
    """主函数"""
    message = "需要人工确认！"

    # 播放确认通知声音
    play_confirmation_sound()

    print(f"🔔 {message}")

if __name__ == "__main__":
    main()