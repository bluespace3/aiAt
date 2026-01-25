#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
陪伴模式 - 主动反馈模式实现
"""

import logging
import threading
import time
from typing import Callable, Optional

from ..model.model_interface import ModelInterface
from ..ui.pet_window import AIPetWindow

logger = logging.getLogger(__name__)


class CompanionMode:
    """陪伴模式类"""

    def __init__(self, model: ModelInterface, ui: AIPetWindow, config: dict = None):
        self.model = model
        self.ui = ui
        self.config = config or {}
        self.is_active = False
        self.monitoring_thread = None
        self.event_listeners = []
        self.sensitivity = self.config.get("sensitivity", "medium")

        # 敏感度配置
        self.sensitivity_config = {
            "low": {"interval": 5.0, "threshold": 0.3},
            "medium": {"interval": 2.0, "threshold": 0.1},
            "high": {"interval": 1.0, "threshold": 0.05},
        }

    def activate(self):
        """激活陪伴模式"""
        if self.is_active:
            logger.warning("陪伴模式已经在运行中")
            return

        self.is_active = True
        self.ui.update_status("陪伴模式激活！")

        # 暂时禁用事件监听，避免频繁调用模型导致卡顿
        # self._start_event_listening()
        logger.info("事件监听已禁用以提升性能")

        # 启动主动监控
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()

        logger.info("陪伴模式已激活（无事件监听）")

    def deactivate(self):
        """停用陪伴模式"""
        if not self.is_active:
            return

        self.is_active = False
        self.ui.update_status("陪伴模式已停用")

        # 停止事件监听
        self._stop_event_listening()

        # 停止监控线程
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=2)

        logger.info("陪伴模式已停用")

    def _start_event_listening(self):
        """启动事件监听"""
        try:
            from ..utils.event_listener import EventListener

            listener = EventListener()

            # 监听键盘事件
            listener.on_key_press(self._handle_key_event)

            # 监听鼠标事件
            listener.on_mouse_click(self._handle_mouse_event)
            listener.on_mouse_move(self._handle_mouse_move)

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

    def _monitoring_loop(self):
        """监控循环"""
        while self.is_active:
            try:
                # 获取当前敏感度配置
                config = self.sensitivity_config.get(
                    self.sensitivity, self.sensitivity_config["medium"]
                )
                interval = config["interval"]

                # 检查是否有需要主动反馈的场景
                self._check_for_proactive_feedback()

                time.sleep(interval)

            except Exception as e:
                logger.error(f"陪伴模式监控循环错误: {e}")
                time.sleep(1)

    def _check_for_proactive_feedback(self):
        """检查是否需要主动反馈"""
        # 降低主动反馈频率，减少模型调用
        try:
            import random
            import time

            # 只在 3% 概率下主动发言（原来是 10%）
            if random.random() < 0.03:
                friendly_messages = [
                    "需要我帮忙吗？",
                    "我在呢，随时为您服务！",
                    "有什么我可以帮您的吗？",
                    "看起来您在工作，需要休息一下吗？",
                    "我在关注着您的动态～",
                ]
                message = random.choice(friendly_messages)
                self._generate_response(message)

        except Exception as e:
            logger.error(f"主动反馈检查失败: {e}")

    def _handle_key_event(self, key: str):
        """处理键盘事件"""
        if not self.is_active:
            return

        # 可以根据按键类型决定是否触发反馈
        special_keys = ["ctrl", "alt", "shift", "cmd", "win"]
        if key.lower() not in special_keys:
            # 检测到普通按键，可能需要分析上下文
            self._analyze_context_and_respond("keyboard_activity")

    def _handle_mouse_event(self, x: int, y: int, button: str):
        """处理鼠标点击事件"""
        if not self.is_active:
            return

        # 鼠标点击可能表示用户在与某个应用交互
        self._analyze_context_and_respond("mouse_click")

    def _handle_mouse_move(self, x: int, y: int):
        """处理鼠标移动事件"""
        if not self.is_active:
            return

        # 可以用于检测用户是否在浏览特定区域
        pass

    def _analyze_context_and_respond(self, event_type: str):
        """分析上下文并生成响应"""
        try:
            # 获取当前屏幕内容（如果可用）
            from ..screen.screen_manager import ScreenManager

            screen_manager = ScreenManager()
            analysis_result = screen_manager.analyze_current_screen()

            if analysis_result:
                # 使用模型生成响应
                prompt = f"用户正在{event_type}，当前屏幕内容: {analysis_result.get('detected_text', '')}"
                response = self.model.generate_response(prompt, analysis_result)
                self._generate_response(response)
            else:
                # 如果无法获取屏幕内容，使用简单响应
                simple_responses = {
                    "keyboard_activity": "检测到您在输入，需要我帮忙吗？",
                    "mouse_click": "检测到鼠标点击，有什么我可以协助的吗？",
                }
                response = simple_responses.get(event_type, "我注意到您的操作，需要帮助吗？")
                self._generate_response(response)

        except Exception as e:
            logger.error(f"上下文分析失败: {e}")

    def _generate_response(self, response: str):
        """生成响应（语音+UI）"""
        try:
            # 更新UI状态
            self.ui.update_status(response)

            # 语音合成（如果可用）
            from ..voice.voice_manager import VoiceManager

            # 注意：这里需要从主应用获取VoiceManager实例
            # 在实际实现中，应该通过依赖注入或全局状态管理

            logger.info(f"陪伴模式响应: {response}")

        except Exception as e:
            logger.error(f"生成响应失败: {e}")

    def set_sensitivity(self, sensitivity: str):
        """设置敏感度"""
        if sensitivity in self.sensitivity_config:
            self.sensitivity = sensitivity
            logger.info(f"陪伴模式敏感度设置为: {sensitivity}")
        else:
            logger.warning(f"无效的敏感度设置: {sensitivity}")

    def get_sensitivity(self) -> str:
        """获取当前敏感度"""
        return self.sensitivity

    def is_active_mode(self) -> bool:
        """检查是否处于活跃状态"""
        return self.is_active

    def cleanup(self):
        """清理资源"""
        self.deactivate()
