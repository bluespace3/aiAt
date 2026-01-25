#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code Stop Hook - Simple Version
"""

import subprocess
import sys
import os

def main():
    try:
        # 播放完成声音
        subprocess.run([sys.executable, '-c', '''
import platform, sys
if platform.system() == "Windows":
    try:
        import winsound
        winsound.Beep(800, 300)
    except:
        pass
print("✅ 任务完成通知已发送")
'''], cwd=os.getcwd())

        print("Stop hook completed successfully")
    except Exception as e:
        print(f"Stop hook error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()