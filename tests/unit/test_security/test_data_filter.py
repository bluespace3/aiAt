#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DataFilter单元测试
"""

import pytest
from src.security.data_filter import DataFilter


class TestDataFilter:
    """DataFilter类的单元测试"""

    def test_init_with_default_config(self):
        """测试默认配置初始化"""
        data_filter = DataFilter()
        assert data_filter.enabled is True
        assert data_filter.replacement_strategy == "mask"
        assert data_filter.replacement_char == "*"
        assert len(data_filter.sensitive_patterns) > 0

    def test_init_with_custom_config(self):
        """测试自定义配置初始化"""
        config = {
            "enabled": False,
            "replacement_char": "#",
            "replacement_strategy": "remove",
            "custom_words": ["secret", "confidential"],
            "filter_password": False,
            "filter_email": True
        }
        data_filter = DataFilter(config)
        assert data_filter.enabled is False
        assert data_filter.replacement_char == "#"
        assert data_filter.replacement_strategy == "remove"
        assert "secret" in data_filter.custom_sensitive_words
        assert "confidential" in data_filter.custom_sensitive_words

    def test_filter_text_disabled(self):
        """测试禁用过滤时的行为"""
        config = {"enabled": False}
        data_filter = DataFilter(config)
        original_text = "password123@example.com"
        filtered_text = data_filter.filter_text(original_text)
        assert filtered_text == original_text

    def test_filter_text_empty_input(self):
        """测试空输入处理"""
        data_filter = DataFilter()
        assert data_filter.filter_text("") == ""
        assert data_filter.filter_text(None) is None

    def test_filter_password_pattern(self):
        """测试密码模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("password: mysecretpass", "**********************"),
            ("passwd=mysecret123", "******************"),
            ("pwd secret123", "*************"),
            ("口令: 123456", "**********"),
            ("密码=mysecret", "**********")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_email_pattern(self):
        """测试邮箱模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("contact: user@example.com", "contact: ****************"),
            ("email=user@test.org", "email=***************"),
            ("My email is admin@domain.co.uk", "My email is **********************")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_phone_pattern(self):
        """测试手机号模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("phone: 13812345678", "phone: ***********"),
            ("联系我: 13987654321", "联系我: ***********"),
            ("138123456789", "138123456789")  # 11位以上不匹配
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_id_card_pattern(self):
        """测试身份证号模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("身份证: 110101199001011234", "身份证: ******************"),
            ("ID: 11010119900101123X", "ID: ******************"),
            ("15位身份证: 110101900101123", "15位身份证: ***************")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_bank_card_pattern(self):
        """测试银行卡号模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("银行卡: 6222081234567890", "银行卡: ****************"),
            ("19位卡号: 6222081234567890123", "19位卡号: *******************")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_credit_card_pattern(self):
        """测试信用卡号模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("信用卡: 1234-5678-9012-3456", "信用卡: *******************"),
            ("卡号: 1234567890123456", "卡号: ****************")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_ip_address_pattern(self):
        """测试IP地址模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("服务器IP: 192.168.1.1", "服务器IP: ***********"),
            ("Localhost: 127.0.0.1", "Localhost: ***********")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_url_token_pattern(self):
        """测试URL令牌模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("api_key: sk-1234567890abcdef", "**************************"),
            ("token: abc123def456", "*******************"),
            ("access_token: mysecretkey", "***********************")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_file_path_pattern(self):
        """测试文件路径模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("Windows路径: C:\\Users\\Admin\\secret.txt", "Windows路径: *************************"),
            ("Linux路径: /home/user/.ssh/id_rsa", "Linux路径: ***********************"),
            ("Mac路径: /Users/admin/Documents/secret.pdf", "Mac路径: ********************************")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_filter_social_security_pattern(self):
        """测试社保号模式过滤"""
        data_filter = DataFilter()
        test_cases = [
            ("社保号: 123-45-6789", "社保号: ***********")
        ]

        for input_text, expected_output in test_cases:
            result = data_filter.filter_text(input_text)
            assert result == expected_output

    def test_custom_sensitive_words(self):
        """测试自定义敏感词过滤"""
        config = {"custom_words": ["topsecret", "classified"]}
        data_filter = DataFilter(config)
        text = "This document contains topsecret and classified information."
        result = data_filter.filter_text(text)
        assert "topsecret" not in result
        assert "classified" not in result
        assert "*********" in result

    def test_replacement_strategies(self):
        """测试不同的替换策略"""
        # Mask策略（默认）
        data_filter_mask = DataFilter({"replacement_strategy": "mask"})
        result_mask = data_filter_mask.filter_text("password123")
        assert result_mask == "***********"

        # Remove策略
        data_filter_remove = DataFilter({"replacement_strategy": "remove"})
        result_remove = data_filter_remove.filter_text("Contact: user@example.com")
        assert "user@example.com" not in result_remove

        # Fixed策略
        data_filter_fixed = DataFilter({"replacement_strategy": "fixed"})
        result_fixed = data_filter_fixed.filter_text("password123")
        assert result_fixed == "[SENSITIVE]"

    def test_disable_specific_patterns(self):
        """测试禁用特定模式"""
        config = {"filter_password": False, "filter_email": True}
        data_filter = DataFilter(config)
        text = "password: secret123, email: user@example.com"
        result = data_filter.filter_text(text)
        # 密码不应被过滤，邮箱应该被过滤
        assert "password: secret123" in result
        assert "user@example.com" not in result

    def test_add_sensitive_pattern(self):
        """测试添加自定义敏感模式"""
        data_filter = DataFilter()
        data_filter.add_sensitive_pattern("custom_pattern", r"\bCUSTOM-\d+\b")
        text = "This is CUSTOM-12345"
        result = data_filter.filter_text(text)
        assert "CUSTOM-12345" not in result

    def test_add_remove_sensitive_word(self):
        """测试添加和移除敏感词"""
        data_filter = DataFilter()
        data_filter.add_sensitive_word("supersecret")
        text = "This is supersecret information"
        result = data_filter.filter_text(text)
        assert "supersecret" not in result

        data_filter.remove_sensitive_word("supersecret")
        result2 = data_filter.filter_text(text)
        assert "supersecret" in result2

    def test_enable_disable_filtering(self):
        """测试启用/禁用过滤功能"""
        data_filter = DataFilter()
        data_filter.enable_filtering(False)
        text = "password123@example.com"
        result = data_filter.filter_text(text)
        assert result == text

        data_filter.enable_filtering(True)
        result2 = data_filter.filter_text(text)
        assert result2 != text

    def test_get_filtered_patterns(self):
        """测试获取启用的过滤模式列表"""
        config = {"filter_password": False, "filter_email": True, "filter_phone": True}
        data_filter = DataFilter(config)
        enabled_patterns = data_filter.get_filtered_patterns()
        assert "password" not in enabled_patterns
        assert "email" in enabled_patterns
        assert "phone" in enabled_patterns

    def test_is_enabled(self):
        """测试过滤状态检查"""
        data_filter_enabled = DataFilter({"enabled": True})
        data_filter_disabled = DataFilter({"enabled": False})
        assert data_filter_enabled.is_enabled() is True
        assert data_filter_disabled.is_enabled() is False

    def test_filter_analysis_result(self):
        """测试分析结果过滤"""
        data_filter = DataFilter()
        analysis_result = {
            "detected_text": "Contact: user@example.com, phone: 13812345678",
            "key_info": {
                "email": "admin@test.org",
                "phone": "13987654321",
                "score": 0.95
            },
            "suggested_action": "Send email to user@example.com"
        }

        filtered_result = data_filter.filter_analysis_result(analysis_result)

        # 检查检测文本是否被过滤
        assert "user@example.com" not in filtered_result["detected_text"]
        assert "13812345678" not in filtered_result["detected_text"]

        # 检查关键信息是否被过滤
        assert "admin@test.org" not in filtered_result["key_info"]["email"]
        assert "13987654321" not in filtered_result["key_info"]["phone"]
        assert filtered_result["key_info"]["score"] == 0.95  # 数值不应被过滤

        # 检查建议操作是否被过滤
        assert "user@example.com" not in filtered_result["suggested_action"]

    def test_filter_analysis_result_empty(self):
        """测试空分析结果处理"""
        data_filter = DataFilter()
        assert data_filter.filter_analysis_result({}) == {}
        assert data_filter.filter_analysis_result(None) is None
