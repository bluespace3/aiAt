#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code Confirmation Hook with TTS
只在需要用户确认时播放提示音，带有频率限制以避免过度打扰
"""

import sys
import os
import time
from pathlib import Path

# 添加hook_utils到路径
hook_utils_path = Path(__file__).parent / "hook_utils"
if str(hook_utils_path) not in sys.path:
    sys.path.insert(0, str(hook_utils_path))

from tts_notifier import TTSNotifier


# 频率限制配置
MIN_NOTIFICATION_INTERVAL = 30  # 最小通知间隔（秒）
LAST_NOTIFICATION_FILE = Path.home() / ".claude" / "last_confirmation.txt"


def should_notify() -> bool:
    """
    检查是否应该播放通知（限制频率）

    Returns:
        True如果应该播放通知，False如果太频繁
    """
    if not LAST_NOTIFICATION_FILE.exists():
        return True

    try:
        last_time = float(LAST_NOTIFICATION_FILE.read_text())
        elapsed = time.time() - last_time
        # 至少30秒间隔
        return elapsed > MIN_NOTIFICATION_INTERVAL
    except Exception:
        return True


def record_notification():
    """记录本次通知时间"""
    try:
        LAST_NOTIFICATION_FILE.parent.mkdir(parents=True, exist_ok=True)
        LAST_NOTIFICATION_FILE.write_text(str(time.time()))
    except Exception as e:
        print(f"⚠️ 无法记录通知时间: {e}")


def play_quick_beep():
    """播放快速蜂鸣声（立即播放，无延迟）"""
    try:
        if sys.platform == "win32":
            import winsound
            # 播放两次短促的蜂鸣表示需要确认
            winsound.Beep(1000, 100)  # 1000Hz, 100ms
            winsound.Beep(1000, 100)  # 重复一次
            return True
    except Exception:
        pass
    return False


def main():
    """主函数"""
    # 检查是否应该播放通知（避免过度频繁）
    if not should_notify():
        return  # 跳过

    # 策略：先播放快速蜂鸣声（立即响应），然后播放TTS语音（可选）
    # 这样用户可以立即知道需要确认，不需要等待TTS初始化

    # 步骤1: 立即播放蜂鸣声
    play_quick_beep()

    # 步骤2: 异步播放TTS语音（不阻塞确认对话框显示）
    notifier = TTSNotifier()
    notifier.notify_confirmation(blocking=False)

    # 记录本次通知时间
    record_notification()


if __name__ == "__main__":
    main()
