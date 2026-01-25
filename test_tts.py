#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TTS 语音合成测试脚本
"""

import sys
import time

print("=" * 60)
print("TTS 语音合成测试")
print("=" * 60)

# 测试 1: 导入 pyttsx3
print("\n[1/4] 测试导入 pyttsx3...")
try:
    import pyttsx3
    print("✅ pyttsx3 导入成功")
except ImportError as e:
    print(f"❌ pyttsx3 导入失败: {e}")
    sys.exit(1)

# 测试 2: 初始化引擎
print("\n[2/4] 测试初始化 TTS 引擎...")
try:
    engine = pyttsx3.init()
    print("✅ TTS 引擎初始化成功")
except Exception as e:
    print(f"❌ TTS 引擎初始化失败: {e}")
    sys.exit(1)

# 测试 3: 获取可用语音
print("\n[3/4] 获取可用的语音列表...")
try:
    voices = engine.getProperty('voices')
    print(f"✅ 找到 {len(voices)} 个语音:")

    for i, voice in enumerate(voices):
        lang = getattr(voice, 'languages', ['unknown'])
        name = getattr(voice, 'name', 'unknown')
        print(f"   [{i}] {name}")
        print(f"       语言: {lang}")
        print(f"       ID: {voice.id}")
        print()

    # 设置为中文语音（如果有的话）
    chinese_voice_found = False
    for voice in voices:
        langs = getattr(voice, 'languages', [])
        for lang in langs:
            if 'zh' in lang.lower() or 'chinese' in lang.lower():
                print(f"🔍 找到中文语音，设置为默认: {voice.name}")
                engine.setProperty('voice', voice.id)
                chinese_voice_found = True
                break
        if chinese_voice_found:
            break

    if not chinese_voice_found:
        print("⚠️ 未找到中文语音，使用默认语音")

except Exception as e:
    print(f"❌ 获取语音列表失败: {e}")

# 测试 4: 播放测试语音
print("\n[4/4] 播放测试语音...")
print("🔊 正在播放: '你好，我是AI助手，语音合成测试成功！'")
print("   （请检查音量设置...）")

try:
    # 设置语速和音量
    engine.setProperty('rate', 150)    # 语速
    engine.setProperty('volume', 0.9)  # 音量 90%

    # 播放语音
    engine.say("你好，我是AI助手，语音合成测试成功！")
    engine.say("如果听到这段话，说明TTS功能正常工作。")
    engine.runAndWait()

    print("✅ 语音播放完成")

except Exception as e:
    print(f"❌ 语音播放失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
