#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试 - 配置变更测试
"""

import pytest
import tempfile
import json
from pathlib import Path
from unittest.mock import Mock, patch

# 导入被测试的模块
from src.config.config_manager import ConfigManager
from src.voice.voice_manager import VoiceManager
from src.screen.screen_manager import ScreenManager
from src.model.mock_model import MockModel


class TestConfigurationChanges:
    """测试配置变更对各模块的影响"""

    def test_voice_config_changes(self):
        """测试语音配置变更"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            # 初始配置
            initial_config = {
                "voice": {
                    "enabled": True,
                    "rate": 150,
                    "volume": 0.5,
                    "language": "zh-CN"
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(initial_config, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            voice_config = config_manager.get_section("voice")
            voice_manager = VoiceManager(voice_config)

            # 验证初始配置
            assert voice_manager.tts.rate == 150
            assert voice_manager.tts.volume == 0.5
            assert voice_manager.asr.language == "zh-CN"

            # 修改配置
            config_manager.set("voice.rate", 200)
            config_manager.set("voice.volume", 0.8)
            config_manager.set("voice.language", "en-US")

            # 重新初始化语音管理器以应用新配置
            new_voice_config = config_manager.get_section("voice")
            new_voice_manager = VoiceManager(new_voice_config)

            # 验证新配置生效
            assert new_voice_manager.tts.rate == 200
            assert new_voice_manager.tts.volume == 0.8
            assert new_voice_manager.asr.language == "en-US"

    def test_screen_config_changes(self):
        """测试屏幕配置变更"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            initial_config = {
                "screen": {
                    "ocr_enabled": True,
                    "analysis_interval": 2.0,
                    "ocr": {
                        "language": "chi_sim+eng",
                        "psm_mode": 3
                    }
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(initial_config, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            screen_config = config_manager.get_section("screen")
            screen_manager = ScreenManager(screen_config)

            # 验证初始配置
            assert screen_manager.ocr.language == "chi_sim+eng"
            assert screen_manager.ocr.psm_mode == 3
            assert screen_manager.monitoring_config["interval"] == 2.0

            # 修改配置
            config_manager.set("screen.ocr.language", "eng")
            config_manager.set("screen.ocr.psm_mode", 6)
            config_manager.set("screen.analysis_interval", 5.0)

            # 重新初始化屏幕管理器
            new_screen_config = config_manager.get_section("screen")
            new_screen_manager = ScreenManager(new_screen_config)

            # 验证新配置生效
            assert new_screen_manager.ocr.language == "eng"
            assert new_screen_manager.ocr.psm_mode == 6
            assert new_screen_manager.monitoring_config["interval"] == 5.0

    def test_mode_config_changes(self):
        """测试模式配置变更"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            # 初始配置为静默模式
            initial_config = {
                "mode": {
                    "default_mode": "silent"
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(initial_config, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            assert config_manager.get("mode.default_mode") == "silent"

            # 切换到陪伴模式
            config_manager.set("mode.default_mode", "companion")
            assert config_manager.get("mode.default_mode") == "companion"

            # 保存配置
            config_manager.save_config()

            # 重新加载配置验证持久化
            new_config_manager = ConfigManager(str(config_file))
            assert new_config_manager.get("mode.default_mode") == "companion"

    def test_security_config_changes(self):
        """测试安全配置变更"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            initial_config = {
                "security": {
                    "local_processing_only": True,
                    "enable_sensitive_filtering": True,
                    "sensitive_patterns": {
                        "password": r"(?i)(密码|password)[\s:：]*[^\s]+"
                    }
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(initial_config, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            security_config = config_manager.get_section("security")

            # 初始化安全管理器
            from src.security.security_manager import SecurityManager
            security_manager = SecurityManager(security_config)

            # 验证初始配置
            assert security_manager.is_local_processing_only() is True
            assert security_manager.data_filter.is_enabled() is True

            # 禁用敏感信息过滤
            config_manager.set("security.data_filter", {"enabled": False})
            new_security_config = config_manager.get_section("security")
            new_security_manager = SecurityManager(new_security_config)

            # 验证新配置生效
            assert new_security_manager.data_filter.is_enabled() is False

            # 测试文本过滤（应该不进行过滤）
            test_text = "我的密码是123456"
            filtered_text = new_security_manager.filter_text(test_text)
            assert filtered_text == test_text  # 未过滤

    def test_performance_config_changes(self):
        """测试性能监控配置变更"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            initial_config = {
                "performance": {
                    "interval": 5.0,
                    "cpu_threshold": 80.0,
                    "memory_threshold": 80.0,
                    "enable_alerts": True
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(initial_config, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            performance_config = config_manager.get_section("performance")

            # 初始化性能监控器
            performance_monitor = PerformanceMonitor(performance_config)

            # 验证初始配置
            assert performance_monitor.monitoring_config["interval"] == 5.0
            assert performance_monitor.monitoring_config["cpu_threshold"] == 80.0
            assert performance_monitor.monitoring_config["enable_alerts"] is True

            # 修改配置
            config_manager.set("performance.interval", 10.0)
            config_manager.set("performance.cpu_threshold", 90.0)
            config_manager.set("performance.enable_alerts", False)

            # 重新初始化性能监控器
            new_performance_config = config_manager.get_section("performance")
            new_performance_monitor = PerformanceMonitor(new_performance_config)

            # 验证新配置生效
            assert new_performance_monitor.monitoring_config["interval"] == 10.0
            assert new_performance_monitor.monitoring_config["cpu_threshold"] == 90.0
            assert new_performance_monitor.monitoring_config["enable_alerts"] is False

    def test_config_validation_on_changes(self):
        """测试配置变更时的验证"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_manager = ConfigManager(str(config_file))

            # 测试无效的语音速率
            config_manager.set("voice.rate", 500)  # 超出范围
            assert config_manager.validate_config() is False

            # 修复为有效值
            config_manager.set("voice.rate", 200)
            assert config_manager.validate_config() is True

            # 测试无效的音量
            config_manager.set("voice.volume", 1.5)  # 超出范围
            assert config_manager.validate_config() is False

            # 修复为有效值
            config_manager.set("voice.volume", 0.8)
            assert config_manager.validate_config() is True

            # 测试无效的分析间隔
            config_manager.set("screen.analysis_interval", -1.0)  # 负值
            assert config_manager.validate_config() is False

            # 修复为有效值
            config_manager.set("screen.analysis_interval", 3.0)
            assert config_manager.validate_config() is True