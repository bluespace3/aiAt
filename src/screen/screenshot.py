#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
屏幕截图模块 - 实时屏幕截图功能
"""

import logging
import platform
from typing import Optional, Tuple

import cv2
import numpy as np
from PIL import ImageGrab
from PIL.Image import Image

logger = logging.getLogger(__name__)


class Screenshot:
    """屏幕截图类"""

    def __init__(self):
        self.is_windows = platform.system() == "Windows"
        self.is_mac = platform.system() == "Darwin"
        self.is_linux = platform.system() == "Linux"

    def capture_full_screen(self) -> Optional[Image]:
        """
        截取全屏截图

        Returns:
            PIL Image对象，如果失败则返回None
        """
        try:
            screenshot = ImageGrab.grab()
            logger.debug("全屏截图成功")
            return screenshot
        except Exception as e:
            logger.error(f"全屏截图失败: {e}")
            return None

    def capture_region(self, bbox: Tuple[int, int, int, int]) -> Optional[Image]:
        """
        截取指定区域截图

        Args:
            bbox: (left, top, right, bottom) 坐标元组

        Returns:
            PIL Image对象，如果失败则返回None
        """
        try:
            screenshot = ImageGrab.grab(bbox=bbox)
            logger.debug(f"区域截图成功: {bbox}")
            return screenshot
        except Exception as e:
            logger.error(f"区域截图失败: {e}")
            return None

    def capture_active_window(self) -> Optional[Image]:
        """
        截取活动窗口截图（平台相关实现）

        Returns:
            PIL Image对象，如果失败则返回None
        """
        try:
            if self.is_windows:
                return self._capture_active_window_windows()
            elif self.is_mac:
                return self._capture_active_window_mac()
            elif self.is_linux:
                return self._capture_active_window_linux()
            else:
                logger.warning("不支持的平台，回退到全屏截图")
                return self.capture_full_screen()
        except Exception as e:
            logger.error(f"活动窗口截图失败: {e}")
            return None

    def _capture_active_window_windows(self) -> Optional[Image]:
        """Windows平台活动窗口截图"""
        try:
            import win32con
            import win32gui

            # 获取活动窗口句柄
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd:
                return self.capture_full_screen()

            # 获取窗口位置和大小
            left, top, right, bottom = win32gui.GetWindowRect(hwnd)
            # 检查窗口是否最小化
            if win32gui.IsIconic(hwnd):
                return self.capture_full_screen()

            # 截取窗口区域
            return self.capture_region((left, top, right, bottom))

        except ImportError:
            logger.warning("缺少pywin32库，回退到全屏截图")
            return self.capture_full_screen()
        except Exception as e:
            logger.error(f"Windows活动窗口截图失败: {e}")
            return self.capture_full_screen()

    def _capture_active_window_mac(self) -> Optional[Image]:
        """macOS平台活动窗口截图"""
        # macOS的实现可能需要使用不同的方法
        # 这里暂时回退到全屏截图
        logger.warning("macOS活动窗口截图未实现，回退到全屏截图")
        return self.capture_full_screen()

    def _capture_active_window_linux(self) -> Optional[Image]:
        """Linux平台活动窗口截图"""
        # Linux的实现可能需要使用X11或其他窗口管理器API
        # 这里暂时回退到全屏截图
        logger.warning("Linux活动窗口截图未实现，回退到全屏截图")
        return self.capture_full_screen()

    def convert_to_opencv(self, pil_image: Image) -> Optional[np.ndarray]:
        """
        将PIL图像转换为OpenCV格式

        Args:
            pil_image: PIL Image对象

        Returns:
            OpenCV图像数组，如果失败则返回None
        """
        try:
            # 转换为RGB格式（OpenCV使用BGR）
            rgb_image = pil_image.convert("RGB")
            # 转换为numpy数组
            opencv_image = np.array(rgb_image)
            # 转换RGB到BGR
            bgr_image = cv2.cvtColor(opencv_image, cv2.COLOR_RGB2BGR)
            return bgr_image
        except Exception as e:
            logger.error(f"图像格式转换失败: {e}")
            return None

    def save_screenshot(self, image: Image, filepath: str) -> bool:
        """
        保存截图到文件

        Args:
            image: PIL Image对象
            filepath: 保存路径

        Returns:
            保存是否成功
        """
        try:
            image.save(filepath)
            logger.info(f"截图已保存: {filepath}")
            return True
        except Exception as e:
            logger.error(f"保存截图失败: {e}")
            return False

    def get_screen_size(self) -> Tuple[int, int]:
        """
        获取屏幕尺寸

        Returns:
            (width, height) 元组
        """
        try:
            screen = ImageGrab.grab()
            return screen.size
        except Exception as e:
            logger.error(f"获取屏幕尺寸失败: {e}")
            return (1920, 1080)  # 默认值
