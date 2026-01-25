#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试多次 TTS 调用
"""

import sys
import os
import time

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.voice.tts import TTS

def test_multiple_tts():
    """测试多次 TTS 调用"""
    tts = TTS(rate=250, volume=0.8)

    print("第一次 TTS...")
    tts.speak("这是第一次语音播报", blocking=True)

    time.sleep(1)

    print("第二次 TTS...")
    tts.speak("这是第二次语音播报", blocking=True)

    time.sleep(1)

    print("第三次 TTS...")
    tts.speak("这是第三次语音播报", blocking=True)

if __name__ == "__main__":
    test_multiple_tts()
    print("测试完成！")