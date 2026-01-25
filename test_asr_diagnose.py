#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音识别诊断脚本 - 快速排查麦克风和识别问题
"""

import sys
import logging

sys.path.insert(0, 'src')

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)

import speech_recognition as sr
import pyaudio

def test_microphone_input():
    """测试麦克风是否正常工作"""
    print("\n" + "="*60)
    print("🎤 测试1: 麦克风输入检测")
    print("="*60)
    print("请对着麦克风说话（5秒）...\n")

    try:
        r = sr.Recognizer()
        r.dynamic_energy_threshold = False
        r.energy_threshold = 300

        with sr.Microphone() as source:
            # 调整噪音阈值
            print("⏳ 正在校准环境噪音...")
            r.adjust_for_ambient_noise(source, duration=1)
            print(f"✅ 环境噪音阈值: {r.energy_threshold}")

            print("\n🔊 请大声说话（测试录音）...")
            audio = r.listen(source, timeout=5, phrase_time_limit=5)

            print("✅ 录音完成！音频数据大小:", len(audio.get_wav_data()), "字节")

            # 尝试识别
            print("\n🔍 正在使用Google在线识别...")

            try:
                text = r.recognize_google(audio, language="zh-CN")
                print(f"✅ 识别成功: {text}")
                return True
            except sr.UnknownValueError:
                print("⚠️  Google无法识别（可能是语音不清晰或网络问题）")
                print("   建议：说话更清晰、更大声，或检查网络连接")
                return False
            except sr.RequestError as e:
                print(f"❌ Google API错误: {e}")
                return False

    except sr.WaitTimeoutError:
        print("❌ 麦克风未检测到声音输入！")
        print("\n💡 可能的原因：")
        print("   1. 麦克风被静音")
        print("   2. 麦克风音量太低")
        print("   3. 选错了麦克风设备")
        print("   4. 麦克风权限未开启")
        return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def test_energy_threshold():
    """测试不同能量阈值"""
    print("\n" + "="*60)
    print("🔧 测试2: 能量阈值测试")
    print("="*60)

    try:
        r = sr.Recognizer()
        r.dynamic_energy_threshold = False

        with sr.Microphone() as source:
            print("\n请选择场景：")
            print("  [1] 安静环境（图书馆）")
            print("  [2] 普通环境（办公室）")
            print("  [3] 嘈杂环境（街道）")

            choice = input("\n选择 > ").strip()

            thresholds = {
                "1": 100,   # 安静环境，低阈值
                "2": 300,   # 普通环境，中等阈值
                "3": 800,   # 嘈杂环境，高阈值
            }

            threshold = thresholds.get(choice, 300)
            print(f"\n使用能量阈值: {threshold}")

            r.energy_threshold = threshold
            r.pause_threshold = 0.8

            print("\n🔊 请说话（3秒）...")
            audio = r.listen(source, timeout=5, phrase_time_limit=3)

            print("✅ 录音成功！正在识别...")
            text = r.recognize_google(audio, language="zh-CN")
            print(f"✅ 识别结果: {text}")
            print(f"\n💡 推荐能量阈值: {threshold}")

    except Exception as e:
        print(f"❌ 测试失败: {e}")

def test_realtime_audio_level():
    """实时监测麦克风音量"""
    print("\n" + "="*60)
    print("📊 测试3: 实时音频电平监测")
    print("="*60)
    print("将显示实时的麦克风音量水平...")
    print("按 Ctrl+C 停止\n")

    try:
        r = sr.Recognizer()
        r.dynamic_energy_threshold = False
        r.energy_threshold = 300

        with sr.Microphone() as source:
            print("正在校准...")
            r.adjust_for_ambient_noise(source, duration=1)
            print(f"环境噪音阈值: {r.energy_threshold}")
            print("\n🔊 请说话（观察音量变化）...")

            import time
            try:
                while True:
                    with sr.Microphone() as mic_source:
                        r.energy_threshold = 300
                        # 读取音频
                        audio = r.listen(mic_source, timeout=1, phrase_time_limit=1)
                        energy = audio.energy_threshold if hasattr(audio, 'energy_threshold') else 0
                        print(f"   音量能量: {energy:.2f}  |  阈值: {r.energy_threshold:.2f}")

            except KeyboardInterrupt:
                print("\n✅ 监测停止")

    except Exception as e:
        print(f"❌ 错误: {e}")

def main():
    print("="*60)
    print("🎤 语音识别诊断工具")
    print("="*60)

    print("\n请选择测试项目：")
    print("  [1] 麦克风输入测试（推荐）")
    print("  [2] 能量阈值测试")
    print("  [3] 实时音量监测")
    print("  [4] 全部测试")

    choice = input("\n选择 > ").strip()

    if choice == "1":
        test_microphone_input()
    elif choice == "2":
        test_energy_threshold()
    elif choice == "3":
        test_realtime_audio_level()
    elif choice == "4":
        test_microphone_input()
        test_energy_threshold()
    else:
        print("无效选择")

    print("\n" + "="*60)
    print("✅ 诊断完成")
    print("="*60)

if __name__ == "__main__":
    main()
