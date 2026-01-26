#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一的模型配置加载器
整合 ConfigManager 和 ModelConfigManager，提供统一的配置接口
"""

import logging
import os
from typing import Any, Dict, Optional

from ..config.defaults import ModelDefaults

logger = logging.getLogger(__name__)


class ModelConfigLoader:
    """统一的模型配置加载器"""

    _instance = None
    _config_manager = None
    _model_config_manager = None

    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化配置加载器"""
        if self._config_manager is None:
            self._init_managers()

    def _init_managers(self):
        """初始化配置管理器"""
        try:
            from ..config.config_manager import ConfigManager

            self._config_manager = ConfigManager()
            logger.info("ConfigManager 初始化成功")
        except Exception as e:
            logger.warning(f"ConfigManager 初始化失败: {e}")
            self._config_manager = None

        try:
            from .model_config import model_config_manager

            self._model_config_manager = model_config_manager
            logger.info("ModelConfigManager 初始化成功")
        except Exception as e:
            logger.warning(f"ModelConfigManager 初始化失败: {e}")
            self._model_config_manager = None

    def get_model_type(self) -> str:
        """获取模型类型"""
        # 优先从 ConfigManager 读取
        if self._config_manager:
            return self._config_manager.get("model.type", "mock")

        # 从 ModelConfigManager 推断
        if self._model_config_manager:
            api_key = self._model_config_manager.get_api_key()
            if api_key:
                return "nvidia"

        return "mock"

    def get_model_config(self, model_type: str = None) -> Dict[str, Any]:
        """
        获取完整的模型配置

        Args:
            model_type: 模型类型，如果为 None 则自动获取

        Returns:
            模型配置字典
        """
        if model_type is None:
            model_type = self.get_model_type()

        config = {}

        # 从 ModelConfigManager 读取配置（优先级更高）
        if self._model_config_manager:
            # API key 和 base_url 优先从 ModelConfigManager 获取
            api_key = self._model_config_manager.get_api_key()
            if api_key:
                config["api_key"] = api_key
                config["base_url"] = self._model_config_manager.get_base_url()

            # 模型名称优先从 ModelConfigManager 获取
            config["model"] = self._model_config_manager.get_chat_model()

            # 模型参数优先从 ModelConfigManager 获取
            params = self._model_config_manager.get_model_params()
            config["temperature"] = params.get("temperature")
            config["max_tokens"] = params.get("max_tokens")
            config["top_p"] = params.get("top_p")
            config["enable_stream"] = params.get("enable_stream")
            config["enable_thinking"] = params.get("enable_thinking")

        # 从 ConfigManager 读取配置（作为回退）
        if self._config_manager:
            # 只有当 ModelConfigManager 没有提供时才使用 ConfigManager 的值
            if config.get("model") is None:
                config["model"] = self._config_manager.get("model.text_model")
            if config.get("temperature") is None:
                config["temperature"] = self._config_manager.get("model.temperature")
            if config.get("max_tokens") is None:
                config["max_tokens"] = self._config_manager.get("model.max_tokens")
            if config.get("top_p") is None:
                config["top_p"] = self._config_manager.get("model.top_p")
            if config.get("api_key") is None:
                config["api_key"] = self._config_manager.get("model.api_key")

        # 过滤 None 值
        config = {k: v for k, v in config.items() if v is not None}

        return config

    def reload_config(self):
        """重新加载所有配置（热插拔）"""
        logger.info("重新加载模型配置...")

        if self._model_config_manager:
            try:
                self._model_config_manager.reload_config()
            except Exception as e:
                logger.error(f"重新加载 ModelConfigManager 失败: {e}")

        if self._config_manager:
            try:
                # ConfigManager 可能没有 reload 方法，尝试重新加载配置文件
                if hasattr(self._config_manager, "reload"):
                    self._config_manager.reload()
                elif hasattr(self._config_manager, "_load_config"):
                    self._config_manager._load_config()
            except Exception as e:
                logger.debug(f"ConfigManager 重载跳过: {e}")

        logger.info("模型配置已更新")

    def get_api_key(self) -> str:
        """获取 API Key（统一接口）"""
        config = self.get_model_config()
        return config.get("api_key", "")

    def get_base_url(self) -> str:
        """获取 API Base URL"""
        if self._model_config_manager:
            return self._model_config_manager.get_base_url()
        return "https://integrate.api.nvidia.com/v1"

    def get_vision_model_type(self) -> str:
        """获取视觉模型类型"""
        # 默认使用 nvidia（与文本模型相同）
        return "nvidia"

    def get_vision_model_config(self, model_type: str = None) -> Dict[str, Any]:
        """
        获取视觉模型配置

        Args:
            model_type: 模型类型，如果为 None 则自动获取

        Returns:
            视觉模型配置字典
        """
        if model_type is None:
            model_type = self.get_vision_model_type()

        config = {}

        # 从 ConfigManager 读取视觉模型配置
        if self._config_manager:
            config["model"] = self._config_manager.get(
                "model.vision_model", ModelDefaults.VISION_MODEL_NAME
            )
            config["temperature"] = self._config_manager.get(
                "model.temperature", ModelDefaults.TEMPERATURE
            )
            config["max_tokens"] = self._config_manager.get(
                "model.max_tokens", ModelDefaults.MAX_TOKENS
            )
            config["top_p"] = self._config_manager.get("model.top_p", ModelDefaults.TOP_P)

        # API key 和 base_url 从文本模型配置复用
        if self._model_config_manager:
            api_key = self._model_config_manager.get_api_key()
            if api_key:
                config["api_key"] = api_key
                config["base_url"] = self._model_config_manager.get_base_url()

        # 从 ConfigManager 读取 API key（作为回退）
        if self._config_manager:
            if config.get("api_key") is None:
                config["api_key"] = self._config_manager.get("model.api_key")

        # 过滤 None 值
        config = {k: v for k, v in config.items() if v is not None}

        return config

    def get_translation_target_lang(self) -> str:
        """获取翻译目标语言"""
        import os
        return os.getenv("TRANSLATION_TARGET_LANG", "zh")

    def get_translation_source_lang(self) -> str:
        """获取翻译源语言"""
        import os
        return os.getenv("TRANSLATION_SOURCE_LANG", "auto")


# 全局配置加载器实例
model_config_loader = ModelConfigLoader()
