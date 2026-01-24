#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片预处理器

提供图片验证和调整大小等预处理功能。
"""

import logging
from io import BytesIO
from typing import Tuple

try:
    from PIL import Image as PILImage
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False

logger = logging.getLogger(__name__)


class ImageProcessor:
    """图片预处理器"""

    @staticmethod
    def validate_image(
        image_data: bytes,
        max_size_mb: float = 10.0
    ) -> bool:
        """
        验证图片大小

        Args:
            image_data: 图片二进制数据
            max_size_mb: 最大文件大小（MB）

        Returns:
            True if valid

        Raises:
            ValueError: 如果图片过大
            TypeError: 如果数据类型错误
        """
        if not isinstance(image_data, bytes):
            raise TypeError(f"图片数据必须是 bytes 类型，实际类型: {type(image_data)}")

        if not image_data:
            raise ValueError("图片数据为空")

        size_mb = len(image_data) / (1024 * 1024)
        if size_mb > max_size_mb:
            raise ValueError(
                f"图片过大: {size_mb:.2f}MB (最大 {max_size_mb}MB)"
            )

        logger.debug(f"图片验证通过: {size_mb:.2f}MB")
        return True

    @staticmethod
    def resize_image_if_needed(
        pil_image,
        max_width: int = 4096,
        max_height: int = 4096
    ) -> PILImage.Image:
        """
        调整图片大小（如果需要）

        Args:
            pil_image: PIL Image 对象
            max_width: 最大宽度
            max_height: 最大高度

        Returns:
            调整后的 PIL Image 对象
        """
        if not PILLOW_AVAILABLE:
            logger.warning("Pillow 未安装，跳过图片调整")
            return pil_image

        width, height = pil_image.size

        # 检查是否需要调整
        if width <= max_width and height <= max_height:
            logger.debug(f"图片尺寸符合要求: {width}x{height}")
            return pil_image

        # 计算新的尺寸
        ratio = min(max_width / width, max_height / height)
        new_size = (int(width * ratio), int(height * ratio))

        logger.info(f"调整图片大小: {width}x{height} -> {new_size[0]}x{new_size[1]}")

        # 调整大小（使用高质量重采样）
        resized_image = pil_image.resize(
            new_size,
            PILImage.Resampling.LANCZOS
        )

        return resized_image

    @staticmethod
    def convert_to_rgb(pil_image) -> PILImage.Image:
        """
        转换图片为 RGB 格式

        Args:
            pil_image: PIL Image 对象

        Returns:
            RGB 格式的 PIL Image 对象
        """
        if not PILLOW_AVAILABLE:
            logger.warning("Pillow 未安装，跳过格式转换")
            return pil_image

        if pil_image.mode != 'RGB':
            logger.debug(f"转换图片格式: {pil_image.mode} -> RGB")
            return pil_image.convert('RGB')

        return pil_image

    @staticmethod
    def bytes_to_pil_image(image_data: bytes) -> PILImage.Image:
        """
        将 bytes 数据转换为 PIL Image

        Args:
            image_data: 图片二进制数据

        Returns:
            PIL Image 对象

        Raises:
            ValueError: 如果图片数据无效
        """
        if not PILLOW_AVAILABLE:
            raise ImportError("Pillow 未安装，无法处理图片")

        try:
            pil_image = PILImage.open(BytesIO(image_data))
            # 验证图片可以正常读取
            pil_image.verify()
            # 重新打开（verify 会关闭文件）
            pil_image = PILImage.open(BytesIO(image_data))
            return pil_image
        except Exception as e:
            raise ValueError(f"无效的图片数据: {e}")

    @staticmethod
    def pil_image_to_bytes(
        pil_image,
        format: str = 'PNG',
        quality: int = 95
    ) -> bytes:
        """
        将 PIL Image 转换为 bytes

        Args:
            pil_image: PIL Image 对象
            format: 图片格式 (PNG, JPEG, etc.)
            quality: JPEG 质量 (1-100)

        Returns:
            图片二进制数据
        """
        if not PILLOW_AVAILABLE:
            raise ImportError("Pillow 未安装，无法处理图片")

        buffer = BytesIO()

        # 保存参数
        save_kwargs = {'format': format}
        if format.upper() in ['JPEG', 'JPG']:
            save_kwargs['quality'] = quality

        pil_image.save(buffer, **save_kwargs)
        return buffer.getvalue()

    @staticmethod
    def preprocess_image(
        image_data: bytes,
        max_size_mb: float = 10.0,
        max_width: int = 4096,
        max_height: int = 4096,
        output_format: str = 'PNG'
    ) -> bytes:
        """
        完整的图片预处理流程

        1. 验证图片大小
        2. 转换为 PIL Image
        3. 转换为 RGB
        4. 调整大小（如果需要）
        5. 转换回 bytes

        Args:
            image_data: 图片二进制数据
            max_size_mb: 最大文件大小（MB）
            max_width: 最大宽度
            max_height: 最大高度
            output_format: 输出格式

        Returns:
            处理后的图片二进制数据

        Raises:
            ValueError: 如果图片无效或过大
        """
        # 1. 验证大小
        ImageProcessor.validate_image(image_data, max_size_mb)

        # 2. 转换为 PIL Image
        pil_image = ImageProcessor.bytes_to_pil_image(image_data)

        # 3. 转换为 RGB
        pil_image = ImageProcessor.convert_to_rgb(pil_image)

        # 4. 调整大小
        pil_image = ImageProcessor.resize_image_if_needed(
            pil_image,
            max_width,
            max_height
        )

        # 5. 转换回 bytes
        return ImageProcessor.pil_image_to_bytes(pil_image, output_format)


# 便捷函数
def validate_image(image_data: bytes, max_size_mb: float = 10.0) -> bool:
    """验证图片大小（便捷函数）"""
    return ImageProcessor.validate_image(image_data, max_size_mb)


def resize_image_if_needed(
    pil_image,
    max_width: int = 4096,
    max_height: int = 4096
) -> PILImage.Image:
    """调整图片大小（便捷函数）"""
    return ImageProcessor.resize_image_if_needed(pil_image, max_width, max_height)


def preprocess_image(
    image_data: bytes,
    max_size_mb: float = 10.0,
    max_width: int = 4096,
    max_height: int = 4096,
    output_format: str = 'PNG'
) -> bytes:
    """完整的图片预处理（便捷函数）"""
    return ImageProcessor.preprocess_image(
        image_data,
        max_size_mb,
        max_width,
        max_height,
        output_format
    )
