#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证 ASR 修复后的语音识别测试
"""

import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import speech_recognition as sr

print("=" * 60)
print("修复后 ASR 测试")
print("=" * 60)

# 创建识别器（禁用动态阈值）
r = sr.Recognizer()
r.dynamic_energy_threshold = False
r.energy_threshold = 600  # 使用配置文件中的值

print(f"\n配置:")
print(f"  动态阈值: {r.dynamic_energy_threshold}")
print(f"  能量阈值: {r.energy_threshold}")

print("\n" + "-" * 40)
print("🎤 请说话（5 秒内）...")
print("   建议说: '测试语音识别' 或 '你好'")

try:
    mic = sr.Microphone()
    with mic as source:
        try:
            # 不校准，直接使用固定阈值
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            print("✅ 音频录制完成")

            # 识别
            print("正在识别...")
            text = r.recognize_google(audio, language="zh-CN")

            print(f"\n✅ 识别成功: '{text}'")

            if text.strip():
                print("\n" + "=" * 40)
                print("🎉 语音识别功能正常！")
                print("=" * 40)
                print("\n现在可以启动应用了:")
                print("  cd D:\\code\\py\\aiAt\\src")
                print("  python main.py")
            else:
                print("⚠️ 识别结果为空")

        except sr.WaitTimeoutError:
            print("⚠️ 超时: 没有检测到语音输入")
            print("\n请检查:")
            print("  1. 是否对着麦克风说话")
            print("  2. Windows 音量设置")
            print("  3. 麦克风是否被其他应用占用")

        except sr.UnknownValueError:
            print("⚠️ 无法识别语音内容")
            print("\n建议:")
            print("  1. 说话更清晰")
            print("  2. 减少环境噪音")

        except sr.RequestError as e:
            print(f"❌ 语音识别服务错误: {e}")
            print("\n可能的原因:")
            print("  1. 网络连接问题")
            print("  2. 防火墙阻止")

except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
