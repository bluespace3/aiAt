#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一的模型配置加载器
整合 ConfigManager 和 ModelConfigManager，提供统一的配置接口
"""

import os
import logging
from typing import Dict, Any, Optional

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

        # 从 ConfigManager 读取配置
        if self._config_manager:
            config["model"] = self._config_manager.get("model.model")
            config["temperature"] = self._config_manager.get("model.temperature")
            config["max_tokens"] = self._config_manager.get("model.max_tokens")
            config["top_p"] = self._config_manager.get("model.top_p")
            config["api_key"] = self._config_manager.get("model.api_key")

        # 从 ModelConfigManager 读取配置（优先级更高）
        if self._model_config_manager:
            # 如果 ModelConfigManager 有 API key，使用它
            api_key = self._model_config_manager.get_api_key()
            if api_key:
                config["api_key"] = api_key
                config["base_url"] = self._model_config_manager.get_base_url()

            # 如果 ConfigManager 没有配置，使用 ModelConfigManager
            if not config.get("model"):
                config["model"] = self._model_config_manager.get_chat_model()

            if config.get("temperature") is None:
                params = self._model_config_manager.get_model_params()
                config["temperature"] = params.get("temperature")
                config["max_tokens"] = params.get("max_tokens")
                config["top_p"] = params.get("top_p")
                config["enable_stream"] = params.get("enable_stream")
                config["enable_thinking"] = params.get("enable_thinking")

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
                if hasattr(self._config_manager, 'reload'):
                    self._config_manager.reload()
                elif hasattr(self._config_manager, '_load_config'):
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


# 全局配置加载器实例
model_config_loader = ModelConfigLoader()
