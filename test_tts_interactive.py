#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交互式 TTS 测试 - 可以手动控制播放
"""

import pyttsx3
import time

print("=" * 60)
print("交互式 TTS 测试")
print("=" * 60)

# 初始化引擎
engine = pyttsx3.init()

# 获取语音列表
voices = engine.getProperty('voices')
print(f"\n可用语音数量: {len(voices)}")

# 显示语音选择
print("\n请选择语音:")
for i, voice in enumerate(voices):
    name = getattr(voice, 'name', 'unknown')
    langs = getattr(voice, 'languages', ['unknown'])
    print(f"  {i}. {name}")
    print(f"     语言: {langs}")

# 默认使用中文语音
chinese_index = 0
for i, voice in enumerate(voices):
    langs = getattr(voice, 'languages', [])
    for lang in langs:
        if 'zh' in lang.lower():
            chinese_index = i
            break

print(f"\n使用语音: {voices[chinese_index].name}")
engine.setProperty('voice', voices[chinese_index].id)

# 设置参数
print("\n当前设置:")
print(f"  语速: {engine.getProperty('rate')}")
print(f"  音量: {engine.getProperty('volume')}")

# 测试不同音量
print("\n开始播放测试...")
print("-" * 40)

# 测试 1: 正常音量
print("\n[测试 1] 音量 100%，语速 150")
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)
engine.say("测试一，音量百分之百")
engine.runAndWait()
time.sleep(0.5)

# 测试 2: 较慢语速
print("[测试 2] 音量 100%，语速 100（更慢）")
engine.setProperty('rate', 100)
engine.say("测试二，语速较慢")
engine.runAndWait()
time.sleep(0.5)

# 测试 3: 较快语速
print("[测试 3] 音量 100%，语速 200（更快）")
engine.setProperty('rate', 200)
engine.say("测试三，语速较快")
engine.runAndWait()

print("\n" + "=" * 40)
print("测试完成！")
print("\n如果听到声音，说明 TTS 功能正常。")
print("如果在应用中没听到声音，可能是:")
print("  1. 应用中的音量设置较低（当前设置: 0.8 = 80%）")
print("  2. 语音播报功能未触发（需要先唤醒词检测成功）")
print("=" * 60)
