#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
屏幕感知管理器 - 整合截图、OCR和多模态分析
"""

import logging
import threading
import time
from typing import Callable, Dict, Optional

from .multimodal import MultimodalAnalyzer
from .ocr import OCR
from .screenshot import Screenshot

logger = logging.getLogger(__name__)


class ScreenManager:
    """屏幕感知管理器"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.screenshot = Screenshot()
        self.ocr = OCR(self.config.get("ocr", {}))
        self.analyzer = MultimodalAnalyzer(self.config.get("analyzer", {}))

        self.is_monitoring = False
        self.monitoring_thread = None
        self.analysis_callback = None
        self.last_screenshot_hash = None

        # 监控配置
        self.monitoring_config = self.config.get(
            "monitoring",
            {
                "interval": 2.0,  # 分析间隔（秒）
                "auto_analyze": True,  # 自动分析
                "detect_changes": True,  # 检测变化
                "change_threshold": 0.1,  # 变化阈值（10%）
            },
        )

    def start_monitoring(self, callback: Callable[[Dict], None] = None):
        """
        开始监控屏幕

        Args:
            callback: 分析结果回调函数
        """
        if self.is_monitoring:
            logger.warning("屏幕监控已经在运行中")
            return

        self.analysis_callback = callback
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        logger.info("屏幕监控已启动")

    def stop_monitoring(self):
        """停止监控屏幕"""
        if not self.is_monitoring:
            return

        self.is_monitoring = False
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=2)
        logger.info("屏幕监控已停止")

    def _monitoring_loop(self):
        """监控循环"""
        while self.is_monitoring:
            try:
                # 检查是否需要分析
                if self.monitoring_config.get("auto_analyze", True):
                    result = self.analyze_current_screen()
                    if result and self.analysis_callback:
                        self.analysis_callback(result)

                # 等待下一个分析周期
                interval = self.monitoring_config.get("interval", 2.0)
                time.sleep(interval)

            except Exception as e:
                logger.error(f"屏幕监控循环错误: {e}")
                time.sleep(1)  # 出错时短暂等待后继续

    def analyze_current_screen(self) -> Optional[Dict]:
        """
        分析当前屏幕内容

        Returns:
            分析结果字典，如果失败则返回None
        """
        try:
            # 截取屏幕
            screenshot = self.screenshot.capture_full_screen()
            if not screenshot:
                logger.error("屏幕截图失败")
                return None

            # 检测变化（如果启用）
            if self.monitoring_config.get("detect_changes", True):
                current_hash = self._calculate_image_hash(screenshot)
                if self.last_screenshot_hash and self._calculate_change_ratio(
                    self.last_screenshot_hash, current_hash
                ) < self.monitoring_config.get("change_threshold", 0.1):
                    logger.debug("屏幕变化小于阈值，跳过分析")
                    return None
                self.last_screenshot_hash = current_hash

            # OCR识别
            text = self.ocr.recognize_text(screenshot)
            if text is None:
                logger.error("OCR识别失败")
                return None

            # 多模态分析
            analysis_result = self.analyzer.analyze_screen_content(text, screenshot)
            logger.info(f"屏幕分析完成，场景类型: {analysis_result.get('scene_type', 'unknown')}")

            return analysis_result

        except Exception as e:
            logger.error(f"屏幕分析失败: {e}")
            return None

    def analyze_selected_region(self, bbox: tuple) -> Optional[Dict]:
        """
        分析指定区域

        Args:
            bbox: (left, top, right, bottom) 坐标元组

        Returns:
            分析结果字典，如果失败则返回None
        """
        try:
            # 截取指定区域
            screenshot = self.screenshot.capture_region(bbox)
            if not screenshot:
                logger.error("区域截图失败")
                return None

            # OCR识别
            text = self.ocr.recognize_text(screenshot)
            if text is None:
                logger.error("OCR识别失败")
                return None

            # 多模态分析
            analysis_result = self.analyzer.analyze_screen_content(text, screenshot)
            logger.info(f"区域分析完成，场景类型: {analysis_result.get('scene_type', 'unknown')}")

            return analysis_result

        except Exception as e:
            logger.error(f"区域分析失败: {e}")
            return None

    def _calculate_image_hash(self, image) -> str:
        """计算图像哈希（简单实现）"""
        try:
            # 转换为灰度图并调整大小
            gray_image = image.convert("L")
            small_image = gray_image.resize((16, 16), Image.Resampling.LANCZOS)

            # 计算平均值
            pixels = list(small_image.getdata())
            avg = sum(pixels) / len(pixels)

            # 生成哈希
            hash_str = "".join(["1" if pixel > avg else "0" for pixel in pixels])
            return hash_str
        except Exception as e:
            logger.warning(f"图像哈希计算失败: {e}")
            return ""

    def _calculate_change_ratio(self, hash1: str, hash2: str) -> float:
        """计算两个哈希的差异比例"""
        if len(hash1) != len(hash2) or len(hash1) == 0:
            return 1.0

        differences = sum(c1 != c2 for c1, c2 in zip(hash1, hash2))
        return differences / len(hash1)

    def set_monitoring_config(self, config: dict):
        """设置监控配置"""
        self.monitoring_config.update(config)
        logger.info(f"监控配置已更新: {config}")

    def get_monitoring_config(self) -> dict:
        """获取监控配置"""
        return self.monitoring_config.copy()

    def is_monitoring_active(self) -> bool:
        """检查监控是否活跃"""
        return self.is_monitoring

    def cleanup(self):
        """清理资源"""
        self.stop_monitoring()
