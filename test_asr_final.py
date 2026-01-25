#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ASR功能最终验证 - 测试主流程中的语音识别
"""

import sys
import time

sys.path.insert(0, 'src')

from src.voice.asr import ASR
from src.config.defaults import VoiceDefaults

def test_main_asr():
    """测试主流程的ASR功能"""
    print("="*60)
    print("🎤 ASR功能最终验证")
    print("="*60)

    print("\n📋 配置信息:")
    print(f"   - 语言: {VoiceDefaults.DEFAULT_LANGUAGE}")
    print(f"   - 能量阈值: {VoiceDefaults.DEFAULT_ENERGY_THRESHOLD}")
    print(f"   - 采样率: {VoiceDefaults.DEFAULT_SAMPLE_RATE}")
    print(f"   - 超时时间: {VoiceDefaults.LISTEN_TIMEOUT}秒")

    print("\n🔧 创建ASR实例...")
    asr = ASR(
        language=VoiceDefaults.DEFAULT_LANGUAGE,
        energy_threshold=VoiceDefaults.DEFAULT_ENERGY_THRESHOLD
    )

    print("\n✅ ASR实例创建成功！")

    # 测试识别回调
    recognized_texts = []

    def on_recognized(text):
        print(f"\n✨ 识别结果: {text}")
        recognized_texts.append(text)
        print("-" * 60)

    print("\n🎤 开始监听（请说话）...")
    print("💡 提示:")
    print("   - 清晰缓慢地说中文")
    print("   - 推荐短语: '你好'、'测试'")
    print("   - 按 Ctrl+C 停止")
    print("="*60 + "\n")

    try:
        asr.start_listening(callback=on_recognized)

        # 保持运行
        while True:
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\n⏹️  停止监听...")
        asr.stop_listening()

        print("\n" + "="*60)
        print("📊 识别总结")
        print("="*60)
        if recognized_texts:
            print(f"✅ 成功识别 {len(recognized_texts)} 次:")
            for i, text in enumerate(recognized_texts, 1):
                print(f"   {i}. {text}")
        else:
            print("⚠️  未识别到任何语音")
            print("\n💡 建议:")
            print("   1. 检查麦克风是否正常")
            print("   2. 调整能量阈值")
            print("   3. 运行诊断: python test_asr_diagnose.py")

        print("="*60)

if __name__ == "__main__":
    try:
        test_main_asr()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
