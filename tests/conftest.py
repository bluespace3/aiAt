#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试配置和全局fixture
"""

import pytest
import os
import sys
from pathlib import Path

# 添加src目录到Python路径，以便导入模块
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

@pytest.fixture
def test_data_dir():
    """测试数据目录fixture"""
    return Path(__file__).parent / "fixtures" / "test_data"

@pytest.fixture
def mock_config():
    """模拟配置数据fixture"""
    return {
        "voice": {
            "rate": 200,
            "volume": 0.9,
            "voice_type": "female"
        },
        "screen": {
            "ocr_languages": "chi_sim+eng",
            "screenshot_interval": 2.0,
            "min_change_ratio": 0.1
        },
        "mode": {
            "default_mode": "silent",
            "companion_sensitivity": "medium"
        },
        "security": {
            "local_processing_only": True,
            "log_sensitive_data": False,
            "auto_cleanup": True
        },
        "model": {
            "provider": "mock",
            "temperature": 0.7,
            "max_tokens": 1000
        }
    }

@pytest.fixture
def sample_text_with_sensitive_data():
    """包含敏感信息的示例文本"""
    return """
    我的邮箱是user@example.com，手机号是13812345678。
    银行卡号是6222081234567890123，身份证号是110101199001011234。
    密码是password123，API密钥是sk-1234567890abcdef。
    文件路径是C:\\Users\\Admin\\Documents\\secret.txt
    """

@pytest.fixture
def clean_text():
    """干净的文本（无敏感信息）"""
    return "今天天气很好，适合出去散步。Hello world!"
