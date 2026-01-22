#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SecurityManager单元测试
"""

import pytest
from src.security.security_manager import SecurityManager


class TestSecurityManager:
    """SecurityManager类的单元测试"""

    def test_init_with_default_config(self):
        """测试默认配置初始化"""
        security_manager = SecurityManager()
        assert security_manager.is_local_processing_only() is True
        assert security_manager.data_filter.is_enabled() is True
        assert security_manager.can_run_basic_features() is True

    def test_init_with_custom_config(self):
        """测试自定义配置初始化"""
        config = {
            "local_processing_only": False,
            "data_filter": {
                "enabled": False,
                "custom_words": ["secret"]
            },
            "permissions": {
                "microphone": False,
                "screen_capture": True
            }
        }
        security_manager = SecurityManager(config)
        assert security_manager.is_local_processing_only() is False
        assert security_manager.data_filter.is_enabled() is False
        assert security_manager.can_run_basic_features() is False  # microphone disabled

    def test_filter_text_local_processing_disabled(self, caplog):
        """测试本地处理模式禁用时的文本过滤"""
        config = {"local_processing_only": False}
        security_manager = SecurityManager(config)
        text = "password123@example.com"
        result = security_manager.filter_text(text)
        # Should still filter but log a warning
        assert "password123" not in result
        assert "本地处理模式已禁用" in caplog.text

    def test_filter_text_local_processing_enabled(self):
        """测试本地处理模式启用时的文本过滤"""
        config = {"local_processing_only": True}
        security_manager = SecurityManager(config)
        text = "password123@example.com"
        result = security_manager.filter_text(text)
        assert "password123" not in result

    def test_filter_analysis_result(self):
        """测试分析结果过滤"""
        security_manager = SecurityManager()
        analysis_result = {
            "detected_text": "Contact: user@example.com",
            "key_info": {"email": "admin@test.org", "score": 0.95},
            "suggested_action": "Send email to user@example.com"
        }

        filtered_result = security_manager.filter_analysis_result(analysis_result)
        assert "user@example.com" not in filtered_result["detected_text"]
        assert "admin@test.org" not in filtered_result["key_info"]["email"]
        assert "user@example.com" not in filtered_result["suggested_action"]
        assert filtered_result["key_info"]["score"] == 0.95

    def test_check_permission(self):
        """测试权限检查"""
        security_manager = SecurityManager({"permissions": {"microphone": True}})
        assert security_manager.check_permission("microphone") is True

    def test_request_permission(self):
        """测试权限请求"""
        security_manager = SecurityManager({"permissions": {"microphone": True}})
        assert security_manager.request_permission("microphone") is True

    def test_grant_permission(self):
        """测试授予权限"""
        security_manager = SecurityManager({"permissions": {"microphone": False}})
        assert security_manager.check_permission("microphone") is False
        security_manager.grant_permission("microphone", True)
        assert security_manager.check_permission("microphone") is True

    def test_can_run_basic_features(self):
        """测试基本功能权限检查"""
        security_manager = SecurityManager({"permissions": {"microphone": True, "screen_capture": True}})
        assert security_manager.can_run_basic_features() is True

    def test_enable_local_processing_only(self):
        """测试启用/禁用仅本地处理模式"""
        security_manager = SecurityManager()
        security_manager.enable_local_processing_only(False)
        assert security_manager.is_local_processing_only() is False

        security_manager.enable_local_processing_only(True)
        assert security_manager.is_local_processing_only() is True

    def test_get_security_status(self):
        """测试获取安全状态"""
        security_manager = SecurityManager({
            "local_processing_only": True,
            "data_filter": {"enabled": True},
            "permissions": {"microphone": True, "screen_capture": True}
        })
        status = security_manager.get_security_status()
        assert status["local_processing_only"] is True
        assert status["data_filter_enabled"] is True
        assert status["can_run_basic_features"] is True
        assert "microphone" in status["permissions"]

    def test_apply_security_policy(self):
        """测试应用安全策略"""
        security_manager = SecurityManager()

        # Apply policy that changes local processing mode
        policy = {
            "local_processing_only": False,
            "data_filter": {"enabled": False, "custom_words": ["topsecret"]},
            "permissions": {"microphone": False, "screen_capture": True}
        }
        security_manager.apply_security_policy(policy)

        assert security_manager.is_local_processing_only() is False
        assert security_manager.data_filter.is_enabled() is False
        assert "topsecret" in security_manager.data_filter.custom_sensitive_words
        assert security_manager.check_permission("microphone") is False
        assert security_manager.check_permission("screen_capture") is True

    def test_validate_security_compliance_all_compliant(self):
        """测试安全合规性验证 - 全部合规"""
        security_manager = SecurityManager({
            "local_processing_only": True,
            "data_filter": {"enabled": True},
            "permissions": {"microphone": True, "screen_capture": True},
            "log_sensitive_data": False
        })
        compliance = security_manager.validate_security_compliance()
        assert compliance["local_processing"] is True
        assert compliance["data_filtering"] is True
        assert compliance["basic_permissions"] is True
        assert compliance["sensitive_logging"] is True
        assert compliance["overall_compliant"] is True

    def test_validate_security_compliance_not_compliant(self):
        """测试安全合规性验证 - 不合规"""
        security_manager = SecurityManager({
            "local_processing_only": False,  # Not compliant
            "data_filter": {"enabled": True},
            "permissions": {"microphone": False, "screen_capture": True},  # Missing microphone
            "log_sensitive_data": True  # Logging sensitive data
        })
        compliance = security_manager.validate_security_compliance()
        assert compliance["local_processing"] is False
        assert compliance["basic_permissions"] is False
        assert compliance["sensitive_logging"] is False
        assert compliance["overall_compliant"] is False

    def test_cleanup_sensitive_data(self):
        """测试清理敏感数据"""
        security_manager = SecurityManager({"auto_cleanup": True})
        # Should not raise an exception
        security_manager.cleanup_sensitive_data()

    def test_cleanup_sensitive_data_disabled(self):
        """测试禁用自动清理时的行为"""
        security_manager = SecurityManager({"auto_cleanup": False})
        # Should not raise an exception even when auto_cleanup is disabled
        security_manager.cleanup_sensitive_data()

    def test_get_security_recommendations_all_secure(self):
        """测试获取安全建议 - 全部安全"""
        security_manager = SecurityManager({
            "local_processing_only": True,
            "data_filter": {"enabled": True},
            "permissions": {"microphone": True, "screen_capture": True},
            "log_sensitive_data": False
        })
        recommendations = security_manager.get_security_recommendations()
        assert len(recommendations) == 0

    def test_get_security_recommendations_needs_improvement(self):
        """测试获取安全建议 - 需要改进"""
        security_manager = SecurityManager({
            "local_processing_only": False,
            "data_filter": {"enabled": False},
            "permissions": {"microphone": False, "screen_capture": False},
            "log_sensitive_data": True
        })
        recommendations = security_manager.get_security_recommendations()
        assert len(recommendations) == 4
        assert any("仅本地处理模式" in rec for rec in recommendations)
        assert any("敏感信息过滤" in rec for rec in recommendations)
        assert any("基本权限不足" in rec for rec in recommendations)
        assert any("敏感数据日志记录" in rec for rec in recommendations)
