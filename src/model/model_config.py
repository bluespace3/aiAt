#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NVIDIA 模型配置管理器 - 支持热插拔模型配置
"""

import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class ModelConfigManager:
    """模型配置管理器，支持从 .env 文件动态加载配置"""

    def __init__(self, env_file: str = None):
        """
        初始化配置管理器

        Args:
            env_file: .env 文件路径，如果为 None 则自动查找
        """
        self.env_file = env_file or self._find_env_file()
        self._config_cache = {}
        self._load_config()

    def _find_env_file(self) -> str:
        """查找 .env 文件位置"""
        # 尝试不同位置的 .env 文件
        possible_paths = [
            os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"),
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"),
            ".env",
        ]

        for path in possible_paths:
            if os.path.exists(path):
                return os.path.abspath(path)

        logger.warning("未找到 .env 文件，使用默认配置")
        return ""

    def _load_config(self):
        """从 .env 文件加载配置"""
        self._config_cache.clear()

        if not self.env_file or not os.path.exists(self.env_file):
            logger.warning("配置文件不存在，使用默认值")
            self._set_defaults()
            return

        try:
            with open(self.env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        if "=" in line:
                            key, value = line.split("=", 1)
                            key = key.strip()
                            value = value.strip()

                            # 处理布尔值
                            if value.lower() in ("true", "false"):
                                value = value.lower() == "true"
                            # 处理数字
                            elif value.replace(".", "").replace("-", "").isdigit():
                                if "." in value:
                                    value = float(value)
                                else:
                                    value = int(value)

                            self._config_cache[key] = value

            logger.info(f"从 {self.env_file} 加载了 {len(self._config_cache)} 个配置项")

        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            self._set_defaults()

    def _set_defaults(self):
        """设置默认配置"""
        defaults = {
            "NVIDIA_API_KEY": "",
            "NVIDIA_API_BASE_URL": "https://integrate.api.nvidia.com/v1",
            "TEXT_MODEL_NAME": "z-ai/glm4.7",
            "VISION_MODEL_NAME": "moonshotai/kimi-k2-instruct",
            "MODEL_TEMPERATURE": 0.7,
            "MODEL_MAX_TOKENS": 2048,
            "MODEL_TOP_P": 0.9,
            "MODEL_ENABLE_STREAM": True,
            "MODEL_ENABLE_THINKING": True,
        }
        self._config_cache.update(defaults)

    def reload_config(self):
        """重新加载配置（热插拔支持）"""
        logger.info("重新加载模型配置...")
        self._load_config()
        logger.info("模型配置已更新")

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        return self._config_cache.get(key, default)

    def get_chat_model(self) -> str:
        """获取聊天模型名称（TEXT_MODEL_NAME）"""
        return self.get("TEXT_MODEL_NAME", "z-ai/glm4.7")

    def get_vision_model(self) -> str:
        """获取视觉模型名称（VISION_MODEL_NAME）"""
        return self.get("VISION_MODEL_NAME", "moonshotai/kimi-k2-instruct")

    def get_available_models(self) -> List[str]:
        """获取可用模型列表"""
        available = self.get("AVAILABLE_MODELS", "")
        if isinstance(available, str):
            return [model.strip() for model in available.split(",") if model.strip()]
        return []

    def get_model_params(self) -> Dict[str, Any]:
        """获取模型参数"""
        return {
            "temperature": self.get("MODEL_TEMPERATURE", 0.7),
            "max_tokens": self.get("MODEL_MAX_TOKENS", 2048),
            "top_p": self.get("MODEL_TOP_P", 0.9),
            "enable_stream": self.get("MODEL_ENABLE_STREAM", True),
            "enable_thinking": self.get("MODEL_ENABLE_THINKING", True),
        }

    def get_api_key(self) -> str:
        """获取 API Key"""
        return self.get("NVIDIA_API_KEY", "")

    def get_base_url(self) -> str:
        """获取 API 基础 URL"""
        return self.get("NVIDIA_API_BASE_URL", "https://integrate.api.nvidia.com/v1")


# 全局配置管理器实例
model_config_manager = ModelConfigManager()
