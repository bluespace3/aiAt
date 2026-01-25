#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
唤醒词检测模块 - 低功耗唤醒词检测
"""

import speech_recognition as sr
import threading
import logging
from typing import Callable, Optional

from ..config.defaults import ScreenDefaults

logger = logging.getLogger(__name__)


class WakeWordDetector:
    """唤醒词检测器"""

    def __init__(self, wake_words: list = None, language: str = "zh-CN"):
        self.wake_words = wake_words or ["小助手", "你好", "hello"]
        self.language = language
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.is_listening = False
        self.callback = None
        self.listening_thread = None

        # 配置低功耗监听
        self.recognizer.energy_threshold = 200
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.5

    def start_listening(self, callback: Callable[[str], None]):
        """
        开始监听唤醒词

        Args:
            callback: 唤醒词检测到时的回调函数
        """
        if self.is_listening:
            logger.warning("唤醒词检测已经在运行中")
            return

        try:
            self.microphone = sr.Microphone()
            with self.microphone as source:
                logger.info("正在校准麦克风用于唤醒词检测...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

            self.callback = callback
            self.is_listening = True
            self.listening_thread = threading.Thread(
                target=self._listen_loop,
                daemon=True
            )
            self.listening_thread.start()
            logger.info(f"唤醒词检测已启动，监听关键词: {', '.join(self.wake_words)}")

        except Exception as e:
            logger.error(f"启动唤醒词检测失败: {e}")
            self.is_listening = False

    def stop_listening(self):
        """停止监听唤醒词"""
        self.is_listening = False
        if self.listening_thread and self.listening_thread.is_alive():
            self.listening_thread.join(timeout=2)
        logger.info("唤醒词检测已停止")

    def _listen_loop(self):
        """唤醒词监听循环"""
        while self.is_listening:
            try:
                with self.microphone as source:
                    logger.debug("监听唤醒词...")
                    # 使用较短的监听时间以降低功耗
                    audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=3)

                # 尝试识别
                text = self._recognize_audio(audio)
                if text:
                    detected_word = self._check_wake_words(text)
                    if detected_word:
                        logger.info(f"检测到唤醒词: {detected_word}")
                        if self.callback:
                            self.callback(detected_word)

            except sr.WaitTimeoutError:
                # 超时是正常的，继续监听
                continue
            except sr.UnknownValueError:
                # 无法识别，继续监听
                continue
            except sr.RequestError as e:
                logger.error(f"语音识别服务错误: {e}")
                continue
            except Exception as e:
                logger.error(f"唤醒词检测错误: {e}")
                continue

    def _recognize_audio(self, audio) -> str:
        """识别音频"""
        try:
            # 优先使用离线识别（如果可用）
            text = self._recognize_offline(audio)
            if not text:
                # 回退到在线识别
                text = self._recognize_online(audio)
            return text
        except Exception as e:
            logger.debug(f"音频识别失败: {e}")
            return ""

    def _recognize_offline(self, audio) -> str:
        """离线语音识别"""
        try:
            # 尝试使用Vosk
            from vosk import Model, KaldiRecognizer
            import json

            model_path = ScreenDefaults.DEFAULT_VOSK_MODEL_PATH
            model = Model(model_path)
            recognizer = KaldiRecognizer(model, 16000)

            audio_data = audio.get_wav_data(convert_rate=16000, convert_width=2)
            if recognizer.AcceptWaveform(audio_data):
                result = json.loads(recognizer.Result())
                return result.get("text", "")

        except (ImportError, FileNotFoundError):
            pass
        except Exception as e:
            logger.debug(f"离线识别失败: {e}")

        return ""

    def _recognize_online(self, audio) -> str:
        """在线语音识别"""
        try:
            return self.recognizer.recognize_google(audio, language=self.language)
        except Exception as e:
            logger.debug(f"在线识别失败: {e}")
            return ""

    def _check_wake_words(self, text: str) -> Optional[str]:
        """检查是否包含唤醒词"""
        if not text:
            return None

        text_lower = text.lower()
        for wake_word in self.wake_words:
            if wake_word.lower() in text_lower:
                return wake_word

        return None

    def add_wake_word(self, wake_word: str):
        """添加唤醒词"""
        if wake_word not in self.wake_words:
            self.wake_words.append(wake_word)
            logger.info(f"已添加唤醒词: {wake_word}")

    def remove_wake_word(self, wake_word: str):
        """移除唤醒词"""
        if wake_word in self.wake_words:
            self.wake_words.remove(wake_word)
            logger.info(f"已移除唤醒词: {wake_word}")

    def get_wake_words(self) -> list:
        """获取当前唤醒词列表"""
        return self.wake_words.copy()

    def is_active(self) -> bool:
        """检查是否正在监听"""
        return self.is_listening