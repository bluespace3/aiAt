#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模型工厂 - 统一创建和管理不同的 AI 模型实例

支持多种模型类型：Mock、Ollama、NVIDIA、OpenAI、Anthropic
"""

import logging
from typing import Dict, Any, Optional

from .model_interface import ModelInterface
from .mock_model import MockModel
from .nvidia_model import NVIDIAModel, create_nvidia_model
from .model_config import model_config_manager
from ..config.defaults import ModelDefaults
from ..exceptions import (
    ModelLoadError,
    InitializationError
)

logger = logging.getLogger(__name__)


class ModelFactory:
    """模型工厂类 - 统一管理模型实例的创建"""

    # 支持的模型类型映射
    MODEL_CREATORS = {
        ModelDefaults.ModelType.MOCK.value: lambda config: MockModel(),
        ModelDefaults.ModelType.NVIDIA.value: create_nvidia_model,
        # TODO: 添加更多模型类型
        # ModelDefaults.ModelType.OLLAMA.value: lambda config: create_ollama_model(config),
        # ModelDefaults.ModelType.OPENAI.value: lambda config: create_openai_model(config),
        # ModelDefaults.ModelType.ANTHROPIC.value: lambda config: create_anthropic_model(config),
    }

    # 缓存已创建的模型实例
    _model_cache: Dict[str, ModelInterface] = {}

    @classmethod
    def create_model(
        cls,
        model_type: str = None,
        config: Dict[str, Any] = None,
        force_reload: bool = False
    ) -> ModelInterface:
        """
        创建模型实例

        Args:
            model_type: 模型类型（mock/nvidia/ollama/openai/anthropic）
            config: 模型配置参数
            force_reload: 是否强制重新加载（忽略缓存）

        Returns:
            模型实例

        Raises:
            InitializationError: 模型初始化失败
            ModelLoadError: 模型加载失败
        """
        model_type = model_type or ModelDefaults.DEFAULT_MODEL
        config = config or {}

        # 检查缓存
        cache_key = cls._get_cache_key(model_type, config)
        if not force_reload and cache_key in cls._model_cache:
            logger.info(f"从缓存加载模型: {model_type}")
            return cls._model_cache[cache_key]

        # 创建新实例
        try:
            creator = cls.MODEL_CREATORS.get(model_type)
            if creator is None:
                raise InitializationError(
                    "ModelFactory",
                    f"不支持的模型类型: {model_type}。"
                    f"支持的类型: {list(cls.MODEL_CREATORS.keys())}"
                )

            logger.info(f"创建模型实例: {model_type}")
            model_instance = creator(config)

            # 缓存模型实例
            if not force_reload:
                cls._model_cache[cache_key] = model_instance

            return model_instance

        except InitializationError:
            raise
        except Exception as e:
            logger.error(f"创建模型失败: {e}")
            raise ModelLoadError(model_type, str(e))

    @classmethod
    def _get_cache_key(cls, model_type: str, config: Dict[str, Any]) -> str:
        """生成缓存键"""
        # 简单的缓存键生成逻辑
        key_parts = [model_type]

        # 添加配置中的关键字段
        for field in ["model", "base_url", "host"]:
            if field in config:
                key_parts.append(f"{field}={config[field]}")

        return "|".join(key_parts)

    @classmethod
    def create_nvidia_model(
        cls,
        api_key: str = None,
        model: str = None,
        **kwargs
    ) -> NVIDIAModel:
        """
        便捷方法：通过工厂创建 NVIDIA 模型

        Args:
            api_key: NVIDIA API 密钥
            model: 模型名称
            **kwargs: 其他配置参数

        Returns:
            NVIDIAModel 实例
        """
        config = {"api_key": api_key, "model": model, **kwargs}
        return cls.create_model(ModelDefaults.ModelType.NVIDIA.value, config)

    @classmethod
    def create_mock_model(cls) -> MockModel:
        """
        便捷方法：创建 Mock 模型

        Returns:
            MockModel 实例
        """
        return cls.create_model(ModelDefaults.ModelType.MOCK.value)

    @classmethod
    def clear_cache(cls):
        """清空模型缓存"""
        cls._model_cache.clear()
        logger.info("模型缓存已清空")

    @classmethod
    def get_cached_models(cls) -> Dict[str, str]:
        """
        获取缓存的模型信息

        Returns:
            缓存键到模型类型的映射
        """
        result = {}
        for cache_key, model in cls._model_cache.items():
            model_type = cache_key.split("|")[0]
            result[cache_key] = model_type
        return result

    @classmethod
    def remove_from_cache(cls, model_type: str = None, config: Dict[str, Any] = None):
        """
        从缓存中移除模型

        Args:
            model_type: 模型类型（可选，为空则清空所有）
            config: 模型配置（可选）
        """
        if model_type is None:
            cls.clear_cache()
            return

        if config is None:
            # 移除指定类型的所有缓存
            keys_to_remove = [
                key for key in cls._model_cache.keys()
                if key.startswith(model_type + "|")
            ]
            for key in keys_to_remove:
                del cls._model_cache[key]
            logger.info(f"已从缓存移除所有 {model_type} 模型")
        else:
            # 移除特定配置的缓存
            cache_key = cls._get_cache_key(model_type, config)
            if cache_key in cls._model_cache:
                del cls._model_cache[cache_key]
                logger.info(f"已从缓存移除模型: {cache_key}")

    @classmethod
    def reload_nvidia_model(cls, **kwargs) -> NVIDIAModel:
        """
        热插拔重新加载 NVIDIA 模型（支持动态切换模型和参数）

        Args:
            **kwargs: 可选的模型参数覆盖

        Returns:
            新的 NVIDIAModel 实例
        """
        # 重新加载配置
        model_config_manager.reload_config()

        # 构建新配置
        new_config = {}

        # 优先从 ConfigManager 获取 text_model 配置
        if 'model' not in kwargs:
            try:
                from ..config.config_manager import ConfigManager
                config_mgr = ConfigManager()
                new_config['model'] = config_mgr.get("model.text_model", model_config_manager.get_chat_model())
            except Exception:
                new_config['model'] = model_config_manager.get_chat_model()

        if 'api_key' not in kwargs:
            new_config['api_key'] = model_config_manager.get_api_key()

        # 添加其他参数
        model_params = model_config_manager.get_model_params()
        for param, value in model_params.items():
            if param not in kwargs:
                new_config[param] = value

        # 合并用户提供的参数
        new_config.update(kwargs)

        # 清除旧的 NVIDIA 模型缓存
        cls.remove_from_cache(ModelDefaults.ModelType.NVIDIA.value)

        # 创建新模型
        return cls.create_nvidia_model(**new_config)


# ==================== 导出为顶层函数 ====================
def create_model(
    model_type: str = None,
    config: Dict[str, Any] = None
) -> ModelInterface:
    """
    创建模型实例（顶层便捷函数）

    Args:
        model_type: 模型类型（默认使用配置常量）
        config: 模型配置参数

    Returns:
        模型实例

    Examples:
        >>> # 使用 Mock 模型
        >>> model = create_model("mock")

        >>> # 使用 NVIDIA 模型（使用默认配置）
        >>> model = create_model("nvidia")

        >>> # 使用 NVIDIA 模型（自定义配置）
        >>> model = create_model("nvidia", {
        ...     "api_key": "your-api-key",
        ...     "model": "deepseek-ai/deepseek-v3.2"
        ... })
    """
    return ModelFactory.create_model(model_type, config)


def create_nvidia_model(
    api_key: str = None,
    model: str = None,
    **kwargs
) -> NVIDIAModel:
    """
    创建 NVIDIA 模型（顶层便捷函数）

    Args:
        api_key: NVIDIA API 密钥
        model: 模型名称
        **kwargs: 其他配置参数

    Returns:
        NVIDIAModel 实例

    Examples:
        >>> # 使用默认配置
        >>> model = create_nvidia_model()

        >>> # 自定义模型
        >>> model = create_nvidia_model(
        ...     model="deepseek-ai/deepseek-v3.2",
        ...     temperature=0.5
        ... )
    """
    return ModelFactory.create_nvidia_model(api_key, model, **kwargs)


def get_available_model_types() -> list:
    """获取可用的模型类型列表"""
    return list(ModelFactory.MODEL_CREATORS.keys())
