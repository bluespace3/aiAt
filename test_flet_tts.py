#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 Flet 聊天窗口的 TTS 功能
"""

import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.voice.tts import TTS
from src.config.config_manager import ConfigManager

print("=" * 60)
print("Flet 聊天窗口 TTS 测试")
print("=" * 60)

try:
    # 加载配置
    config_manager = ConfigManager()
    voice_config = config_manager.config.get("voice", {})

    print(f"语音配置: {voice_config}")

    # 初始化 TTS
    tts = TTS(
        rate=voice_config.get("rate", 150),
        volume=voice_config.get("volume", 0.8),
        voice_id=voice_config.get("voice_id", 0),
    )

    print("✅ TTS 初始化成功")

    # 测试语音播报
    test_text = "测试 Flet 聊天窗口的语音播报功能"
    print(f"\n正在播放: {test_text}")

    tts.speak(test_text, blocking=True)

    print("\n✅ TTS 测试完成！")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
