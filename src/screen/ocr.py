#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR文本识别模块 - 使用pytesseract进行文本识别
"""

import logging
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import cv2
import numpy as np
from typing import Optional, Dict, List

logger = logging.getLogger(__name__)


class OCR:
    """OCR文本识别类"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.language = self.config.get("language", "chi_sim+eng")  # 中文+英文
        self.psm_mode = self.config.get("psm_mode", 3)  # 页面分割模式
        self.oem_mode = self.config.get("oem_mode", 3)  # OCR引擎模式

        # 配置tesseract路径（如果需要）
        tesseract_path = self.config.get("tesseract_path")
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path

    def recognize_text(self, image: Image.Image) -> Optional[str]:
        """
        识别图像中的文本

        Args:
            image: PIL Image对象

        Returns:
            识别的文本，如果失败则返回None
        """
        try:
            # 预处理图像
            processed_image = self._preprocess_image(image)

            # 构建tesseract配置
            config = f"--psm {self.psm_mode} --oem {self.oem_mode} -l {self.language}"

            # 执行OCR
            text = pytesseract.image_to_string(processed_image, config=config)
            text = text.strip()

            if text:
                logger.info(f"OCR识别成功，文本长度: {len(text)}")
                return text
            else:
                logger.debug("OCR未识别到文本")
                return ""

        except Exception as e:
            logger.error(f"OCR识别失败: {e}")
            return None

    def recognize_text_with_boxes(self, image: Image.Image) -> Optional[Dict]:
        """
        识别文本并获取位置信息

        Args:
            image: PIL Image对象

        Returns:
            包含文本和位置信息的字典，如果失败则返回None
        """
        try:
            processed_image = self._preprocess_image(image)
            config = f"--psm {self.psm_mode} --oem {self.oem_mode} -l {self.language}"

            # 获取详细数据
            data = pytesseract.image_to_data(
                processed_image,
                config=config,
                output_type=pytesseract.Output.DICT
            )

            # 过滤置信度低的结果
            min_confidence = self.config.get("min_confidence", 50)
            filtered_data = {
                'text': [],
                'left': [],
                'top': [],
                'width': [],
                'height': [],
                'conf': []
            }

            for i in range(len(data['text'])):
                if int(data['conf'][i]) >= min_confidence and data['text'][i].strip():
                    filtered_data['text'].append(data['text'][i])
                    filtered_data['left'].append(data['left'][i])
                    filtered_data['top'].append(data['top'][i])
                    filtered_data['width'].append(data['width'][i])
                    filtered_data['height'].append(data['height'][i])
                    filtered_data['conf'].append(data['conf'][i])

            logger.info(f"OCR识别完成，找到 {len(filtered_data['text'])} 个文本块")
            return filtered_data

        except Exception as e:
            logger.error(f"OCR带位置信息识别失败: {e}")
            return None

    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        图像预处理以提高OCR准确率

        Args:
            image: 原始PIL Image对象

        Returns:
            预处理后的PIL Image对象
        """
        try:
            # 转换为灰度图
            gray_image = image.convert('L')

            # 应用配置的预处理选项
            preprocess_config = self.config.get("preprocess", {})

            # 对比度增强
            if preprocess_config.get("enhance_contrast", True):
                contrast_factor = preprocess_config.get("contrast_factor", 1.5)
                enhancer = ImageEnhance.Contrast(gray_image)
                gray_image = enhancer.enhance(contrast_factor)

            # 锐化
            if preprocess_config.get("sharpen", True):
                gray_image = gray_image.filter(ImageFilter.SHARPEN)

            # 二值化
            if preprocess_config.get("binarize", False):
                threshold = preprocess_config.get("binarize_threshold", 128)
                gray_image = gray_image.point(lambda x: 0 if x < threshold else 255, '1')

            # 调整大小（如果需要）
            resize_factor = preprocess_config.get("resize_factor", 1.0)
            if resize_factor != 1.0:
                width, height = gray_image.size
                new_size = (int(width * resize_factor), int(height * resize_factor))
                gray_image = gray_image.resize(new_size, Image.Resampling.LANCZOS)

            return gray_image

        except Exception as e:
            logger.warning(f"图像预处理失败，使用原始图像: {e}")
            return image.convert('L')

    def detect_language(self, text: str) -> List[str]:
        """
        检测文本语言（简单实现）

        Args:
            text: 输入文本

        Returns:
            检测到的语言列表
        """
        languages = []

        # 检查是否包含中文字符
        if any('\u4e00' <= char <= '\u9fff' for char in text):
            languages.append("chinese")

        # 检查是否包含英文字符
        if any('a' <= char.lower() <= 'z' for char in text):
            languages.append("english")

        # 可以添加更多语言检测逻辑
        return languages if languages else ["unknown"]

    def set_language(self, language: str):
        """
        设置OCR语言

        Args:
            language: 语言代码，如 "chi_sim+eng"
        """
        self.language = language
        logger.info(f"OCR语言设置为: {language}")

    def get_available_languages(self) -> List[str]:
        """
        获取可用的OCR语言

        Returns:
            可用语言列表
        """
        try:
            # 这个方法可能需要解析tesseract的输出
            # 简单实现：返回常用语言
            return ["eng", "chi_sim", "chi_tra", "jpn", "kor", "fra", "deu", "spa"]
        except Exception as e:
            logger.error(f"获取可用语言失败: {e}")
            return ["eng"]