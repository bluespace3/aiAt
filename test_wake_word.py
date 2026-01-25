#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试唤醒词检测和ASR识别
"""

import sys
import time

sys.path.insert(0, 'src')

from src.voice.wake_word import WakeWordDetector

def test_wake_word():
    """测试唤醒词检测"""
    print("="*60)
    print("🎤 唤醒词检测测试")
    print("="*60)

    detector = WakeWordDetector(
        wake_words=["小助手", "你好", "测试"],
        language="zh-CN"
    )

    def on_wake_word_detected(word):
        print(f"\n✅✅✅ 检测到唤醒词: {word} ✅✅✅\n")
        print("-" * 60)

    print("\n开始监听唤醒词...")
    print("💡 请说: '小助手'、'你好' 或 '测试'")
    print("按 Ctrl+C 停止\n")

    detector.start_listening(callback=on_wake_word_detected)

    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\n⏹️  停止监听...")
        detector.stop_listening()
        print("✅ 测试完成")

if __name__ == "__main__":
    test_wake_word()
