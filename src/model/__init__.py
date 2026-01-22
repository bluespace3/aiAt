#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模型模块 - 提供多种大语言模型接口实现

支持的模型类型：
- MockModel: 调试用的模拟模型
- NVIDIAModel: NVIDIA NIM API 集成（支持聊天和流式输出）
- VisionModel: 视觉理解模型（多模态屏幕分析）
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .model_interface import ModelInterface

from .model_interface import ModelInterface
from .mock_model import MockModel
from .nvidia_model import NVIDIAModel, create_nvidia_model
from .vision_model import VisionModel, create_vision_model, VisionModelFactory
from .model_factory import ModelFactory, create_model

__all__ = [
    # 接口
    "ModelInterface",
    # 模型实现
    "MockModel",
    "NVIDIAModel",
    "VisionModel",
    # 工厂
    "ModelFactory",
    "VisionModelFactory",
    "create_model",
    # 便捷函数
    "create_nvidia_model",
    "create_vision_model",
]
