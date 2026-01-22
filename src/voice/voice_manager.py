#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音交互管理器 - 整合ASR、TTS和唤醒词检测
"""

import logging
from typing import Callable, Optional
from .asr import ASR
from .tts import TTS
from .wake_word import WakeWordDetector

logger = logging.getLogger(__name__)


class VoiceManager:
    """语音交互管理器"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.asr = None
        self.tts = None
        self.wake_word_detector = None
        self.is_active = False
        self.current_mode = "silent"  # silent or companion

        # 初始化组件
        self._init_components()

    def _init_components(self):
        """初始化语音组件"""
        try:
            # 初始化ASR
            asr_config = self.config.get("asr", {})
            self.asr = ASR(
                language=asr_config.get("language", "zh-CN"),
                energy_threshold=asr_config.get("energy_threshold", 300)
            )

            # 初始化TTS
            tts_config = self.config.get("tts", {})
            self.tts = TTS(
                rate=tts_config.get("rate", 150),
                volume=tts_config.get("volume", 0.8),
                voice_id=tts_config.get("voice_id", 0)
            )

            # 初始化唤醒词检测器
            wake_word_config = self.config.get("wake_word", {})
            wake_words = wake_word_config.get("words", ["小助手", "你好", "hello"])
            self.wake_word_detector = WakeWordDetector(
                wake_words=wake_words,
                language=wake_word_config.get("language", "zh-CN")
            )

            logger.info("语音组件初始化完成")

        except Exception as e:
            logger.error(f"语音组件初始化失败: {e}")
            raise

    def start_voice_interaction(self, asr_callback: Callable[[str], None] = None):
        """
        启动语音交互

        Args:
            asr_callback: ASR识别结果回调函数
        """
        if self.is_active:
            logger.warning("语音交互已经在运行中")
            return

        try:
            if self.current_mode == "companion":
                # 陪伴模式：持续监听ASR
                self.asr.start_listening(asr_callback)
            else:
                # 静音模式：只监听唤醒词
                def wake_word_callback(wake_word: str):
                    logger.info(f"检测到唤醒词: {wake_word}")
                    # 唤醒后开始监听ASR
                    self.asr.start_listening(asr_callback)
                    # 播放确认音
                    self.tts.speak("我在，请说")

                self.wake_word_detector.start_listening(wake_word_callback)

            self.is_active = True
            logger.info(f"语音交互已启动（{self.current_mode}模式）")

        except Exception as e:
            logger.error(f"启动语音交互失败: {e}")
            self.is_active = False

    def stop_voice_interaction(self):
        """停止语音交互"""
        if not self.is_active:
            return

        try:
            self.asr.stop_listening()
            self.wake_word_detector.stop_listening()
            self.tts.stop()
            self.is_active = False
            logger.info("语音交互已停止")

        except Exception as e:
            logger.error(f"停止语音交互失败: {e}")

    def speak(self, text: str, blocking: bool = False):
        """
        语音合成

        Args:
            text: 要合成的文本
            blocking: 是否阻塞等待完成
        """
        if self.tts:
            self.tts.speak(text, blocking)

    def set_mode(self, mode: str):
        """
        设置模式

        Args:
            mode: "silent" 或 "companion"
        """
        if mode not in ["silent", "companion"]:
            raise ValueError("模式必须是 'silent' 或 'companion'")

        self.current_mode = mode
        logger.info(f"语音交互模式切换到: {mode}")

        # 如果正在运行，需要重新启动以应用新模式
        if self.is_active:
            self.stop_voice_interaction()
            # 重新启动需要外部调用start_voice_interaction

    def get_mode(self) -> str:
        """获取当前模式"""
        return self.current_mode

    def is_listening(self) -> bool:
        """检查是否正在监听"""
        return self.is_active

    def update_config(self, config: dict):
        """更新配置"""
        self.config.update(config)
        # 重新初始化组件以应用新配置
        self._init_components()

    def cleanup(self):
        """清理资源"""
        self.stop_voice_interaction()
        if self.tts:
            self.tts.stop()