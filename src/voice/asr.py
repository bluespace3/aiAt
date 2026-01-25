#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音识别模块 - ASR实现
"""

import speech_recognition as sr
import threading
import queue
import logging
from typing import Optional, Callable

from ..config.defaults import VoiceDefaults, ScreenDefaults

logger = logging.getLogger(__name__)


class ASR:
    """语音识别类"""

    def __init__(self, language: str = None, energy_threshold: int = None):
        self.recognizer = sr.Recognizer()
        self.language = language or VoiceDefaults.DEFAULT_LANGUAGE
        self.energy_threshold = energy_threshold or 40  # 默认阈值40
        self.microphone = None
        self.is_listening = False
        self.callback_queue = queue.Queue()
        self.listening_thread = None

        # 配置语音识别器 - 使用固定阈值
        self.recognizer.energy_threshold = self.energy_threshold
        self.recognizer.dynamic_energy_threshold = False  # 禁用动态阈值
        self.recognizer.pause_threshold = VoiceDefaults.PAUSE_THRESHOLD

        # Vosk模型缓存（避免重复加载）
        self._vosk_model = None
        self._vosk_recognizer = None

    def start_listening(self, callback: Callable[[str], None] = None):
        """
        开始监听语音

        Args:
            callback: 识别结果回调函数
        """
        if self.is_listening:
            logger.warning("语音识别已经在运行中")
            return

        try:
            self.microphone = sr.Microphone()
            # 跳过校准，使用固定阈值
            logger.info(f"使用固定能量阈值: {self.recognizer.energy_threshold}（动态阈值已禁用）")

            self.is_listening = True
            self.listening_thread = threading.Thread(
                target=self._listen_loop,
                args=(callback,),
                daemon=True
            )
            self.listening_thread.start()
            logger.info("语音识别已启动")

        except Exception as e:
            logger.error(f"启动语音识别失败: {e}")
            self.is_listening = False

    def stop_listening(self):
        """停止监听语音"""
        self.is_listening = False
        if self.listening_thread and self.listening_thread.is_alive():
            self.listening_thread.join(timeout=2)
        logger.info("语音识别已停止")

    def _listen_loop(self, callback: Optional[Callable[[str], None]] = None):
        """语音监听循环"""
        while self.is_listening:
            try:
                with self.microphone as source:
                    logger.debug("正在监听...")
                    audio = self.recognizer.listen(
                        source,
                        timeout=VoiceDefaults.LISTEN_TIMEOUT,
                        phrase_time_limit=VoiceDefaults.PHRASE_TIME_LIMIT
                    )

                # 尝试使用Vosk离线模型（如果可用）
                text = self._recognize_with_vosk(audio)
                if not text:
                    # 回退到Google Web Speech API
                    text = self._recognize_with_google(audio)

                if text:
                    logger.info(f"识别结果: {text}")
                    if callback:
                        callback(text)
                    else:
                        self.callback_queue.put(text)

            except sr.WaitTimeoutError:
                logger.debug("监听超时，继续监听...")
                continue
            except sr.UnknownValueError:
                logger.warning("无法识别语音")
                continue
            except sr.RequestError as e:
                logger.error(f"语音识别服务错误: {e}")
                continue
            except Exception as e:
                logger.error(f"语音识别错误: {e}")
                continue

    def _recognize_with_vosk(self, audio) -> str:
        """使用Vosk离线模型进行语音识别"""
        try:
            # 尝试导入vosk
            from vosk import Model, KaldiRecognizer
            import json

            # 使用配置常量中的模型路径
            model_path = ScreenDefaults.DEFAULT_VOSK_MODEL_PATH

            if hasattr(self, '_vosk_model') and hasattr(self, '_vosk_recognizer'):
                model = self._vosk_model
                recognizer = self._vosk_recognizer
            else:
                model = Model(model_path)
                recognizer = KaldiRecognizer(model, VoiceDefaults.DEFAULT_SAMPLE_RATE)
                self._vosk_model = model
                self._vosk_recognizer = recognizer

            # 转换音频数据 - 使用配置常量
            audio_data = audio.get_wav_data(
                convert_rate=VoiceDefaults.DEFAULT_SAMPLE_RATE,
                convert_width=2
            )

            # 分块处理音频数据（关键！）
            chunk_size = 4000
            results = []

            for i in range(0, len(audio_data), chunk_size):
                chunk = audio_data[i:i + chunk_size]
                if recognizer.AcceptWaveform(chunk):
                    result = json.loads(recognizer.Result())
                    text = result.get("text", "")
                    if text:
                        results.append(text)

            # 获取最终剩余结果（关键！）
            final_result = json.loads(recognizer.FinalResult())
            final_text = final_result.get("text", "")
            if final_text:
                results.append(final_text)

            # 合并所有识别结果
            if results:
                return "".join(results)

        except ImportError:
            logger.debug("Vosk未安装，跳过离线识别")
        except FileNotFoundError:
            logger.debug("Vosk模型未找到，跳过离线识别")
        except Exception as e:
            logger.debug(f"Vosk识别失败: {e}")

        return ""

    def _recognize_with_google(self, audio) -> str:
        """使用Google Web Speech API进行语音识别"""
        try:
            text = self.recognizer.recognize_google(audio, language=self.language)
            return text
        except Exception as e:
            logger.debug(f"Google识别失败: {e}")
            return ""

    def get_next_text(self, timeout: float = None) -> Optional[str]:
        """
        获取下一个识别结果

        Args:
            timeout: 等待超时时间（秒）

        Returns:
            识别的文本，如果超时则返回None
        """
        try:
            return self.callback_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def is_active(self) -> bool:
        """检查是否正在监听"""
        return self.is_listening