#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大模型接口 - 抽象接口定义
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List


class ModelInterface(ABC):
    """大模型接口抽象类"""

    @abstractmethod
    def generate_response(self, prompt: str, context: Dict[str, Any] = None) -> str:
        """
        生成响应

        Args:
            prompt: 输入提示
            context: 上下文信息

        Returns:
            生成的响应文本
        """
        pass

    @abstractmethod
    def analyze_screen_content(self, text: str, ui_elements: List[str] = None) -> Dict[str, Any]:
        """
        分析屏幕内容

        Args:
            text: OCR识别的文本
            ui_elements: UI元素列表

        Returns:
            分析结果字典
        """
        pass

    @abstractmethod
    def get_context_history(self) -> List[Dict[str, str]]:
        """
        获取上下文历史

        Returns:
            对话历史列表
        """
        pass

    @abstractmethod
    def clear_context(self):
        """清空上下文"""
        pass
