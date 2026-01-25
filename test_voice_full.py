#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整语音交互流程测试
1. 唤醒词检测
2. ASR语音识别
"""

import sys
import time
import threading

sys.path.insert(0, 'src')

from src.voice.wake_word import WakeWordDetector
from src.voice.asr import ASR

def test_full_voice_flow():
    """测试完整语音流程"""
    print("="*60)
    print("🎤 完整语音交互流程测试")
    print("="*60)

    print("\n流程说明:")
    print("  1. 说'小助手'唤醒")
    print("  2. 系统提示后，说出你的指令")
    print("  3. 系统识别并显示结果")
    print("  4. 返回唤醒词检测模式")
    print("\n按 Ctrl+C 停止测试")
    print("="*60 + "\n")

    # 创建唤醒词检测器
    wake_detector = WakeWordDetector(
        wake_words=["小助手", "你好"],
        language="zh-CN"
    )

    # 创建ASR识别器
    asr = ASR(
        language="zh-CN",
        energy_threshold=300
    )

    lock = threading.Lock()
    in_command_mode = False

    def on_wake_word_detected(word):
        """唤醒词检测回调"""
        nonlocal in_command_mode

        with lock:
            if in_command_mode:
                print(f"\n⚠️  已在指令模式，忽略唤醒词")
                return

            in_command_mode = True
            print(f"\n{'='*60}")
            print(f"✅ 检测到唤醒词: {word}")
            print(f"{'='*60}")
            print("\n🎧 请说出你的指令（5秒）...")
            print("   提示: 清晰缓慢地说中文")
            print("-"*60)

            # 启动ASR监听（一次性）
            def on_command_received(text):
                print(f"\n{'='*60}")
                print(f"✅ 识别成功")
                print(f"{'='*60}")
                print(f"📝 你的指令: {text}")
                print(f"{'='*60}\n")
                print("✅ 返回唤醒词检测模式...")
                print("💡 再次说'小助手'开始新指令\n")

                with lock:
                    in_command_mode = False

            # 启动ASR
            asr.start_listening(callback=on_command_received)

            # 5秒后自动停止ASR
            def stop_asr_after_delay():
                time.sleep(7)
                with lock:
                    if in_command_mode:
                        asr.stop_listening()
                        print("\n⏱️  超时，返回唤醒词检测模式\n")
                        in_command_mode = False

            threading.Thread(target=stop_asr_after_delay, daemon=True).start()

    # 启动唤醒词检测
    wake_detector.start_listening(callback=on_wake_word_detected)

    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\n⏹️  停止测试...")
        wake_detector.stop_listening()
        asr.stop_listening()
        print("✅ 测试完成")

if __name__ == "__main__":
    test_full_voice_flow()
