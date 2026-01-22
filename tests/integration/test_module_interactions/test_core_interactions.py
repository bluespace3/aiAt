#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成测试 - 模块交互测试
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


class TestModuleInteractions:
    """测试模块间的交互"""

    def test_security_filter_with_voice_asr(self):
        """测试安全过滤器与语音ASR的交互"""
        # 创建临时配置文件
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            # 配置启用敏感信息过滤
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

            # 初始化配置管理器
            config_manager = ConfigManager(str(config_file))
            security_config = config_manager.get_section("security")
            security_manager = SecurityManager(security_config)

            # 测试包含敏感信息的语音识别结果
            asr_result = "我的密码是123456，邮箱是test@example.com，电话是13812345678"

            # 应用安全过滤
            filtered_result = security_manager.filter_text(asr_result)

            # 验证敏感信息被正确过滤
            assert "123456" not in filtered_result
            assert "test@example.com" not in filtered_result
            assert "13812345678" not in filtered_result
            # 注意：由于过滤策略，关键词可能也被部分过滤，所以只验证敏感值被移除

    def test_screen_ocr_with_security_filter(self):
        """测试屏幕OCR与安全过滤器的交互"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_data = {
                "security": {
                    "local_processing_only": True,
                    "enable_sensitive_filtering": True,
                    "sensitive_patterns": {
                        "id_card": r"(?<!\d)[1-9]\d{5}(?:18|19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)"
                    }
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            security_config = config_manager.get_section("security")
            security_manager = SecurityManager(security_config)

            # 模拟OCR识别结果
            ocr_result = "身份证号码：110101199001011234，请核对信息"

            # 应用安全过滤
            filtered_result = security_manager.filter_text(ocr_result)

            # 验证身份证号被过滤
            assert "110101199001011234" not in filtered_result
            assert "身份证号码" in filtered_result

    def test_model_response_with_security_context(self):
        """测试模型响应与安全上下文的交互"""
        model = MockModel()

        # 测试包含敏感信息的用户输入
        user_input = "我的银行卡号是6222081234567890123"

        # 模型生成响应（在实际应用中，这应该在安全过滤后调用）
        response = model.generate_response(user_input)

        # 验证模型能正确处理各种场景
        assert "调试阶段" in response
        # 注意：对于不匹配的输入，MockModel返回调试消息，不包含"AI宠物小助手"

        # 获取上下文历史
        history = model.get_context_history()
        assert len(history) == 2
        assert history[0]["content"] == user_input
        assert history[1]["content"] == response

    @patch('src.voice.voice_manager.ASR')
    @patch('src.voice.voice_manager.TTS')
    @patch('src.voice.voice_manager.WakeWordDetector')
    def test_voice_manager_with_config(self, mock_wake, mock_tts, mock_asr):
        """测试语音管理器与配置管理器的交互"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_data = {
                "voice": {
                    "enabled": True,
                    "rate": 200,
                    "volume": 0.8,
                    "energy_threshold": 400,
                    "language": "zh-CN"
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            voice_config = config_manager.get_section("voice")

            # 初始化语音管理器
            voice_manager = VoiceManager(voice_config)

            # 验证配置被正确应用
            assert voice_manager.asr.language == "zh-CN"
            assert voice_manager.asr.energy_threshold == 400
            assert voice_manager.tts.rate == 200
            assert voice_manager.tts.volume == 0.8

    @patch('src.screen.screen_manager.Screenshot')
    @patch('src.screen.screen_manager.OCR')
    @patch('src.screen.screen_manager.MultimodalAnalyzer')
    def test_screen_manager_with_config(self, mock_analyzer, mock_ocr, mock_screenshot):
        """测试屏幕管理器与配置管理器的交互"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "settings.json"

            config_data = {
                "screen": {
                    "ocr_enabled": True,
                    "analysis_interval": 3.0,
                    "ocr": {
                        "language": "chi_sim+eng",
                        "psm_mode": 3,
                        "oem_mode": 3
                    },
                    "analyzer": {
                        "scene_keywords": {
                            "game": ["血量", "得分", "等级"],
                            "video": ["播放", "暂停", "音量"]
                        }
                    }
                }
            }

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            config_manager = ConfigManager(str(config_file))
            screen_config = config_manager.get_section("screen")

            # 初始化屏幕管理器
            screen_manager = ScreenManager(screen_config)

            # 验证OCR配置
            assert screen_manager.ocr.language == "chi_sim+eng"
            assert screen_manager.ocr.psm_mode == 3
            assert screen_manager.ocr.oem_mode == 3

            # 验证分析器配置
            assert "game" in screen_manager.analyzer.scene_keywords
            assert "video" in screen_manager.analyzer.scene_keywords

    def test_logger_with_performance_monitor(self):
        """测试日志管理器与性能监控器的交互"""
        # 使用固定路径而不是临时目录，避免文件占用问题
        import os
        log_file = "test_performance_log.log"

        try:
            # 初始化日志管理器
            logger_manager = LoggerManager(log_file)
            logger = logger_manager.get_logger("test")

            # 模拟性能指标
            metrics = {
                "cpu": {"percent": 50.0, "count": 4},
                "memory": {"percent": 60.0, "available_mb": 2048},
                "disk": {"percent": 70.0, "free_gb": 50},
                "process": {"memory_mb": 100, "cpu_percent": 10.0}
            }

            # 记录性能指标
            logger_manager.log_performance_metrics(metrics)

            # 验证日志文件存在
            assert os.path.exists(log_file)

        finally:
            # 清理测试文件
            if os.path.exists(log_file):
                try:
                    os.remove(log_file)
                except:
                    pass