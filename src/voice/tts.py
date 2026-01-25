#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音合成模块 - TTS实现
"""

import logging
import queue
import threading
from typing import Optional

import pyttsx3

logger = logging.getLogger(__name__)


class TTS:
    """语音合成类"""

    def __init__(self, rate: int = 150, volume: float = 0.8, voice_id: int = 0):
        self.engine = pyttsx3.init()
        self.rate = rate
        self.volume = volume
        self.voice_id = voice_id
        self.is_speaking = False
        self.speak_queue = queue.Queue()
        self.speak_thread = None

        # 配置语音引擎
        self._configure_engine()

    def _configure_engine(self):
        """配置语音引擎"""
        try:
            # 设置语速
            self.engine.setProperty("rate", self.rate)
            # 设置音量
            self.engine.setProperty("volume", self.volume)

            # 获取可用的语音
            voices = self.engine.getProperty("voices")
            if voices and len(voices) > self.voice_id:
                self.engine.setProperty("voice", voices[self.voice_id].id)
            else:
                logger.warning("指定的语音ID不可用，使用默认语音")

        except Exception as e:
            logger.error(f"配置语音引擎失败: {e}")

    def speak(self, text: str, blocking: bool = False):
        """
        语音合成

        Args:
            text: 要合成的文本
            blocking: 是否阻塞等待完成
        """
        if not text.strip():
            return

        if blocking:
            self._speak_sync(text)
        else:
            self.speak_queue.put(text)
            if not self.is_speaking:
                self.is_speaking = True
                self.speak_thread = threading.Thread(target=self._speak_loop, daemon=True)
                self.speak_thread.start()

    def _speak_sync(self, text: str):
        """同步语音合成"""
        try:
            logger.info(f"语音合成: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error(f"语音合成失败: {e}")

    def _speak_loop(self):
        """语音合成循环"""
        while not self.speak_queue.empty() or self.is_speaking:
            try:
                text = self.speak_queue.get(timeout=1)
                if text:
                    self._speak_sync(text)
                self.speak_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"语音合成循环错误: {e}")

        self.is_speaking = False

    def stop(self):
        """停止语音合成"""
        try:
            self.engine.stop()
            self.is_speaking = False
            # 清空队列
            while not self.speak_queue.empty():
                try:
                    self.speak_queue.get_nowait()
                    self.speak_queue.task_done()
                except queue.Empty:
                    break
        except Exception as e:
            logger.error(f"停止语音合成失败: {e}")

    def set_rate(self, rate: int):
        """设置语速"""
        self.rate = rate
        self.engine.setProperty("rate", rate)

    def set_volume(self, volume: float):
        """设置音量"""
        self.volume = volume
        self.engine.setProperty("volume", volume)

    def set_voice(self, voice_id: int):
        """设置语音"""
        self.voice_id = voice_id
        voices = self.engine.getProperty("voices")
        if voices and len(voices) > voice_id:
            self.engine.setProperty("voice", voices[voice_id].id)
        else:
            logger.warning("指定的语音ID不可用")

    def get_available_voices(self):
        """获取可用的语音列表"""
        try:
            return self.engine.getProperty("voices")
        except Exception as e:
            logger.error(f"获取语音列表失败: {e}")
            return []

    def is_busy(self) -> bool:
        """检查是否正在语音合成"""
        return self.is_speaking
