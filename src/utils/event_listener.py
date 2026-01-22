#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
事件监听器 - 监听键盘、鼠标和文本选择事件
"""

import logging
import threading
from typing import Callable, Optional

logger = logging.getLogger(__name__)


class EventListener:
    """事件监听器类"""

    def __init__(self):
        self.is_listening = False
        self.listening_thread = None
        self.key_press_callback = None
        self.mouse_click_callback = None
        self.mouse_move_callback = None
        self.text_select_callback = None
        self.double_click_callback = None

        # 平台特定的监听器
        self.platform_listener = None
        self._init_platform_listener()

    def _init_platform_listener(self):
        """初始化平台特定的监听器"""
        import platform
        system = platform.system()

        try:
            if system == "Windows":
                from pynput import keyboard, mouse
                self.keyboard_listener = keyboard.Listener(on_press=self._on_key_press)
                self.mouse_listener = mouse.Listener(
                    on_click=self._on_mouse_click,
                    on_move=self._on_mouse_move
                )
            elif system in ["Darwin", "Linux"]:
                from pynput import keyboard, mouse
                self.keyboard_listener = keyboard.Listener(on_press=self._on_key_press)
                self.mouse_listener = mouse.Listener(
                    on_click=self._on_mouse_click,
                    on_move=self._on_mouse_move
                )
            else:
                logger.warning(f"不支持的平台: {system}")
                self.keyboard_listener = None
                self.mouse_listener = None

        except ImportError as e:
            logger.error(f"导入pynput失败: {e}")
            self.keyboard_listener = None
            self.mouse_listener = None

    def on_key_press(self, callback: Callable[[str], None]):
        """设置键盘按键回调"""
        self.key_press_callback = callback

    def on_mouse_click(self, callback: Callable[[int, int, str], None]):
        """设置鼠标点击回调"""
        self.mouse_click_callback = callback

    def on_mouse_move(self, callback: Callable[[int, int], None]):
        """设置鼠标移动回调"""
        self.mouse_move_callback = callback

    def on_text_select(self, callback: Callable[[str], None]):
        """设置文本选择回调（需要平台特定实现）"""
        self.text_select_callback = callback
        # 注意：文本选择监听在不同平台上实现复杂，这里提供基础框架
        logger.warning("文本选择监听功能需要平台特定实现")

    def on_double_click(self, callback: Callable[[int, int], None]):
        """设置双击回调"""
        self.double_click_callback = callback
        # 双击检测需要在鼠标点击回调中实现

    def _on_key_press(self, key):
        """键盘按键事件处理"""
        if self.key_press_callback and self.is_listening:
            try:
                # 转换key为字符串
                if hasattr(key, 'char') and key.char:
                    key_str = key.char
                elif hasattr(key, 'name'):
                    key_str = key.name
                else:
                    key_str = str(key)

                self.key_press_callback(key_str)
            except Exception as e:
                logger.error(f"键盘事件处理失败: {e}")

    def _on_mouse_click(self, x, y, button, pressed):
        """鼠标点击事件处理"""
        if pressed and self.mouse_click_callback and self.is_listening:
            try:
                button_str = str(button).split('.')[-1] if button else "unknown"
                self.mouse_click_callback(x, y, button_str)

                # 检测双击（简单实现）
                if self.double_click_callback:
                    self._check_double_click(x, y)

            except Exception as e:
                logger.error(f"鼠标点击事件处理失败: {e}")

    def _on_mouse_move(self, x, y):
        """鼠标移动事件处理"""
        if self.mouse_move_callback and self.is_listening:
            try:
                self.mouse_move_callback(x, y)
            except Exception as e:
                logger.error(f"鼠标移动事件处理失败: {e}")

    def _check_double_click(self, x, y):
        """检测双击（简单实现）"""
        import time
        current_time = time.time()
        if hasattr(self, '_last_click_time'):
            time_diff = current_time - self._last_click_time
            if time_diff < 0.3:  # 300ms内算双击
                if self.double_click_callback:
                    self.double_click_callback(x, y)
        self._last_click_time = current_time

    def start_listening(self):
        """开始监听事件"""
        if self.is_listening:
            logger.warning("事件监听已经在运行中")
            return

        if not self.keyboard_listener or not self.mouse_listener:
            logger.error("事件监听器未正确初始化")
            return

        try:
            self.is_listening = True
            self.keyboard_listener.start()
            self.mouse_listener.start()
            logger.info("事件监听已启动")

        except Exception as e:
            logger.error(f"启动事件监听失败: {e}")
            self.is_listening = False

    def stop_listening(self):
        """停止监听事件"""
        if not self.is_listening:
            return

        try:
            if self.keyboard_listener:
                self.keyboard_listener.stop()
            if self.mouse_listener:
                self.mouse_listener.stop()

            self.is_listening = False
            logger.info("事件监听已停止")

        except Exception as e:
            logger.error(f"停止事件监听失败: {e}")

    def is_active(self) -> bool:
        """检查是否正在监听"""
        return self.is_listening

    def cleanup(self):
        """清理资源"""
        self.stop_listening()