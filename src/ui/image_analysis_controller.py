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
            # 0. 验证文件路径
            from pathlib import Path
            path_obj = Path(file_path).resolve()

            # 检查是否是文件
            if not path_obj.is_file():
                raise ValueError(f"路径不是文件: {file_path}")

            # 检查文件扩展名
            allowed_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'}
            if path_obj.suffix.lower() not in allowed_extensions:
                raise ValueError(f"不支持的文件类型: {path_obj.suffix}")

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
        except ValueError as e:
            error_msg = f"文件验证失败: {str(e)}"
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
        detected_text = result.get("detected_text", "")
        ai_analysis = result.get("ai_analysis", "")
        summary = result.get("summary", "")

        # 构建 Markdown
        lines = []
        lines.append(f"## 📸 {source}")
        lines.append("")

        # 识别的原文（如果有）
        if detected_text and len(detected_text) > 0:
            lines.append("### 识别内容")
            lines.append("")
            lines.append(detected_text)
            lines.append("")

        # AI 分析回复
        if ai_analysis:
            lines.append("### AI 回复")
            lines.append("")
            lines.append(ai_analysis)
            lines.append("")
        elif summary:
            # 回退到使用summary
            lines.append("### 分析结果")
            lines.append("")
            lines.append(summary)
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
