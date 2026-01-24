#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片分析控制器 - 处理图片上传和截图分析

提供统一的接口处理图片识别任务，调用 VisionModel 进行分析。
"""

import logging
import base64
import io
from typing import Dict, Any, Optional, Callable
from pathlib import Path

from PIL import Image as PILImage

logger = logging.getLogger(__name__)


class ImageAnalysisController:
    """图片分析控制器 - 处理图片上传和截图分析"""

    def __init__(self, vision_model):
        """
        初始化图片分析控制器

        Args:
            vision_model: VisionModel 实例
        """
        self.vision_model = vision_model
        self.on_result_callback: Optional[Callable[[str], None]] = None
        self.on_error_callback: Optional[Callable[[str], None]] = None

    def set_callbacks(
        self,
        on_result: Callable[[str], None] = None,
        on_error: Callable[[str], None] = None
    ):
        """
        设置回调函数

        Args:
            on_result: 结果回调，接收格式化的 Markdown 字符串
            on_error: 错误回调，接收错误消息
        """
        self.on_result_callback = on_result
        self.on_error_callback = on_error

    def analyze_image_file(
        self,
        file_path: str,
        image_data: bytes = None
    ) -> str:
        """
        分析上传的图片文件

        Args:
            file_path: 图片文件路径
            image_data: 图片二进制数据（可选，如果提供则直接使用）

        Returns:
            格式化的 Markdown 分析结果
        """
        try:
            # 1. 读取图片数据（如果未提供）
            if image_data is None:
                with open(file_path, 'rb') as f:
                    image_data = f.read()

            # 2. 调用 VisionModel.analyze_screen_content()
            result = self.vision_model.analyze_screen_content(
                image=file_path,
                text=None,
                ui_elements=[]
            )

            # 3. 格式化结果为 Markdown
            formatted_result = self._format_analysis_result(result, file_path)

            # 4. 通过回调返回结果
            if self.on_result_callback:
                self.on_result_callback(formatted_result)

            return formatted_result

        except FileNotFoundError:
            error_msg = f"文件不存在: {file_path}"
            logger.error(error_msg)
            if self.on_error_callback:
                self.on_error_callback(error_msg)
            raise
        except Exception as e:
            error_msg = f"图片分析失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            if self.on_error_callback:
                self.on_error_callback(error_msg)
            raise

    def analyze_screenshot(
        self,
        image_bytes: bytes,
        bbox: tuple = None
    ) -> str:
        """
        分析屏幕截图

        Args:
            image_bytes: 图片二进制数据
            bbox: 边界框 (x1, y1, x2, y2)，可选

        Returns:
            格式化的 Markdown 分析结果
        """
        try:
            # 1. 验证图片数据
            if not image_bytes:
                raise ValueError("图片数据为空")

            # 2. 调用 VisionModel.analyze_screen_content()
            result = self.vision_model.analyze_screen_content(
                image=image_bytes,
                text=None,
                ui_elements=[]
            )

            # 3. 格式化结果
            location_info = f"区域 {bbox}" if bbox else "全屏截图"
            formatted_result = self._format_analysis_result(
                result,
                location_info
            )

            # 4. 通过回调返回结果
            if self.on_result_callback:
                self.on_result_callback(formatted_result)

            return formatted_result

        except Exception as e:
            error_msg = f"截图分析失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            if self.on_error_callback:
                self.on_error_callback(error_msg)
            raise

    def _format_analysis_result(
        self,
        result: Dict[str, Any],
        source: str
    ) -> str:
        """
        格式化分析结果为 Markdown

        Args:
            result: VisionModel 返回的分析结果
            source: 来源信息（文件名或区域描述）

        Returns:
            Markdown 格式的分析结果
        """
        # 提取结果字段
        scene_type = result.get("scene_type", "unknown")
        summary = result.get("summary", "无法识别")
        ui_elements = result.get("ui_elements", [])
        key_info = result.get("key_info", {})
        suggested_action = result.get("suggested_action", "")
        confidence = result.get("confidence", 0)
        detected_text = result.get("detected_text", "")

        # 场景类型映射
        scene_names = {
            "game": "游戏",
            "video": "视频",
            "browser": "浏览器",
            "document": "文档",
            "chat": "聊天",
            "code": "代码",
            "other": "其他"
        }
        scene_name = scene_names.get(scene_type, scene_type)

        # 构建 Markdown
        lines = []
        lines.append("## 📸 屏幕分析结果")
        lines.append("")
        lines.append(f"**来源**: {source}")
        lines.append("")
        lines.append(f"### 场景: {scene_name}")
        lines.append("")
        lines.append(summary)
        lines.append("")

        # UI 元素
        if ui_elements:
            lines.append("### 🎯 检测到的 UI 元素")
            lines.append("")
            lines.append(", ".join(ui_elements))
            lines.append("")

        # 关键信息
        if key_info:
            lines.append("### 📊 关键信息")
            lines.append("")
            lines.append("| 项目 | 内容 |")
            lines.append("|------|------|")
            for key, value in key_info.items():
                lines.append(f"| {key} | {value} |")
            lines.append("")

        # 检测到的文本（如果有的话）
        if detected_text and len(detected_text) > 0:
            # 限制文本长度
            display_text = detected_text[:200] + "..." if len(detected_text) > 200 else detected_text
            lines.append("### 📝 识别到的文本")
            lines.append("")
            lines.append(f"``")
            lines.append(display_text)
            lines.append(f"``")
            lines.append("")

        # 置信度
        if confidence:
            confidence_percent = int(confidence * 100)
            lines.append(f"**置信度**: {confidence_percent}%")
            lines.append("")

        # AI 建议
        if suggested_action:
            lines.append("### 💡 AI 建议")
            lines.append("")
            lines.append(suggested_action)
            lines.append("")

        return "\n".join(lines)


# 便捷函数
def create_image_analysis_controller(vision_model) -> ImageAnalysisController:
    """
    创建图片分析控制器（便捷函数）

    Args:
        vision_model: VisionModel 实例

    Returns:
        ImageAnalysisController 实例
    """
    return ImageAnalysisController(vision_model)
