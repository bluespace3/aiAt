#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
麦克风和语音识别测试
"""

import sys
import time

print("=" * 60)
print("麦克风和语音识别测试")
print("=" * 60)

# 测试 1: PyAudio
print("\n[1/5] 检查 PyAudio...")
try:
    import pyaudio
    print(f"✅ PyAudio 版本: {pyaudio.__version__}")

    # 列出音频设备
    p = pyaudio.PyAudio()
    print(f"\n可用音频设备:")

    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:
            print(f"  输入设备 [{i}]: {info['name']}")
            print(f"              采样率: {int(info['defaultSampleRate'])} Hz")
            print(f"              输入通道: {info['maxInputChannels']}")

    p.terminate()

except ImportError:
    print("❌ PyAudio 未安装")
    print("   安装命令: pip install pyaudio")
    sys.exit(1)
except Exception as e:
    print(f"❌ PyAudio 错误: {e}")
    sys.exit(1)

# 测试 2: SpeechRecognition
print("\n[2/5] 检查 SpeechRecognition...")
try:
    import speech_recognition as sr
    print(f"✅ SpeechRecognition 版本: {sr.__version__}")
except ImportError as e:
    print(f"❌ SpeechRecognition 导入失败: {e}")
    sys.exit(1)

# 测试 3: 麦克风硬件
print("\n[3/5] 测试麦克风硬件...")
try:
    r = sr.Recognizer()
    mic_list = sr.Microphone.list_microphone_names()

    print(f"找到 {len(mic_list)} 个麦克风设备:")
    for i, name in enumerate(mic_list):
        print(f"  [{i}] {name}")

    if not mic_list:
        print("❌ 没有找到麦克风设备！")
        print("\n请检查:")
        print("  1. 麦克风是否已连接")
        print("  2. Windows 设置 → 隐私 → 麦克风 → 允许应用访问")
        print("  3. 麦克风是否被其他应用占用")
        sys.exit(1)

except Exception as e:
    print(f"❌ 麦克风检测失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试 4: 麦克风校准
print("\n[4/5] 麦克风校准...")
try:
    mic = sr.Microphone()
    with mic as source:
        print("正在校准麦克风，请保持安静...")
        print("(5 秒)")
        r.adjust_for_ambient_noise(source, duration=5)
        print(f"✅ 麦克风校准成功")
        print(f"   能量阈值: {r.energy_threshold}")
        print(f"   动态阈值: {r.dynamic_energy_threshold}")

except Exception as e:
    print(f"❌ 麦克风校准失败: {e}")
    print("\n可能的原因:")
    print("  1. 麦克风被其他应用占用")
    print("  2. 没有麦克风权限")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试 5: 语音识别
print("\n[5/5] 语音识别测试...")
print("-" * 40)
print("🎤 请说话（5 秒内）...")
print("   建议说: '测试语音识别' 或 '你好'")

try:
    mic = sr.Microphone()
    with mic as source:
        try:
            # 监听音频
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            print("✅ 音频录制完成")

            # 尝试识别
            print("正在识别...")
            text = r.recognize_google(audio, language="zh-CN")

            print(f"✅ 识别成功: '{text}'")

            if text.strip():
                print("\n" + "=" * 40)
                print("🎉 恭喜！语音识别功能正常！")
                print("=" * 40)
            else:
                print("\n⚠️ 识别结果为空，请检查:")
                print("  1. 是否清晰说话")
                print("  2. 环境是否太嘈杂")

        except sr.WaitTimeoutError:
            print("⚠️ 超时: 没有检测到语音输入")
            print("\n请检查:")
            print("  1. 麦克风是否正常工作")
            print("  2. 是否对着麦克风说话")
            print("  3. 麦克风音量是否开启")

        except sr.UnknownValueError:
            print("⚠️ 无法识别语音内容")
            print("\n建议:")
            print("  1. 说话更清晰一些")
            print("  2. 减少环境噪音")
            print("  3. 离麦克风更近一些")

        except sr.RequestError as e:
            print(f"❌ 语音识别服务错误: {e}")
            print("\n可能的原因:")
            print("  1. 网络连接问题（Google 识别需要网络）")
            print("  2. 防火墙阻止了请求")

except Exception as e:
    print(f"❌ 语音识别失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
