#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试套件 - 综合测试所有模块交互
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
from src.utils.logger import LoggerManager
from src.utils.performance import PerformanceMonitor


class TestIntegrationSuite:
    """完整的集成测试套件"""

    def test_full_application_flow_silent_mode(self):
        """测试完整应用流程 - 静默模式"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # 创建配置文件
            config_file = Path(temp_dir) / "settings.json"
            log_file = Path(temp_dir) / "app.log"

            config_data = {
                "voice": {"enabled": True, "rate": 150, "volume": 0.5},
                "screen": {"ocr_enabled": True, "analysis_interval": 2.0},
                "mode": {"default_mode": "silent"},
                "security": {"local_processing_only": True, "enable_sensitive_filtering": True},
                "performance": {"interval": 5.0, "enable_alerts": False}
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            # 初始化日志管理器
            logger_manager = LoggerManager(str(log_file))
            logger = logger_manager.get_logger("integration_test")

            # 初始化配置管理器
            config_manager = ConfigManager(str(config_file))
            assert config_manager.validate_config() is True

            # 初始化安全与隐私管理器
            security_manager = SecurityManager(config_manager.get_section("security"))
            assert security_manager.can_run_basic_features() is True

            # 初始化性能监控器
            performance_monitor = PerformanceMonitor(config_manager.get_section("performance"))
            performance_monitor.start_monitoring(
                lambda metrics: logger_manager.log_performance_metrics(metrics)
            )

            # 初始化模型
            model = MockModel()

            # 初始化UI窗口（mock）
            with patch('tkinter.Tk'), patch('tkinter.Toplevel'):
                from src.ui.pet_window import AIPetWindow
                pet_window = AIPetWindow()

                # 初始化语音管理器
                voice_manager = VoiceManager(config_manager.get_section("voice"))

                # 初始化屏幕管理器
                screen_manager = ScreenManager(config_manager.get_section("screen"))

                # 激活静默模式
                from src.modes.silent_mode import SilentMode
                silent_mode = SilentMode(model, pet_window, config_manager.get_section("mode"))
                silent_mode.activate()
                assert silent_mode.is_active is True

                # 测试用户输入处理
                user_input = "你好，AI宠物小助手"
                filtered_input = security_manager.filter_text(user_input)
                response = model.generate_response(filtered_input)

                assert "你好" in response
                assert "AI宠物小助手" in response

                # 测试屏幕分析
                screen_text = "当前血量：100/100，得分：5000"
                analysis_result = model.analyze_screen_content(screen_text)
                assert analysis_result["scene_type"] == "game"
                assert "游戏界面" in analysis_result["suggested_action"]

                # 清理资源
                performance_monitor.stop_monitoring()
                voice_manager.cleanup()
                model.clear_context()

                # 验证日志文件存在
                assert log_file.exists()

    def test_full_application_flow_companion_mode(self):
        """测试完整应用流程 - 陪伴模式"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"
            log_file = Path(temp_dir) / "app.log"

            config_data = {
                "voice": {"enabled": True, "rate": 200, "volume": 0.8},
                "screen": {"ocr_enabled": True, "analysis_interval": 3.0},
                "mode": {"default_mode": "companion", "companion_sensitivity": "medium"},
                "security": {"local_processing_only": True, "enable_sensitive_filtering": True},
                "performance": {"interval": 3.0, "enable_alerts": True}
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            logger_manager = LoggerManager(str(log_file))
            config_manager = ConfigManager(str(config_file))
            security_manager = SecurityManager(config_manager.get_section("security"))
            performance_monitor = PerformanceMonitor(config_manager.get_section("performance"))
            model = MockModel()

            # 初始化UI窗口（mock）
            with patch('tkinter.Tk'), patch('tkinter.Toplevel'):
                from src.ui.pet_window import AIPetWindow
                pet_window = AIPetWindow()

                voice_manager = VoiceManager(config_manager.get_section("voice"))
                screen_manager = ScreenManager(config_manager.get_section("screen"))

                # 激活陪伴模式
                from src.modes.companion_mode import CompanionMode
                companion_mode = CompanionMode(model, pet_window, config_manager.get_section("mode"))
                companion_mode.activate()
                assert companion_mode.is_active is True

                # 测试多轮对话
                inputs = ["你好", "帮助", "我在玩游戏"]
                for user_input in inputs:
                    filtered_input = security_manager.filter_text(user_input)
                    response = model.generate_response(filtered_input)
                    assert isinstance(response, str)
                    assert len(response) > 0

                # 测试上下文历史
                history = model.get_context_history()
                assert len(history) == 6  # 3轮对话，每轮包含user和assistant

                # 清理资源
                performance_monitor.stop_monitoring()
                voice_manager.cleanup()
                model.clear_context()

    def test_security_sensitive_content_filtering(self):
        """测试安全敏感内容过滤集成"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_data = {
                "security": {
                    "local_processing_only": True,
                    "enable_sensitive_filtering": True,
                    "sensitive_patterns": {
                        "password": r"(?i)(密码|password)[\s:：]*[^\s]+",
                        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
                        "phone": r"(?<!\d)1[3-9]\d{9}(?!\d)",
                        "id_card": r"(?<!\d)[1-9]\d{5}(?:18|19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)",
                        "bank_card": r"(?<!\d)(?:\d{4}[-\s]?){3}\d{4}(?!\d)"
                    }
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            security_manager = SecurityManager(config_manager.get_section("security"))

            # 测试多种敏感信息组合
            test_cases = [
                "我的密码是secret123，邮箱是user@test.com",
                "联系电话：13812345678，身份证：110101199001011234",
                "银行卡号：6222081234567890123，密码：mypassword"
            ]

            for test_case in test_cases:
                filtered = security_manager.filter_text(test_case)
                # 验证具体的敏感值被移除
                assert "secret123" not in filtered
                assert "user@test.com" not in filtered
                assert "13812345678" not in filtered
                assert "110101199001011234" not in filtered
                assert "6222081234567890123" not in filtered
                assert "mypassword" not in filtered

    def test_model_scene_analysis_integration(self):
        """测试模型场景分析集成"""
        model = MockModel()

        # 测试各种场景
        test_scenarios = {
            "game": "当前血量：100/100，得分：5000，等级：10",
            "video": "视频播放器 - 音量：80%，时间：01:30:45",
            "browser": "https://www.example.com - Google搜索",
            "document": "Word文档 - 编辑模式，页数：5/10",
            "chat": "微信聊天 - 在线状态，未读消息：3"
        }

        for expected_scene, text in test_scenarios.items():
            result = model.analyze_screen_content(text)
            assert result["scene_type"] == expected_scene
            assert "suggested_action" in result
            assert len(result["suggested_action"]) > 0

    def test_voice_and_screen_integration(self):
        """测试语音和屏幕模块集成"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_data = {
                "voice": {"enabled": True, "language": "zh-CN"},
                "screen": {"ocr_enabled": True, "ocr": {"language": "chi_sim+eng"}}
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))

            # 初始化语音管理器
            voice_manager = VoiceManager(config_manager.get_section("voice"))
            assert voice_manager.asr.language == "zh-CN"

            # 初始化屏幕管理器
            screen_manager = ScreenManager(config_manager.get_section("screen"))
            assert screen_manager.ocr.language == "chi_sim+eng"

            # 验证两个模块可以同时工作
            assert hasattr(voice_manager, 'asr')
            assert hasattr(voice_manager, 'tts')
            assert hasattr(screen_manager, 'screenshot')
            assert hasattr(screen_manager, 'ocr')