#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PermissionManager单元测试
"""

import pytest
from src.security.permission import PermissionManager


class TestPermissionManager:
    """PermissionManager类的单元测试"""

    def test_init_with_default_config(self):
        """测试默认配置初始化"""
        perm_manager = PermissionManager()
        assert perm_manager.check_permission("microphone") is True
        assert perm_manager.check_permission("screen_capture") is True
        assert perm_manager.check_permission("keyboard_monitoring") is False
        assert perm_manager.check_permission("mouse_monitoring") is False

    def test_init_with_custom_config(self):
        """测试自定义配置初始化"""
        config = {
            "microphone": False,
            "screen_capture": True,
            "keyboard_monitoring": True,
            "mouse_monitoring": True,
            "file_access": True,
            "network_access": False
        }
        perm_manager = PermissionManager(config)
        assert perm_manager.check_permission("microphone") is False
        assert perm_manager.check_permission("screen_capture") is True
        assert perm_manager.check_permission("keyboard_monitoring") is True
        assert perm_manager.check_permission("mouse_monitoring") is True
        assert perm_manager.check_permission("file_access") is True
        assert perm_manager.check_permission("network_access") is False

    def test_request_permission_granted(self):
        """测试已授予权限的请求"""
        perm_manager = PermissionManager({"microphone": True})
        assert perm_manager.request_permission("microphone") is True

    def test_request_permission_not_granted(self):
        """测试未授予权限的请求"""
        perm_manager = PermissionManager({"microphone": False})
        assert perm_manager.request_permission("microphone") is False

    def test_request_unknown_permission(self):
        """测试未知权限的请求"""
        perm_manager = PermissionManager()
        assert perm_manager.request_permission("unknown_permission") is False

    def test_grant_permission(self):
        """测试授予权限"""
        perm_manager = PermissionManager({"microphone": False})
        assert perm_manager.check_permission("microphone") is False
        perm_manager.grant_permission("microphone", True)
        assert perm_manager.check_permission("microphone") is True

    def test_revoke_permission(self):
        """测试撤销权限"""
        perm_manager = PermissionManager({"microphone": True})
        assert perm_manager.check_permission("microphone") is True
        perm_manager.grant_permission("microphone", False)
        assert perm_manager.check_permission("microphone") is False

    def test_grant_unknown_permission(self):
        """测试授予未知权限"""
        perm_manager = PermissionManager()
        # Should not raise an exception, just log a warning
        perm_manager.grant_permission("unknown_permission", True)
        # Unknown permission should still return False
        assert perm_manager.check_permission("unknown_permission") is False

    def test_check_permission(self):
        """测试权限检查"""
        perm_manager = PermissionManager({"microphone": True, "screen_capture": False})
        assert perm_manager.check_permission("microphone") is True
        assert perm_manager.check_permission("screen_capture") is False
        assert perm_manager.check_permission("nonexistent") is False

    def test_get_all_permissions(self):
        """测试获取所有权限状态"""
        config = {"microphone": True, "screen_capture": False}
        perm_manager = PermissionManager(config)
        all_perms = perm_manager.get_all_permissions()
        assert isinstance(all_perms, dict)
        assert all_perms["microphone"] is True
        assert all_perms["screen_capture"] is False

    def test_get_permission_description(self):
        """测试获取权限描述"""
        perm_manager = PermissionManager()
        assert "麦克风" in perm_manager.get_permission_description("microphone")
        assert "屏幕" in perm_manager.get_permission_description("screen_capture")
        assert "未知权限" in perm_manager.get_permission_description("unknown")

    def test_get_required_permissions(self):
        """测试获取必需权限列表"""
        perm_manager = PermissionManager()
        required = perm_manager.get_required_permissions()
        assert "microphone" in required
        assert "screen_capture" in required
        assert len(required) == 2

    def test_get_optional_permissions(self):
        """测试获取可选权限列表"""
        perm_manager = PermissionManager()
        optional = perm_manager.get_optional_permissions()
        assert "keyboard_monitoring" in optional
        assert "mouse_monitoring" in optional
        assert "file_access" in optional
        assert "network_access" in optional

    def test_can_run_basic_features_all_granted(self):
        """测试基本功能权限检查 - 全部授予"""
        perm_manager = PermissionManager({"microphone": True, "screen_capture": True})
        assert perm_manager.can_run_basic_features() is True

    def test_can_run_basic_features_missing_microphone(self):
        """测试基本功能权限检查 - 缺少麦克风权限"""
        perm_manager = PermissionManager({"microphone": False, "screen_capture": True})
        assert perm_manager.can_run_basic_features() is False

    def test_can_run_basic_features_missing_screen_capture(self):
        """测试基本功能权限检查 - 缺少屏幕捕获权限"""
        perm_manager = PermissionManager({"microphone": True, "screen_capture": False})
        assert perm_manager.can_run_basic_features() is False

    def test_disable_all_permissions(self):
        """测试禁用所有权限"""
        perm_manager = PermissionManager({"microphone": True, "screen_capture": True})
        perm_manager.disable_all_permissions()
        assert perm_manager.check_permission("microphone") is False
        assert perm_manager.check_permission("screen_capture") is False
        assert perm_manager.check_permission("keyboard_monitoring") is False

    def test_enable_basic_permissions(self):
        """测试启用基本权限"""
        perm_manager = PermissionManager({
            "microphone": False,
            "screen_capture": False,
            "keyboard_monitoring": True
        })
        perm_manager.enable_basic_permissions()
        assert perm_manager.check_permission("microphone") is True
        assert perm_manager.check_permission("screen_capture") is True
        # Optional permissions should remain unchanged
        assert perm_manager.check_permission("keyboard_monitoring") is True

    def test_save_load_permissions(self, tmp_path):
        """测试保存和加载权限配置"""
        perm_manager = PermissionManager({
            "microphone": True,
            "screen_capture": False,
            "keyboard_monitoring": True
        })

        # Save permissions
        filepath = tmp_path / "permissions.json"
        perm_manager.save_permissions(str(filepath))

        # Load permissions into a new manager
        new_perm_manager = PermissionManager({"microphone": False, "screen_capture": True})
        new_perm_manager.load_permissions(str(filepath))

        assert new_perm_manager.check_permission("microphone") is True
        assert new_perm_manager.check_permission("screen_capture") is False
        assert new_perm_manager.check_permission("keyboard_monitoring") is True
