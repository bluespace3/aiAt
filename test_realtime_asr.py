#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实时语音识别测试 - 模拟应用中的实际监听逻辑
"""

import sys
import os
import time
import threading

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import speech_recognition as sr

print("=" * 60)
print("实时语音识别测试（模拟应用监听）")
print("=" * 60)

# 配置（与应用一致）
r = sr.Recognizer()
r.dynamic_energy_threshold = False
r.energy_threshold = 600
r.pause_threshold = 0.8

print(f"\n配置:")
print(f"  动态阈值: {r.dynamic_energy_threshold}")
print(f"  能量阈值: {r.energy_threshold}")
print(f"  暂停阈值: {r.pause_threshold}")

# 测试设备
print(f"\n测试设备: [1] 麦克风 (EDIFIER M25)")

print("\n" + "-" * 40)
print("开始监听（10 秒）...")
print("请对着麦克风说话！")
print("-" * 40)

try:
    mic = sr.Microphone(device_index=1)

    with mic as source:
        listen_count = 0
        start_time = time.time()

        while time.time() - start_time < 10:
            try:
                print(f"\n[监听 #{listen_count + 1}] 正在等待语音输入...")
                print(f"  当前时间: {time.strftime('%H:%M:%S')}")

                # 使用与应用相同的超时设置
                audio = r.listen(source, timeout=5, phrase_time_limit=5)
                print("  ✅ 检测到音频！")

                # 尝试识别
                print("  正在识别...")
                try:
                    text = r.recognize_google(audio, language="zh-CN")
                    print(f"  ✅ 识别结果: '{text}'")

                    if text.strip():
                        print("\n" + "=" * 40)
                        print(f"🎉 成功识别！你说了: {text}")
                        print("=" * 40)
                        break

                except sr.UnknownValueError:
                    print("  ⚠️ 无法识别音频内容")

                listen_count += 1

            except sr.WaitTimeoutError:
                print("  ⏱️ 监听超时（5秒内没有检测到语音）")
                print("  提示：请确保:")
                print("    1. 正在对着麦克风 [1] EDIFIER M25 说话")
                print("    2. Windows 声音设置中该设备是默认输入设备")
                print("    3. 麦克风没有被其他应用占用")

                # 继续下一次监听
                if time.time() - start_time < 10:
                    print("\n继续监听...")
                    continue
                else:
                    print("\n测试时间结束")
                    break

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)

print("\n诊断结果:")
print("  如果成功识别 → 说明语音识别功能正常，应用应该也能工作")
print("  如果一直超时 → 请检查:")
print("    1. Windows 声音设置 → 输入设备 → 选择 [1] EDIFIER M25")
print("    2. 点击'测试麦克风'按钮确认能检测到声音")
print("    3. 关闭其他可能占用麦克风的应用（如其他会议软件）")
