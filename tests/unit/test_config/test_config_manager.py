#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ConfigManager单元测试
"""

import pytest
import json
import tempfile
from pathlib import Path
from src.config.config_manager import ConfigManager


class TestConfigManager:
    """ConfigManager类的单元测试"""

    def test_init_with_default_config(self):
        """测试默认配置初始化"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"
            config_manager = ConfigManager(str(config_file))

            # 验证默认配置已加载
            assert config_manager.get("voice.enabled") is True
            assert config_manager.get("voice.rate") == 150
            assert config_manager.get("screen.ocr_enabled") is True
            assert config_manager.get("mode.default_mode") == "silent"
            assert config_manager.get("security.local_processing_only") is True

            # 验证配置文件已创建
            assert config_file.exists()

    def test_init_with_existing_config(self):
        """测试使用现有配置文件初始化"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            # 创建自定义配置文件
            custom_config = {
                "voice": {
                    "enabled": False,
                    "rate": 200,
                    "volume": 0.5
                },
                "screen": {
                    "ocr_enabled": False,
                    "analysis_interval": 5.0
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(custom_config, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))

            # 验证自定义配置已加载
            assert config_manager.get("voice.enabled") is False
            assert config_manager.get("voice.rate") == 200
            assert config_manager.get("voice.volume") == 0.5
            assert config_manager.get("screen.ocr_enabled") is False
            assert config_manager.get("screen.analysis_interval") == 5.0

            # 验证默认配置中的其他值仍然存在
            assert config_manager.get("mode.default_mode") == "silent"
            assert config_manager.get("security.local_processing_only") is True

    def test_get_config_value(self):
        """测试获取配置值"""
        config_manager = ConfigManager()

        # 测试点号分隔的键
        assert config_manager.get("voice.rate") == 150
        assert config_manager.get("screen.ocr_enabled") is True
        assert config_manager.get("mode.default_mode") == "silent"

        # 测试不存在的键返回默认值
        assert config_manager.get("nonexistent.key", "default") == "default"
        assert config_manager.get("voice.nonexistent", 42) == 42

        # 测试嵌套键访问
        voice_config = config_manager.get_section("voice")
        assert voice_config["enabled"] is True
        assert voice_config["rate"] == 150

    def test_set_config_value(self):
        """测试设置配置值"""
        config_manager = ConfigManager()

        # 设置简单值
        config_manager.set("voice.rate", 200)
        assert config_manager.get("voice.rate") == 200

        # 设置嵌套值
        config_manager.set("screen.analysis_interval", 3.0)
        assert config_manager.get("screen.analysis_interval") == 3.0

        # 设置新键值
        config_manager.set("new_section.new_key", "new_value")
        assert config_manager.get("new_section.new_key") == "new_value"

    def test_get_section(self):
        """测试获取配置节"""
        config_manager = ConfigManager()

        voice_section = config_manager.get_section("voice")
        assert isinstance(voice_section, dict)
        assert voice_section["enabled"] is True
        assert voice_section["rate"] == 150

        # 测试不存在的节
        empty_section = config_manager.get_section("nonexistent")
        assert empty_section == {}

    def test_update_section(self):
        """测试更新配置节"""
        config_manager = ConfigManager()

        updates = {
            "rate": 250,
            "new_setting": True
        }
        config_manager.update_section("voice", updates)

        assert config_manager.get("voice.rate") == 250
        assert config_manager.get("voice.new_setting") is True

        # 原有设置应保持不变
        assert config_manager.get("voice.enabled") is True

    def test_save_and_load_config(self):
        """测试保存和加载配置"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"
            config_manager = ConfigManager(str(config_file))

            # 修改配置
            config_manager.set("voice.rate", 300)
            config_manager.set("test.value", "test_data")

            # 保存配置
            config_manager.save_config()

            # 创建新的配置管理器并加载
            new_config_manager = ConfigManager(str(config_file))
            assert new_config_manager.get("voice.rate") == 300
            assert new_config_manager.get("test.value") == "test_data"

    def test_reset_to_default(self):
        """测试重置为默认配置"""
        config_manager = ConfigManager()

        # 修改配置
        original_rate = config_manager.get("voice.rate")
        config_manager.set("voice.rate", 999)
        config_manager.set("test.new_key", "test_value")

        # 重置为默认
        config_manager.reset_to_default()

        # 验证重置成功
        assert config_manager.get("voice.rate") == original_rate
        assert config_manager.get("test.new_key") is None

    def test_validate_config_valid(self):
        """测试验证有效配置"""
        config_manager = ConfigManager()
        assert config_manager.validate_config() is True

    def test_validate_config_invalid_voice_rate(self):
        """测试验证无效的语音速率配置"""
        config_manager = ConfigManager()
        config_manager.set("voice.rate", 500)  # 超出范围
        assert config_manager.validate_config() is False

    def test_validate_config_invalid_volume(self):
        """测试验证无效的音量配置"""
        config_manager = ConfigManager()
        config_manager.set("voice.volume", 1.5)  # 超出范围
        assert config_manager.validate_config() is False

    def test_validate_config_invalid_analysis_interval(self):
        """测试验证无效的分析间隔配置"""
        config_manager = ConfigManager()
        config_manager.set("screen.analysis_interval", -1.0)  # 负值
        assert config_manager.validate_config() is False

    def test_validate_config_invalid_mode(self):
        """测试验证无效的模式配置"""
        config_manager = ConfigManager()
        config_manager.set("mode.default_mode", "invalid_mode")
        assert config_manager.validate_config() is False

    def test_validate_config_invalid_sensitivity(self):
        """测试验证无效的灵敏度配置"""
        config_manager = ConfigManager()
        config_manager.set("mode.companion_sensitivity", "invalid_sensitivity")
        assert config_manager.validate_config() is False

    def test_validate_config_invalid_transparency(self):
        """测试验证无效的透明度配置"""
        config_manager = ConfigManager()
        config_manager.set("appearance.transparency", 1.5)  # 超出范围
        assert config_manager.validate_config() is False

    def test_backup_config(self):
        """测试备份配置"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"
            backup_file = Path(temp_dir) / "settings.backup.json"

            config_manager = ConfigManager(str(config_file))
            config_manager.set("test.backup", "backup_test")

            # 备份配置
            config_manager.backup_config(str(backup_file))
            assert backup_file.exists()

            # 验证备份内容
            with open(backup_file, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            assert backup_data["test"]["backup"] == "backup_test"

    def test_restore_from_backup(self):
        """测试从备份恢复配置"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"
            backup_file = Path(temp_dir) / "settings.backup.json"

            # 创建原始配置
            config_manager = ConfigManager(str(config_file))
            config_manager.set("original.key", "original_value")
            config_manager.save_config()

            # 创建备份
            config_manager.backup_config(str(backup_file))

            # 修改配置
            config_manager.set("modified.key", "modified_value")
            config_manager.save_config()

            # 从备份恢复
            config_manager.restore_from_backup(str(backup_file))

            # 验证恢复成功
            assert config_manager.get("original.key") == "original_value"
            assert config_manager.get("modified.key") is None

    def test_merge_configs(self):
        """测试配置合并逻辑"""
        config_manager = ConfigManager()

        default = {"a": 1, "b": {"c": 2, "d": 3}}
        loaded = {"b": {"c": 4}, "e": 5}

        merged = config_manager._merge_configs(default, loaded)
        expected = {"a": 1, "b": {"c": 4, "d": 3}, "e": 5}
        assert merged == expected

    def test_get_all_config(self):
        """测试获取所有配置"""
        config_manager = ConfigManager()
        all_config = config_manager.get_all_config()

        assert isinstance(all_config, dict)
        assert "voice" in all_config
        assert "screen" in all_config
        assert "mode" in all_config
        assert "security" in all_config

    def test_config_file_not_exists(self):
        """测试配置文件不存在的情况"""
        with tempfile.TemporaryDirectory() as temp_dir:
            non_existent_file = Path(temp_dir) / "nonexistent.json"
            config_manager = ConfigManager(str(non_existent_file))

            # 应该使用默认配置并创建文件
            assert config_manager.get("voice.enabled") is True
            assert non_existent_file.exists()

    def test_config_file_invalid_json(self, caplog):
        """测试配置文件包含无效JSON的情况"""
        with tempfile.TemporaryDirectory() as temp_dir:
            invalid_config_file = Path(temp_dir) / "invalid.json"

            # 创建无效的JSON文件
            with open(invalid_config_file, 'w', encoding='utf-8') as f:
                f.write("invalid json content")

            config_manager = ConfigManager(str(invalid_config_file))

            # 应该回退到默认配置
            assert config_manager.get("voice.enabled") is True
            assert "加载配置失败" in caplog.text