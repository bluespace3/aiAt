#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试聊天窗口中的 TTS 功能
"""

import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ui.flet_chat_window import FletChatWindow
from src.model.nvidia_model import NVIDIAModel

def test_chat_tts():
    """测试聊天窗口 TTS"""
    print("创建 NVIDIA 模型...")
    model = NVIDIAModel(
        api_key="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",
        model="openai/gpt-oss-120b"
    )

    print("创建聊天窗口...")
    chat_window = FletChatWindow(model, enable_global_hotkey=False)

    print("测试 TTS 初始化...")
    chat_window._init_tts()

    if chat_window.tts:
        print("✅ TTS 初始化成功")
        print("测试语音播报...")
        chat_window._speak_response("这是聊天窗口的测试语音")
        print("TTS 测试完成")
    else:
        print("❌ TTS 初始化失败")

if __name__ == "__main__":
    test_chat_tts()