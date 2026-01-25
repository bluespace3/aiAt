#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理器 - 管理应用配置
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

from .defaults import (
    AppearanceDefaults,
    ModeDefaults,
    ModelDefaults,
    ScreenDefaults,
    SecurityDefaults,
    VoiceDefaults,
    WindowDefaults,
)

logger = logging.getLogger(__name__)


class ConfigManager:
    """配置管理器类"""

    def __init__(self, config_file: str = None):
        self.config_file = config_file or str(Path(__file__).parent / "settings.json")
        self.config = {}
        self.default_config = self._get_default_config()
        self.load_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置 - 使用配置常量"""
        return {
            "voice": {
                "enabled": True,
                "rate": VoiceDefaults.DEFAULT_VOICE_RATE,
                "volume": VoiceDefaults.DEFAULT_VOLUME,
                "voice_id": 0,
                "language": VoiceDefaults.DEFAULT_LANGUAGE,
                "energy_threshold": VoiceDefaults.DEFAULT_ENERGY_THRESHOLD,
                "auto_tts_enabled": VoiceDefaults.DEFAULT_AUTO_TTS_ENABLED,
            },
            "screen": {
                "ocr_enabled": True,
                "auto_analyze": True,
                "analysis_interval": ScreenDefaults.DEFAULT_ANALYSIS_INTERVAL,
                "language": ScreenDefaults.DEFAULT_OCR_LANGUAGE,
                "psm_mode": ScreenDefaults.DEFAULT_PSM_MODE,
                "oem_mode": ScreenDefaults.DEFAULT_OEM_MODE,
                "preprocess": {
                    "enhance_contrast": True,
                    "contrast_factor": ScreenDefaults.DEFAULT_CONTRAST_FACTOR,
                    "sharpen": True,
                    "binarize": False,
                    "binarize_threshold": ScreenDefaults.BINARIZE_THRESHOLD,
                    "resize_factor": ScreenDefaults.DEFAULT_RESIZE_FACTOR,
                },
            },
            "mode": {
                "default_mode": ModeDefaults.DEFAULT_MODE,
                "companion_sensitivity": ModeDefaults.DEFAULT_SENSITIVITY,
                "wake_words": ModeDefaults.WAKE_WORDS,
                "text_selection": True,
                "double_click": True,
            },
            "appearance": {
                "transparency": WindowDefaults.DEFAULT_TRANSPARENCY,
                "always_on_top": AppearanceDefaults.DEFAULT_ALWAYS_ON_TOP,
                "show_tray_icon": AppearanceDefaults.DEFAULT_SHOW_TRAY_ICON,
            },
            "security": {
                "local_processing_only": SecurityDefaults.LOCAL_PROCESSING_ONLY,
                "log_sensitive_data": SecurityDefaults.LOG_SENSITIVE_DATA,
                "auto_cleanup": SecurityDefaults.AUTO_CLEANUP,
                "data_filter": {
                    "enabled": True,
                    "replacement_char": SecurityDefaults.DEFAULT_REPLACEMENT_CHAR,
                    "replacement_strategy": SecurityDefaults.DEFAULT_REPLACEMENT_STRATEGY,
                },
                "permissions": {
                    "microphone": SecurityDefaults.MICROPHONE_PERMISSION,
                    "screen_capture": SecurityDefaults.SCREEN_CAPTURE_PERMISSION,
                    "keyboard_monitoring": SecurityDefaults.KEYBOARD_MONITORING_PERMISSION,
                    "mouse_monitoring": SecurityDefaults.MOUSE_MONITORING_PERMISSION,
                    "file_access": SecurityDefaults.FILE_ACCESS_PERMISSION,
                    "network_access": SecurityDefaults.NETWORK_ACCESS_PERMISSION,
                },
            },
            "model": {
                "type": ModelDefaults.DEFAULT_MODEL,
                "text_model": ModelDefaults.TEXT_MODEL_NAME,
                "vision_model": ModelDefaults.VISION_MODEL_NAME,
            },
        }

    def load_config(self):
        """加载配置文件"""
        try:
            if Path(self.config_file).exists():
                with open(self.config_file, "r", encoding="utf-8") as f:
                    loaded_config = json.load(f)
                    # 合并默认配置和加载的配置
                    self.config = self._merge_configs(self.default_config, loaded_config)
                logger.info(f"配置已从 {self.config_file} 加载")
            else:
                self.config = self.default_config.copy()
                self.save_config()
                logger.info("使用默认配置")

        except Exception as e:
            logger.error(f"加载配置失败: {e}")
            self.config = self.default_config.copy()

    def save_config(self):
        """保存配置到文件"""
        try:
            # 确保配置目录存在
            Path(self.config_file).parent.mkdir(parents=True, exist_ok=True)

            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            logger.info(f"配置已保存到 {self.config_file}")

        except Exception as e:
            logger.error(f"保存配置失败: {e}")

    def _merge_configs(self, default: Dict, loaded: Dict) -> Dict:
        """合并默认配置和加载的配置"""
        merged = default.copy()
        for key, value in loaded.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_configs(merged[key], value)
            else:
                merged[key] = value
        return merged

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值

        Args:
            key: 配置键，支持点号分隔（如 "voice.rate"）
            default: 默认值

        Returns:
            配置值或默认值
        """
        keys = key.split(".")
        value = self.config

        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def set(self, key: str, value: Any):
        """
        设置配置值

        Args:
            key: 配置键，支持点号分隔（如 "voice.rate"）
            value: 配置值
        """
        keys = key.split(".")
        config = self.config

        try:
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            config[keys[-1]] = value
            logger.info(f"配置已更新: {key} = {value}")

        except Exception as e:
            logger.error(f"设置配置失败: {e}")

    def get_section(self, section: str) -> Dict[str, Any]:
        """
        获取配置节

        Args:
            section: 配置节名称

        Returns:
            配置节字典
        """
        return self.config.get(section, {}).copy()

    def update_section(self, section: str, updates: Dict[str, Any]):
        """
        更新配置节

        Args:
            section: 配置节名称
            updates: 更新的配置项
        """
        if section not in self.config:
            self.config[section] = {}
        self.config[section].update(updates)
        logger.info(f"配置节已更新: {section}")

    def reset_to_default(self):
        """重置为默认配置"""
        self.config = self.default_config.copy()
        self.save_config()
        logger.info("配置已重置为默认值")

    def get_all_config(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self.config.copy()

    def validate_config(self) -> bool:
        """
        验证配置有效性

        Returns:
            配置是否有效
        """
        try:
            # 验证语音配置
            voice_config = self.get_section("voice")
            assert (
                isinstance(voice_config.get("rate", 0), int)
                and 50 <= voice_config.get("rate", 0) <= 300
            )
            assert (
                isinstance(voice_config.get("volume", 0.0), (int, float))
                and 0.0 <= voice_config.get("volume", 0.0) <= 1.0
            )
            assert isinstance(voice_config.get("auto_tts_enabled", True), bool)

            # 验证屏幕配置
            screen_config = self.get_section("screen")
            assert (
                isinstance(screen_config.get("analysis_interval", 0.0), (int, float))
                and screen_config.get("analysis_interval", 0.0) > 0
            )

            # 验证模式配置
            mode_config = self.get_section("mode")
            assert mode_config.get("default_mode") in ["silent", "companion"]
            assert mode_config.get("companion_sensitivity") in ["low", "medium", "high"]

            # 验证外观配置
            appearance_config = self.get_section("appearance")
            assert (
                isinstance(appearance_config.get("transparency", 0.0), (int, float))
                and 0.1 <= appearance_config.get("transparency", 0.0) <= 1.0
            )

            # 验证模型配置
            model_config = self.get_section("model")
            if model_config.get("type") == "nvidia":
                text_model = model_config.get("text_model", "")
                vision_model = model_config.get("vision_model", "")
                if not text_model:
                    logger.warning("NVIDIA 模型未设置 text_model")
                if not vision_model:
                    logger.warning("NVIDIA 模型未设置 vision_model")

            logger.info("配置验证通过")
            return True

        except Exception as e:
            logger.error(f"配置验证失败: {e}")
            return False

    def backup_config(self, backup_file: str = None):
        """
        备份配置

        Args:
            backup_file: 备份文件路径
        """
        if backup_file is None:
            backup_file = str(Path(self.config_file).with_suffix(".backup.json"))

        try:
            with open(backup_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            logger.info(f"配置已备份到 {backup_file}")

        except Exception as e:
            logger.error(f"备份配置失败: {e}")

    def restore_from_backup(self, backup_file: str = None):
        """
        从备份恢复配置

        Args:
            backup_file: 备份文件路径
        """
        if backup_file is None:
            backup_file = str(Path(self.config_file).with_suffix(".backup.json"))

        try:
            if Path(backup_file).exists():
                with open(backup_file, "r", encoding="utf-8") as f:
                    self.config = json.load(f)
                self.save_config()
                logger.info(f"配置已从 {backup_file} 恢复")
            else:
                logger.warning(f"备份文件不存在: {backup_file}")

        except Exception as e:
            logger.error(f"恢复配置失败: {e}")
