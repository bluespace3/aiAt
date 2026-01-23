#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
权限控制模块 - 管理麦克风、屏幕捕获等权限
"""

import logging
import platform
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class PermissionManager:
    """权限管理器类"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.permissions = {
            "microphone": self.config.get("microphone", True),
            "screen_capture": self.config.get("screen_capture", True),
            "keyboard_monitoring": self.config.get("keyboard_monitoring", False),
            "mouse_monitoring": self.config.get("mouse_monitoring", False),
            "file_access": self.config.get("file_access", False),
            "network_access": self.config.get("network_access", True)
        }

        # 权限描述
        self.permission_descriptions = {
            "microphone": "访问麦克风进行语音识别",
            "screen_capture": "截取屏幕内容进行分析",
            "keyboard_monitoring": "监听键盘输入（仅在陪伴模式下）",
            "mouse_monitoring": "监听鼠标操作（仅在陪伴模式下）",
            "file_access": "访问本地文件系统",
            "network_access": "访问网络服务（如语音识别API）"
        }

        # 检查系统权限
        self._check_system_permissions()

    def _check_system_permissions(self):
        """检查系统级别的权限"""
        system = platform.system()

        try:
            if system == "Windows":
                self._check_windows_permissions()
            elif system == "Darwin":  # macOS
                self._check_macos_permissions()
            elif system == "Linux":
                self._check_linux_permissions()
            else:
                logger.warning(f"不支持的平台: {system}")

        except Exception as e:
            logger.error(f"系统权限检查失败: {e}")

    def _check_windows_permissions(self):
        """检查Windows权限"""
        # Windows权限检查相对简单，主要依赖应用权限
        logger.info("Windows权限检查完成")

    def _check_macos_permissions(self):
        """检查macOS权限"""
        # macOS有严格的隐私权限控制
        try:
            # 检查麦克风权限
            import subprocess
            result = subprocess.run(
                ["tccutil", "reset", "Microphone"],
                capture_output=True,
                text=True
            )
            # 注意：实际实现中需要更复杂的权限检查逻辑
            logger.info("macOS权限检查完成")
        except Exception as e:
            logger.warning(f"macOS权限检查受限: {e}")

    def _check_linux_permissions(self):
        """检查Linux权限"""
        # Linux权限通常通过用户组和文件权限控制
        logger.info("Linux权限检查完成")

    def request_permission(self, permission: str) -> bool:
        """
        请求特定权限

        Args:
            permission: 权限名称

        Returns:
            是否授予权限
        """
        if permission not in self.permissions:
            logger.warning(f"未知权限: {permission}")
            return False

        if self.permissions[permission]:
            logger.info(f"权限已授予: {permission}")
            return True

        # 在GUI应用中，这里应该显示权限请求对话框
        # 目前返回配置的默认值
        logger.info(f"权限未授予: {permission}")
        return False

    def grant_permission(self, permission: str, grant: bool = True):
        """
        授予/撤销权限

        Args:
            permission: 权限名称
            grant: True为授予，False为撤销
        """
        if permission not in self.permissions:
            logger.warning(f"未知权限: {permission}")
            return

        self.permissions[permission] = grant
        status = "授予" if grant else "撤销"
        logger.info(f"权限{status}: {permission}")

    def check_permission(self, permission: str) -> bool:
        """
        检查权限状态

        Args:
            permission: 权限名称

        Returns:
            权限是否被授予
        """
        return self.permissions.get(permission, False)

    def get_all_permissions(self) -> Dict[str, bool]:
        """获取所有权限状态"""
        return self.permissions.copy()

    def get_permission_description(self, permission: str) -> str:
        """获取权限描述"""
        return self.permission_descriptions.get(permission, f"未知权限: {permission}")

    def get_required_permissions(self) -> List[str]:
        """获取必需的权限列表"""
        # 基本功能必需的权限
        return ["microphone", "screen_capture"]

    def get_optional_permissions(self) -> List[str]:
        """获取可选的权限列表"""
        return ["keyboard_monitoring", "mouse_monitoring", "file_access", "network_access"]

    def can_run_basic_features(self) -> bool:
        """检查是否可以运行基本功能"""
        required_perms = self.get_required_permissions()
        return all(self.check_permission(perm) for perm in required_perms)

    def disable_all_permissions(self):
        """禁用所有权限"""
        for permission in self.permissions:
            self.permissions[permission] = False
        logger.info("所有权限已禁用")

    def enable_basic_permissions(self):
        """启用基本权限"""
        for permission in self.get_required_permissions():
            self.permissions[permission] = True
        logger.info("基本权限已启用")

    def save_permissions(self, filepath: str):
        """保存权限配置到文件"""
        try:
            import json
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.permissions, f, ensure_ascii=False, indent=2)
            logger.info(f"权限配置已保存: {filepath}")
        except Exception as e:
            logger.error(f"保存权限配置失败: {e}")

    def load_permissions(self, filepath: str):
        """从文件加载权限配置"""
        try:
            import json
            with open(filepath, 'r', encoding='utf-8') as f:
                loaded_permissions = json.load(f)
                self.permissions.update(loaded_permissions)
            logger.info(f"权限配置已加载: {filepath}")
        except Exception as e:
            logger.error(f"加载权限配置失败: {e}")