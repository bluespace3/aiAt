#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试不同语速的 TTS 效果
"""

import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.voice.tts import TTS

def test_rate(rate):
    """测试指定语速"""
    print(f"\n测试语速: {rate}")
    tts = TTS(rate=rate, volume=0.8)
    tts.speak(f"这是语速 {rate} 的测试语音", blocking=True)

if __name__ == "__main__":
    print("TTS 语速测试")
    print("=" * 40)

    # 测试不同的语速
    rates = [100, 150, 200, 250]

    for rate in rates:
        test_rate(rate)
        input("按 Enter 继续下一个语速测试...")

    print("\n测试完成！")