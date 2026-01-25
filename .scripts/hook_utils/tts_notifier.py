#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TTS语音通知包装器
优先使用项目的TTS系统，失败时降级到winsound蜂鸣
"""

import sys
import threading
from pathlib import Path

# Handle both relative and absolute imports
try:
    from .path_helper import import_src_module
except ImportError:
    from path_helper import import_src_module


class TTSNotifier:
    """TTS语音通知器，支持非阻塞模式和降级策略"""

    def __init__(self, rate: int = 200, volume: float = 0.9):
        """
        初始化TTS通知器

        Args:
            rate: 语速（默认200，稍快）
            volume: 音量（0.0-1.0，默认0.9）
        """
        self.rate = rate
        self.volume = volume
        self.tts = None
        self._init_tts()

    def _init_tts(self):
        """初始化TTS系统"""
        try:
            # 尝试导入项目的TTS模块
            voice_tts = import_src_module('voice.tts')
            if voice_tts:
                self.tts = voice_tts.TTS(rate=self.rate, volume=self.volume)
                print("✅ TTS系统初始化成功")
        except Exception as e:
            print(f"⚠️ TTS初始化失败，将使用蜂鸣声降级: {e}")
            self.tts = None

    def _speak(self, message: str, blocking: bool = False) -> bool:
        """
        使用TTS播报消息

        Args:
            message: 要播报的消息
            blocking: 是否阻塞等待播报完成

        Returns:
            是否成功播报
        """
        if not self.tts:
            return False

        try:
            self.tts.speak(message, blocking=blocking)
            return True
        except Exception as e:
            print(f"⚠️ TTS播报失败: {e}")
            return False

    def _beep(self, frequencies: list, duration: int = 200) -> bool:
        """
        使用winsound播放蜂鸣声（降级方案）

        Args:
            frequencies: 频率列表（Hz）
            duration: 每个频率的持续时间（ms）

        Returns:
            是否成功播放
        """
        if sys.platform != "win32":
            return False

        try:
            import winsound
            for freq in frequencies:
                winsound.Beep(freq, duration)
            return True
        except ImportError:
            print("⚠️ winsound不可用")
            return False
        except Exception as e:
            print(f"⚠️ 蜂鸣声播放失败: {e}")
            return False

    def _speak_non_blocking(self, message: str):
        """非阻塞播报消息（在新线程中运行）"""
        thread = threading.Thread(target=self._speak, args=(message, False), daemon=True)
        thread.start()

    def notify_complete(self, blocking: bool = False):
        """
        任务完成通知

        Args:
            blocking: 是否阻塞等待播报完成
        """
        success = self._speak("完成", blocking=blocking)

        if not success:
            # 降级到渐升蜂鸣声（800→1000→1200Hz）
            self._beep([800, 1000, 1200], duration=200)

        print("✅ 任务完成通知已发送")

    def notify_confirmation(self, blocking: bool = False):
        """
        需要确认通知

        Args:
            blocking: 是否阻塞等待播报完成
        """
        success = self._speak("确认", blocking=blocking)

        if not success:
            # 降级到双蜂鸣声（1000Hz × 2）
            self._beep([1000, 1000], duration=200)

        print("🔔 需要确认通知已发送")

    def notify_formatted(self, blocking: bool = False):
        """
        代码格式化完成通知

        Args:
            blocking: 是否阻塞等待播报完成
        """
        success = self._speak("已格式化", blocking=blocking)

        if not success:
            # 降级到单蜂鸣声（800Hz）
            self._beep([800], duration=200)

        print("📝 代码格式化通知已发送")

    def notify_error(self, blocking: bool = False):
        """
        错误通知

        Args:
            blocking: 是否阻塞等待播报完成
        """
        success = self._speak("出错", blocking=blocking)

        if not success:
            # 降级到低频蜂鸣声（400Hz）
            self._beep([400], duration=300)

        print("❌ 错误通知已发送")


# 便捷函数
def notify_complete(blocking: bool = False):
    """任务完成通知便捷函数"""
    TTSNotifier().notify_complete(blocking=blocking)


def notify_confirmation(blocking: bool = False):
    """确认提示通知便捷函数"""
    TTSNotifier().notify_confirmation(blocking=blocking)


def notify_formatted(blocking: bool = False):
    """格式化完成通知便捷函数"""
    TTSNotifier().notify_formatted(blocking=blocking)


if __name__ == "__main__":
    # 测试TTS通知器
    print("测试TTS通知器...")

    notifier = TTSNotifier()

    print("\n1. 测试任务完成通知...")
    notifier.notify_complete(blocking=True)
    input("按回车继续...")

    print("\n2. 测试确认通知...")
    notifier.notify_confirmation(blocking=True)
    input("按回车继续...")

    print("\n3. 测试格式化通知...")
    notifier.notify_formatted(blocking=True)
    input("按回车继续...")

    print("\n测试完成！")
