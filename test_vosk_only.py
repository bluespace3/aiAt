#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vosk离线识别专用测试脚本
"""

import sys
import logging
import json

sys.path.insert(0, 'src')

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)

import speech_recognition as sr
from vosk import Model, KaldiRecognizer

def test_vosk_model():
    """测试Vosk模型是否正确加载"""
    print("\n" + "="*60)
    print("📦 测试1: Vosk模型加载")
    print("="*60)

    try:
        model_path = "models/vosk-model-small-cn-0.22"
        print(f"模型路径: {model_path}")

        model = Model(model_path)
        print("✅ 模型加载成功！")

        # 创建识别器
        recognizer = KaldiRecognizer(model, 16000)
        print("✅ 识别器创建成功！")

        return recognizer
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        return None

def test_vosk_recognition():
    """测试Vosk语音识别"""
    print("\n" + "="*60)
    print("🎤 测试2: Vosk语音识别")
    print("="*60)
    print("\n💡 提示:")
    print("  - 请清晰、缓慢地说中文")
    print("  - 建议短语: '你好'、'测试'、'语音识别'")
    print("  - 说完后会有短暂延迟处理\n")

    try:
        # 创建识别器
        recognizer = test_vosk_model()
        if not recognizer:
            return

        # 创建语音识别器
        r = sr.Recognizer()
        r.dynamic_energy_threshold = False
        r.energy_threshold = 300  # 使用中等阈值
        r.pause_threshold = 0.8

        with sr.Microphone() as source:
            print("⏳ 正在校准环境噪音（2秒）...")
            r.adjust_for_ambient_noise(source, duration=2)
            print(f"✅ 环境噪音阈值: {r.energy_threshold:.2f}")

            print("\n🔊 请说话（最多10秒）...")
            print("-" * 60)

            # 监听语音
            audio = r.listen(source, timeout=10, phrase_time_limit=10)

            print("✅ 录音完成！")
            print("⏳ 正在处理Vosk识别...")

            # 转换音频数据为WAV格式
            audio_data = audio.get_wav_data(convert_rate=16000, convert_width=2)
            print(f"📊 音频数据大小: {len(audio_data)} 字节")

            # 分块处理音频
            chunk_size = 4000
            results = []

            for i in range(0, len(audio_data), chunk_size):
                chunk = audio_data[i:i + chunk_size]
                if recognizer.AcceptWaveform(chunk):
                    result = json.loads(recognizer.Result())
                    text = result.get("text", "")
                    if text:
                        results.append(text)
                        print(f"   片段识别: {text}")

            # 获取最终结果
            final_result = json.loads(recognizer.FinalResult())
            final_text = final_result.get("text", "")
            if final_text:
                results.append(final_text)

            # 显示结果
            print("\n" + "-" * 60)
            if results:
                full_text = "".join(results)
                print(f"✅ 识别成功！")
                print(f"📝 识别结果: {full_text}")
                print("-" * 60)
            else:
                print("⚠️  未识别到文字")
                print("\n💡 可能的原因:")
                print("  1. 说话不够清晰或声音太小")
                print("  2. 说的不是中文（该模型只支持中文）")
                print("  3. 背景噪音太大")
                print("  4. 说话太快或含糊不清")
                print("\n🎯 建议:")
                print("  - 放慢语速，清晰发音")
                print("  - 使用简单短语: '你好'、'测试'")
                print("  - 在安静环境测试")

    except sr.WaitTimeoutError:
        print("❌ 超时：麦克风未检测到声音")
        print("\n💡 请检查:")
        print("  - 麦克风是否开启")
        print("  - 麦克风音量是否足够")
        print("  - 说话声音是否够大")
    except Exception as e:
        print(f"❌ 识别失败: {e}")
        import traceback
        traceback.print_exc()

def test_different_thresholds():
    """测试不同能量阈值"""
    print("\n" + "="*60)
    print("🔧 测试3: 能量阈值对比测试")
    print("="*60)

    thresholds = [100, 300, 500, 800]

    for threshold in thresholds:
        print(f"\n{'='*60}")
        print(f"测试能量阈值: {threshold}")
        print(f"{'='*60}")

        try:
            r = sr.Recognizer()
            r.dynamic_energy_threshold = False
            r.energy_threshold = threshold
            r.pause_threshold = 0.8

            with sr.Microphone() as source:
                print(f"🔊 请说话（5秒）...")
                audio = r.listen(source, timeout=5, phrase_time_limit=5)

                audio_data = audio.get_wav_data(convert_rate=16000, convert_width=2)
                recognizer = KaldiRecognizer(Model("models/vosk-model-small-cn-0.22"), 16000)

                if recognizer.AcceptWaveform(audio_data):
                    result = json.loads(recognizer.Result())
                    text = result.get("text", "")
                    if text:
                        print(f"✅ 阈值{threshold} - 识别成功: {text}")
                    else:
                        print(f"⚠️  阈值{threshold} - 无识别结果")
                else:
                    final_result = json.loads(recognizer.FinalResult())
                    text = final_result.get("text", "")
                    if text:
                        print(f"✅ 阈值{threshold} - 识别成功: {text}")
                    else:
                        print(f"⚠️  阈值{threshold} - 无识别结果")

        except sr.WaitTimeoutError:
            print(f"❌ 阈值{threshold} - 超时无声音")
        except Exception as e:
            print(f"❌ 阈值{threshold} - 错误: {e}")

def main():
    print("="*60)
    print("🎤 Vosk离线识别专用测试")
    print("="*60)

    print("\n请选择测试项目：")
    print("  [1] Vosk识别测试（推荐）")
    print("  [2] 能量阈值对比测试")
    print("  [3] 全部测试")

    choice = input("\n选择 > ").strip()

    if choice == "1":
        test_vosk_recognition()
    elif choice == "2":
        test_different_thresholds()
    elif choice == "3":
        test_vosk_recognition()
        test_different_thresholds()
    else:
        print("无效选择")

    print("\n" + "="*60)
    print("✅ 测试完成")
    print("="*60)

if __name__ == "__main__":
    main()
