#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音交互协调器 - 【语音集成入口 #1.5】
连接 ASR → AI → TTS 的完整语音交互流程

职责：
1. 管理 VoiceManager 生命周期
2. 处理 ASR 识别结果，调用 AI 模型
3. 协调 TTS 语音播报
4. 与 UI 线程安全通信
5. 错误处理和降级策略
"""

import logging
import queue
import threading
import time
from typing import Callable, Optional

from .voice_manager import VoiceManager

logger = logging.getLogger(__name__)


class VoiceOrchestrator:
    """
    语音交互协调器

    使用方式：
        orchestrator = VoiceOrchestrator(model, config)
        orchestrator.start()

        # ASR 识别到文本后会自动调用 AI 模型，然后 TTS 播报
    """

    def __init__(self, model, config: dict = None, ui_callback: Callable = None):
        """
        初始化语音交互协调器

        Args:
            model: AI 模型实例（实现 ModelInterface 接口）
            config: 配置字典
            ui_callback: UI 更新回调函数（用于显示消息）
                       签名：ui_callback(role: str, message: str)
                       role: "user" 或 "assistant"
        """
        self.model = model
        self.config = config or {}
        self.ui_callback = ui_callback

        # 语音管理器
        self.voice_manager: Optional[VoiceManager] = None

        # 配置
        voice_config = self.config.get("voice", {})
        self.voice_enabled = voice_config.get("enabled", True)
        self.auto_tts_enabled = voice_config.get("auto_tts_enabled", True)
        self.wake_confirmation_enabled = voice_config.get("wake_confirmation_enabled", True)
        self.wake_confirmation = voice_config.get("wake_confirmation", "我在，请说")
        self.voice_mode = voice_config.get("mode", "silent")

        # 运行状态
        self.is_running = False
        self.is_listening = False  # 是否正在等待用户输入

        # 线程安全队列（用于跨线程通信）
        self._message_queue = queue.Queue()

        logger.info(
            f"语音交互协调器初始化完成（模式: {self.voice_mode}, 启用: {self.voice_enabled}）"
        )

    def _init_voice_manager(self):
        """初始化语音管理器"""
        try:
            voice_config = {
                "asr": {
                    "language": self.config.get("voice", {}).get("language", "zh-CN"),
                    "energy_threshold": self.config.get("voice", {}).get("energy_threshold", 300),
                },
                "tts": {
                    "rate": self.config.get("voice", {}).get("rate", 150),
                    "volume": self.config.get("voice", {}).get("volume", 0.8),
                    "voice_id": self.config.get("voice", {}).get("voice_id", 0),
                },
                "wake_word": {
                    "words": self.config.get("mode", {}).get(
                        "wake_words", ["小助手", "你好", "hello"]
                    ),
                    "language": self.config.get("voice", {}).get("language", "zh-CN"),
                },
            }

            self.voice_manager = VoiceManager(voice_config)
            self.voice_manager.set_mode(self.voice_mode)
            logger.info("语音管理器初始化成功")

        except Exception as e:
            logger.error(f"语音管理器初始化失败: {e}")
            self.voice_enabled = False

    def start(self):
        """启动语音交互"""
        if not self.voice_enabled:
            logger.info("语音交互未启用，跳过启动")
            return

        if self.is_running:
            logger.warning("语音交互已在运行中")
            return

        try:
            # 初始化语音管理器
            self._init_voice_manager()

            # 启动语音交互（传入 ASR 回调）
            self.voice_manager.start_voice_interaction(asr_callback=self._on_asr_result)

            self.is_running = True
            logger.info(f"语音交互已启动（模式: {self.voice_mode}）")

        except Exception as e:
            logger.error(f"启动语音交互失败: {e}", exc_info=True)
            self.voice_enabled = False
            # 降级策略：语音失败不影响主程序运行

    def stop(self):
        """停止语音交互"""
        if not self.is_running:
            return

        try:
            if self.voice_manager:
                self.voice_manager.stop_voice_interaction()
                self.voice_manager.cleanup()

            self.is_running = False
            self.is_listening = False
            logger.info("语音交互已停止")

        except Exception as e:
            logger.error(f"停止语音交互失败: {e}")

    def _on_asr_result(self, text: str):
        """
        【语音集成核心流程】ASR 识别结果处理

        流程：
        1. 显示用户消息（通过 UI 回调）
        2. 调用 AI 模型生成回复
        3. 显示 AI 回复（通过 UI 回调）
        4. TTS 语音播报（如果启用）
        """
        if not text or not text.strip():
            logger.debug("ASR 识别结果为空，跳过")
            return

        text = text.strip()
        logger.info(f"ASR 识别结果: {text}")

        try:
            # 1. 显示用户消息
            if self.ui_callback:
                self._safe_ui_callback("user", text)

            # 2. 调用 AI 模型
            logger.debug("正在调用 AI 模型...")
            ai_response = self.model.generate_response(text)

            if not ai_response:
                ai_response = "抱歉，我没有理解您的意思。"

            logger.info(f"AI 回复: {ai_response[:100]}...")

            # 3. 显示 AI 回复
            if self.ui_callback:
                self._safe_ui_callback("assistant", ai_response)

            # 4. TTS 语音播报（非阻塞）
            if self.auto_tts_enabled and self.voice_manager:
                logger.debug("开始 TTS 语音播报...")
                # 在单独的线程中进行 TTS，避免阻塞
                threading.Thread(
                    target=self._tts_worker, args=(ai_response,), daemon=True, name="TTS-Worker"
                ).start()

        except Exception as e:
            logger.error(f"处理 ASR 结果时出错: {e}", exc_info=True)
            # 向用户反馈错误
            if self.ui_callback:
                self._safe_ui_callback("assistant", f"处理请求时出错: {str(e)}")

    def _tts_worker(self, text: str):
        """TTS 工作线程（独立线程执行，避免阻塞）"""
        try:
            self.voice_manager.speak(text, blocking=False)
        except Exception as e:
            logger.error(f"TTS 播报失败: {e}")

    def _safe_ui_callback(self, role: str, message: str):
        """
        线程安全的 UI 回调

        使用 after 方法确保 UI 更新在主线程中执行
        """
        try:
            if self.ui_callback:
                # 直接调用回调（假设回调函数内部处理线程安全）
                # 如果需要 Tkinter after，可在调用处处理
                self.ui_callback(role, message)
        except Exception as e:
            logger.error(f"UI 回调失败: {e}")

    def speak(self, text: str, blocking: bool = False):
        """
        直接进行 TTS 播报（供外部调用）

        Args:
            text: 要播报的文本
            blocking: 是否阻塞等待完成
        """
        if self.voice_manager:
            self.voice_manager.speak(text, blocking)

    def toggle_voice(self, enabled: Optional[bool] = None):
        """
        切换语音交互开关

        Args:
            enabled: 指定状态，None 表示切换当前状态
        """
        if enabled is None:
            enabled = not self.voice_enabled

        if enabled and not self.is_running:
            logger.info("启用语音交互")
            self.voice_enabled = True
            self.start()
        elif not enabled and self.is_running:
            logger.info("禁用语音交互")
            self.stop()
            self.voice_enabled = False

        logger.info(f"语音交互状态: {'启用' if self.voice_enabled else '禁用'}")

    def set_mode(self, mode: str):
        """
        设置语音模式

        Args:
            mode: "silent" 或 "companion"
        """
        if mode not in ["silent", "companion"]:
            logger.warning(f"无效的语音模式: {mode}")
            return

        self.voice_mode = mode
        if self.voice_manager:
            # 需要重启以应用新模式
            was_running = self.is_running
            if was_running:
                self.stop()
            self.voice_manager.set_mode(mode)
            if was_running:
                self.start()

        logger.info(f"语音模式已切换到: {mode}")

    def is_active(self) -> bool:
        """检查语音交互是否活跃"""
        return self.is_running and self.voice_enabled

    def cleanup(self):
        """清理资源"""
        self.stop()
