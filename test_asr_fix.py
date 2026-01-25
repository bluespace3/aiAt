#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音识别调试和修复测试
"""

import speech_recognition as sr
import time

print("=" * 60)
print("语音识别调试测试")
print("=" * 60)

r = sr.Recognizer()

# 测试不同的能量阈值
print("\n[测试] 尝试不同的能量阈值...")
print("请对着麦克风说话，我们会测试不同设置。\n")

energy_thresholds = [300, 400, 500, 600, 700, 800]

for threshold in energy_thresholds:
    print(f"\n--- 测试阈值: {threshold} ---")
    print("请说 '测试'（3 秒）...")

    r.energy_threshold = threshold
    r.dynamic_energy_threshold = False  # 禁用动态阈值

    try:
        mic = sr.Microphone()
        with mic as source:
            try:
                audio = r.listen(source, timeout=3, phrase_time_limit=3)
                print("✅ 检测到音频！")

                # 尝试识别
                try:
                    text = r.recognize_google(audio, language="zh-CN")
                    print(f"✅ 识别结果: '{text}'")

                    if text.strip():
                        print(f"\n🎉 成功！最佳阈值: {threshold}")
                        print(f"建议在 settings.json 中设置:")
                        print(f'  "voice": {{"energy_threshold": {threshold}}}')
                        break

                except sr.UnknownValueError:
                    print("⚠️ 音频检测到但无法识别")

            except sr.WaitTimeoutError:
                print("⚠️ 超时，未检测到音频")

    except Exception as e:
        print(f"❌ 错误: {e}")

print("\n" + "=" * 60)
print("如果所有阈值都失败，请检查:")
print("  1. Windows 设置 → 系统 → 声音 → 输入设备")
print("  2. 确认选择了正确的麦克风")
print("  3. 测试麦克风: 点击'测试麦克风'按钮")
print("  4. 检查麦克风音量级别")
print("=" * 60)
