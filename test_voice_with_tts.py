#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整语音交互测试 - 带TTS反馈
流程：
1. 监听唤醒词（"小助手"）
2. 唤醒后TTS回应"我在"
3. 监听用户指令
4. ASR识别指令
5. 调用AI模型
6. TTS播报AI回复
7. 返回唤醒词监听
"""

import sys
import time
import threading

sys.path.insert(0, 'src')

from src.voice.wake_word import WakeWordDetector
from src.voice.asr import ASR
from src.voice.tts import TTS
from src.model.model_factory import create_model
from src.model.config_loader import model_config_loader


class VoiceAssistant:
    """语音助手 - 完整的语音交互"""

    def __init__(self):
        print("="*60)
        print("🎤 语音助手初始化")
        print("="*60)

        # 1. 创建AI模型
        print("\n📦 加载AI模型...")
        model_type = model_config_loader.get_model_type()
        model_config = model_config_loader.get_model_config(model_type)
        self.model = create_model(model_type, model_config)
        print(f"✅ 模型加载成功: {model_type}")

        # 2. 创建语音组件
        print("\n🔧 初始化语音组件...")

        # 唤醒词检测器
        self.wake_detector = WakeWordDetector(
            wake_words=["小助手", "你好"],
            language="zh-CN"
        )
        print("✅ 唤醒词检测器初始化完成")

        # ASR识别器
        self.asr = ASR(
            language="zh-CN",
            energy_threshold=40
        )
        print("✅ ASR识别器初始化完成")

        # TTS语音合成
        self.tts = TTS(
            rate=150,
            volume=0.8,
            voice_id=0
        )
        print("✅ TTS语音合成初始化完成")

        # 状态控制
        self.is_running = False
        self.in_command_mode = False
        self.lock = threading.Lock()

        print("\n✅ 语音助手初始化完成！")
        print("="*60)

    def on_wake_word_detected(self, word):
        """唤醒词检测回调"""
        with self.lock:
            if self.in_command_mode:
                print(f"\n⚠️  已在指令模式，忽略唤醒词")
                return

            self.in_command_mode = True

        print(f"\n{'='*60}")
        print(f"✅ 检测到唤醒词: {word}")
        print(f"{'='*60}")

        # TTS回应
        print("\n🔊 TTS: '我在，请说'")
        self.tts.speak("我在，请说")

        # 等待TTS完成
        time.sleep(1)

        print("\n🎧 请说出你的指令...")
        print("-"*60)

        # 启动ASR监听
        def on_command_received(text):
            print(f"\n{'='*60}")
            print(f"📝 识别到的指令: {text}")
            print(f"{'='*60}")

            # 调用AI模型
            print("\n🤖 正在思考...")
            try:
                response = self.model.generate_response(text)
                print(f"\n💬 AI回复: {response}")

                # TTS播报AI回复
                print("\n🔊 TTS播报中...")
                self.tts.speak(response, blocking=True)

            except Exception as e:
                print(f"\n❌ 错误: {e}")
                self.tts.speak("抱歉，我遇到了一些问题")

            print(f"\n{'='*60}")
            print("✅ 返回唤醒词监听模式")
            print(f"{'='*60}\n")

            with self.lock:
                self.in_command_mode = False

        self.asr.start_listening(callback=on_command_received)

        # 10秒后自动停止ASR
        def stop_asr_after_delay():
            time.sleep(12)
            with self.lock:
                if self.in_command_mode:
                    self.asr.stop_listening()
                    print("\n⏱️  超时，返回唤醒词监听模式\n")
                    self.in_command_mode = False

        threading.Thread(target=stop_asr_after_delay, daemon=True).start()

    def start(self):
        """启动语音助手"""
        print("\n" + "="*60)
        print("🚀 语音助手启动")
        print("="*60)
        print("\n💡 使用说明:")
        print("   1. 说'小助手'或'你好'唤醒")
        print("   2. 听到'我在'后，说出你的指令")
        print("   3. 等待AI回复（语音播报）")
        print("   4. 自动返回监听模式")
        print("\n按 Ctrl+C 停止")
        print("="*60 + "\n")

        self.is_running = True

        # 启动唤醒词检测
        self.wake_detector.start_listening(callback=self.on_wake_word_detected)

        try:
            while self.is_running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\n⏹️  停止语音助手...")

        # 清理资源
        self.wake_detector.stop_listening()
        self.asr.stop_listening()
        self.tts.stop()

        print("✅ 语音助手已停止")

    def stop(self):
        """停止语音助手"""
        self.is_running = False
        with self.lock:
            self.in_command_mode = False


def main():
    """主函数"""
    try:
        assistant = VoiceAssistant()
        assistant.start()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
