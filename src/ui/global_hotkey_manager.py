#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局快捷键管理器

使用 pynput 监听全局键盘事件，支持 F2 快捷键触发屏幕选择。
"""

import logging
from typing import Callable, Optional

try:
    from pynput import keyboard

    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False

logger = logging.getLogger(__name__)


class GlobalHotkeyManager:
    """全局快捷键管理器"""

    def __init__(self, hotkey_callbacks: dict = None):
        """
        初始化全局快捷键管理器

        Args:
            hotkey_callbacks: 快捷键回调字典，如 {"f2": f2_callback, "f3": f3_callback}
        """
        self.hotkey_callbacks = hotkey_callbacks or {}
        self.listener: Optional[keyboard.Listener] = None

        # F2 和 F3 键状态跟踪
        self._f2_pressed = False
        self._f3_pressed = False
        self._last_trigger_time = 0  # 上次触发时间（防抖）
        self._debounce_interval = 0.5  # 防抖间隔（秒）

        # 停止标志，防止停止后仍触发回调
        self._stopped = False

    def start_listening(self):
        """开始监听全局快捷键"""
        if not PYNPUT_AVAILABLE:
            logger.error("pynput 未安装，无法使用全局快捷键功能")
            logger.info("安装方法: pip install pynput")
            return False

        if self.listener is not None:
            logger.warning("快捷键监听器已经在运行")
            return True

        try:
            # 创建监听器（在 Windows 上使用 supress 参数避免某些错误）
            self.listener = keyboard.Listener(
                on_press=self._on_press,
                on_release=self._on_release,
                # Windows 特定参数
                suppress=False,  # 不抑制事件，只是监听
            )

            # 启动监听（非阻塞）
            self.listener.start()

            # 等待一小段时间确保监听器启动成功
            import time

            time.sleep(0.1)

            if not self.listener.is_alive():
                logger.error("快捷键监听器启动失败，进程意外退出")
                return False

            logger.info("全局快捷键监听已启动 (F2触发屏幕选择)")
            return True

        except OSError as e:
            logger.error(f"启动全局快捷键监听失败（系统错误）: {e}")
            logger.info("提示: 可能需要管理员权限运行程序")
            return False
        except Exception as e:
            logger.error(f"启动全局快捷键监听失败: {e}", exc_info=True)
            return False

    def stop(self):
        """停止监听"""
        # 设置停止标志
        self._stopped = True

        if self.listener:
            try:
                self.listener.stop()
                logger.info("全局快捷键监听已停止")

                # 等待监听器线程退出（最多等待1秒）
                import time

                timeout = 1.0
                start_time = time.time()

                while self.listener.is_alive():
                    if time.time() - start_time >= timeout:
                        logger.warning(f"快捷键监听器在 {timeout} 秒后仍未退出，强制继续")
                        break
                    time.sleep(0.05)

                self.listener = None

            except Exception as e:
                logger.error(f"停止全局快捷键监听失败: {e}", exc_info=True)

    def _on_press(self, key):
        """按键按下事件"""
        try:
            # 检测 F2 键按下
            if key == keyboard.Key.f2:
                self._f2_pressed = True
            # 检测 F3 键按下
            elif key == keyboard.Key.f3:
                self._f3_pressed = True
        except AttributeError:
            pass

    def _on_release(self, key):
        """按键释放事件"""
        # 检查停止标志，防止停止后仍触发回调
        if self._stopped:
            return

        try:
            # 检测 F2 键释放
            if key == keyboard.Key.f2 and self._f2_pressed:
                self._f2_pressed = False

                # 防抖检查：避免短时间内重复触发
                import time

                current_time = time.time()
                if current_time - self._last_trigger_time < self._debounce_interval:
                    logger.info(
                        f"F2 防抖：距离上次触发仅 {current_time - self._last_trigger_time:.2f} 秒，已忽略"
                    )
                    return

                self._last_trigger_time = current_time

                # 触发回调
                f2_callback = self.hotkey_callbacks.get("f2")
                if f2_callback and not self._stopped:
                    logger.info("F2 快捷键触发")
                    f2_callback()

            # 检测 F3 键释放
            elif key == keyboard.Key.f3 and self._f3_pressed:
                self._f3_pressed = False

                # 防抖检查：避免短时间内重复触发
                import time

                current_time = time.time()
                if current_time - self._last_trigger_time < self._debounce_interval:
                    logger.info(
                        f"F3 防抖：距离上次触发仅 {current_time - self._last_trigger_time:.2f} 秒，已忽略"
                    )
                    return

                self._last_trigger_time = current_time

                # 触发回调
                f3_callback = self.hotkey_callbacks.get("f3")
                if f3_callback and not self._stopped:
                    logger.info("F3 快捷键触发")
                    f3_callback()

        except AttributeError:
            pass

    def is_running(self) -> bool:
        """检查监听器是否正在运行"""
        return self.listener is not None and self.listener.is_alive()


# 便捷函数
def create_global_hotkey_manager(hotkey_callbacks: dict = None) -> GlobalHotkeyManager:
    """
    创建全局快捷键管理器（便捷函数）

    Args:
        hotkey_callbacks: 快捷键回调字典，如 {"f2": f2_callback, "f3": f3_callback}

    Returns:
        GlobalHotkeyManager 实例
    """
    return GlobalHotkeyManager(hotkey_callbacks)
