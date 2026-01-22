#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试 - 应用生命周期测试
"""

import pytest
import tempfile
import json
from pathlib import Path
from unittest.mock import Mock, patch

# 导入被测试的模块
from src.config.config_manager import ConfigManager
from src.security.security_manager import SecurityManager
from src.model.mock_model import MockModel
from src.voice.voice_manager import VoiceManager
from src.screen.screen_manager import ScreenManager
from src.ui.pet_window import AIPetWindow
from src.utils.performance import PerformanceMonitor


class TestApplicationLifecycle:
    """测试应用生命周期"""

    def test_application_startup_sequence(self):
        """测试应用启动序列"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            # 创建基本配置
            config_data = {
                "voice": {"enabled": True},
                "screen": {"ocr_enabled": True},
                "mode": {"default_mode": "silent"},
                "security": {"local_processing_only": True}
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            # 模拟应用启动过程
            config_manager = ConfigManager(str(config_file))

            # 验证配置加载成功
            assert config_manager.get("voice.enabled") is True
            assert config_manager.get("screen.ocr_enabled") is True

            # 初始化安全管理器
            security_manager = SecurityManager(config_manager.get_section("security"))
            assert security_manager.can_run_basic_features() is True

            # 初始化模型
            model = MockModel()
            assert isinstance(model, MockModel)

            # 初始化UI窗口（简化版，不实际显示）
            with patch('tkinter.Tk'), patch('tkinter.Toplevel'):
                pet_window = AIPetWindow()
                assert hasattr(pet_window, 'root')

            # 初始化语音管理器
            voice_manager = VoiceManager(config_manager.get_section("voice"))
            assert hasattr(voice_manager, 'asr')
            assert hasattr(voice_manager, 'tts')

            # 初始化屏幕管理器
            screen_manager = ScreenManager(config_manager.get_section("screen"))
            assert hasattr(screen_manager, 'screenshot')
            assert hasattr(screen_manager, 'ocr')

            # 初始化性能监控器
            performance_monitor = PerformanceMonitor(config_manager.get_section("performance"))
            assert hasattr(performance_monitor, 'monitoring_config')

    def test_application_cleanup_sequence(self):
        """测试应用清理序列"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_data = {
                "voice": {"enabled": True},
                "screen": {"ocr_enabled": True}
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))

            # 初始化各组件
            model = MockModel()
            voice_manager = VoiceManager(config_manager.get_section("voice"))
            screen_manager = ScreenManager(config_manager.get_section("screen"))
            performance_monitor = PerformanceMonitor(config_manager.get_section("performance"))

            # 模拟清理过程
            # 1. 停止性能监控
            performance_monitor.stop_monitoring()
            assert performance_monitor.is_monitoring is False

            # 2. 停止语音交互
            voice_manager.cleanup()
            assert voice_manager.is_active is False

            # 3. 清理模型上下文
            model.clear_context()
            assert model.get_context_history() == []

            # 4. 保存配置（如果需要）
            config_manager.save_config()
            assert config_file.exists()

    @patch('src.ui.pet_window.AIPetWindow.run')
    def test_silent_mode_lifecycle(self, mock_pet_run):
        """测试静默模式生命周期"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_data = {
                "mode": {"default_mode": "silent"}
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            model = MockModel()

            # 模拟UI窗口
            with patch('tkinter.Tk'), patch('tkinter.Toplevel'):
                from src.ui.pet_window import AIPetWindow
                pet_window = AIPetWindow()

                # 激活静默模式
                from src.modes.silent_mode import SilentMode
                silent_mode = SilentMode(model, pet_window, config_manager.get_section("mode"))
                silent_mode.activate()

                # 验证激活方法被调用
                assert silent_mode.is_active is True

                # 模拟运行
                pet_window.run()

                # 验证窗口运行方法被调用
                mock_pet_run.assert_called_once()

    @patch('src.ui.pet_window.AIPetWindow.run')
    def test_companion_mode_lifecycle(self, mock_pet_run):
        """测试陪伴模式生命周期"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_data = {
                "mode": {"default_mode": "companion"}
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            model = MockModel()

            # 模拟UI窗口
            with patch('tkinter.Tk'), patch('tkinter.Toplevel'):
                from src.ui.pet_window import AIPetWindow
                pet_window = AIPetWindow()

                # 激活陪伴模式
                from src.modes.companion_mode import CompanionMode
                companion_mode = CompanionMode(model, pet_window, config_manager.get_section("mode"))
                companion_mode.activate()

                # 验证激活方法被调用
                assert companion_mode.is_active is True

                # 模拟运行
                pet_window.run()

                # 验证窗口运行方法被调用
                mock_pet_run.assert_called_once()

    def test_error_handling_during_startup(self):
        """测试启动过程中的错误处理"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            # 创建无效配置
            invalid_config = {
                "voice": {"rate": 500},  # 超出有效范围
                "screen": {"analysis_interval": -1.0}  # 负值
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(invalid_config, f, ensure_ascii=False, indent=2)

            # 初始化配置管理器
            config_manager = ConfigManager(str(config_file))

            # 验证配置验证失败
            assert config_manager.validate_config() is False

            # 验证重置为默认配置
            config_manager.reset_to_default()
            assert config_manager.validate_config() is True
            assert config_manager.get("voice.rate") == 150  # 默认值
            assert config_manager.get("screen.analysis_interval") == 2.0  # 默认值