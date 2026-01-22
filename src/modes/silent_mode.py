#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
静音模式 - 被动触发模式实现
"""

import logging
import threading
from typing import Optional, Callable
from ..model.model_interface import ModelInterface
from ..ui.pet_window import AIPetWindow

logger = logging.getLogger(__name__)


class SilentMode:
    """静音模式类"""

    def __init__(self, model: ModelInterface, ui: AIPetWindow, config: dict = None):
        self.model = model
        self.ui = ui
        self.config = config or {}
        self.is_active = False
        self.event_listeners = []
        self.wake_word_detector = None

        # 静音模式配置
        self.trigger_config = {
            "wake_words": self.config.get("wake_words", ["小助手", "你好", "hello"]),
            "text_selection": self.config.get("text_selection", True),
            "double_click": self.config.get("double_click", True)
        }

    def activate(self):
        """激活静音模式"""
        if self.is_active:
            logger.warning("静音模式已经在运行中")
            return

        self.is_active = True
        self.ui.update_status("静音模式激活！")

        # 启动唤醒词检测
        self._start_wake_word_detection()

        # 启动事件监听
        self._start_event_listening()

        logger.info("静音模式已激活")

    def deactivate(self):
        """停用静音模式"""
        if not self.is_active:
            return

        self.is_active = False
        self.ui.update_status("静音模式已停用")

        # 停止唤醒词检测
        self._stop_wake_word_detection()

        # 停止事件监听
        self._stop_event_listening()

        logger.info("静音模式已停用")

    def _start_wake_word_detection(self):
        """启动唤醒词检测"""
        try:
            from ..voice.wake_word import WakeWordDetector

            self.wake_word_detector = WakeWordDetector(
                wake_words=self.trigger_config["wake_words"]
            )

            def wake_word_callback(wake_word: str):
                self._handle_wake_word(wake_word)

            self.wake_word_detector.start_listening(wake_word_callback)
            logger.info(f"唤醒词检测已启动，关键词: {', '.join(self.trigger_config['wake_words'])}")

        except Exception as e:
            logger.error(f"启动唤醒词检测失败: {e}")

    def _stop_wake_word_detection(self):
        """停止唤醒词检测"""
        if self.wake_word_detector:
            try:
                self.wake_word_detector.stop_listening()
                self.wake_word_detector = None
            except Exception as e:
                logger.error(f"停止唤醒词检测失败: {e}")

    def _start_event_listening(self):
        """启动事件监听"""
        try:
            from ..utils.event_listener import EventListener
            listener = EventListener()

            # 监听文本选择事件（如果启用）
            if self.trigger_config["text_selection"]:
                listener.on_text_select(self._handle_text_selection)

            # 监听双击事件（如果启用）
            if self.trigger_config["double_click"]:
                listener.on_double_click(self._handle_double_click)

            self.event_listeners.append(listener)
            listener.start_listening()

            logger.info("事件监听已启动")

        except Exception as e:
            logger.error(f"启动事件监听失败: {e}")

    def _stop_event_listening(self):
        """停止事件监听"""
        for listener in self.event_listeners:
            try:
                listener.stop_listening()
            except Exception as e:
                logger.error(f"停止事件监听失败: {e}")
        self.event_listeners.clear()

    def _handle_wake_word(self, wake_word: str):
        """处理唤醒词"""
        if not self.is_active:
            return

        logger.info(f"检测到唤醒词: {wake_word}")
        self.ui.update_status(f"已唤醒！请说...")

        # 启动语音识别
        self._start_voice_recognition()

    def _handle_text_selection(self, selected_text: str):
        """处理文本选择"""
        if not self.is_active:
            return

        logger.info(f"检测到文本选择: {selected_text[:50]}...")
        self.ui.update_status("正在分析选中文本...")

        # 分析选中文本
        self._analyze_selected_text(selected_text)

    def _handle_double_click(self, x: int, y: int):
        """处理双击事件"""
        if not self.is_active:
            return

        logger.info(f"检测到双击: ({x}, {y})")
        self.ui.update_status("已激活，请说...")

        # 启动语音识别
        self._start_voice_recognition()

    def _start_voice_recognition(self):
        """启动语音识别"""
        try:
            from ..voice.asr import ASR

            def asr_callback(text: str):
                self._handle_voice_input(text)

            asr = ASR()
            asr.start_listening(asr_callback)

            # 限制识别时间（例如10秒）
            def stop_after_timeout():
                import time
                time.sleep(10)
                asr.stop_listening()

            timeout_thread = threading.Thread(target=stop_after_timeout, daemon=True)
            timeout_thread.start()

        except Exception as e:
            logger.error(f"启动语音识别失败: {e}")

    def _analyze_selected_text(self, text: str):
        """分析选中文本"""
        try:
            # 使用模型分析文本
            prompt = f"用户选中了以下文本，请分析并提供帮助: {text}"
            response = self.model.generate_response(prompt)
            self._generate_response(response)

        except Exception as e:
            logger.error(f"文本分析失败: {e}")
            fallback_response = f"您选中的文本是: '{text[:100]}...'。需要我帮您做什么吗？"
            self._generate_response(fallback_response)

    def _handle_voice_input(self, text: str):
        """处理语音输入"""
        if not self.is_active:
            return

        logger.info(f"语音输入: {text}")
        self.ui.update_status(f"正在处理: {text[:30]}...")

        # 使用模型生成响应
        response = self.model.generate_response(text)
        self._generate_response(response)

    def _generate_response(self, response: str):
        """生成响应（语音+UI）"""
        try:
            # 更新UI状态
            self.ui.update_status(response)

            # 语音合成（如果可用）
            from ..voice.tts import TTS
            tts = TTS()
            tts.speak(response)

            logger.info(f"静音模式响应: {response}")

        except Exception as e:
            logger.error(f"生成响应失败: {e}")

    def add_wake_word(self, wake_word: str):
        """添加唤醒词"""
        if wake_word not in self.trigger_config["wake_words"]:
            self.trigger_config["wake_words"].append(wake_word)
            # 如果唤醒词检测器正在运行，需要重启
            if self.wake_word_detector:
                self._stop_wake_word_detection()
                self._start_wake_word_detection()

    def remove_wake_word(self, wake_word: str):
        """移除唤醒词"""
        if wake_word in self.trigger_config["wake_words"]:
            self.trigger_config["wake_words"].remove(wake_word)
            # 如果唤醒词检测器正在运行，需要重启
            if self.wake_word_detector:
                self._stop_wake_word_detection()
                self._start_wake_word_detection()

    def enable_text_selection(self, enable: bool):
        """启用/禁用文本选择触发"""
        self.trigger_config["text_selection"] = enable
        # 需要重新启动事件监听
        self._stop_event_listening()
        self._start_event_listening()

    def enable_double_click(self, enable: bool):
        """启用/禁用双击触发"""
        self.trigger_config["double_click"] = enable
        # 需要重新启动事件监听
        self._stop_event_listening()
        self._start_event_listening()

    def get_trigger_config(self) -> dict:
        """获取触发配置"""
        return self.trigger_config.copy()

    def is_active_mode(self) -> bool:
        """检查是否处于活跃状态"""
        return self.is_active

    def cleanup(self):
        """清理资源"""
        self.deactivate()