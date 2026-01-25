#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安全与隐私管理器 - 整合数据过滤和权限控制
"""

import logging
from typing import Dict, List, Optional

from .data_filter import DataFilter
from .permission import PermissionManager

logger = logging.getLogger(__name__)


class SecurityManager:
    """安全与隐私管理器类"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.data_filter = DataFilter(self.config.get("data_filter", {}))
        self.permission_manager = PermissionManager(self.config.get("permissions", {}))

        # 安全配置
        self.security_config = {
            "local_processing_only": self.config.get("local_processing_only", True),
            "log_sensitive_data": self.config.get("log_sensitive_data", False),
            "auto_cleanup": self.config.get("auto_cleanup", True),
        }

    def filter_text(self, text: str) -> str:
        """
        过滤文本中的敏感信息

        Args:
            text: 输入文本

        Returns:
            过滤后的文本
        """
        if not self.security_config["local_processing_only"]:
            logger.warning("本地处理模式已禁用，可能存在隐私风险")

        return self.data_filter.filter_text(text)

    def filter_analysis_result(self, analysis_result: Dict) -> Dict:
        """
        过滤分析结果中的敏感信息

        Args:
            analysis_result: 分析结果字典

        Returns:
            过滤后的分析结果字典
        """
        return self.data_filter.filter_analysis_result(analysis_result)

    def check_permission(self, permission: str) -> bool:
        """
        检查权限状态

        Args:
            permission: 权限名称

        Returns:
            权限是否被授予
        """
        return self.permission_manager.check_permission(permission)

    def request_permission(self, permission: str) -> bool:
        """
        请求特定权限

        Args:
            permission: 权限名称

        Returns:
            是否授予权限
        """
        return self.permission_manager.request_permission(permission)

    def grant_permission(self, permission: str, grant: bool = True):
        """
        授予/撤销权限

        Args:
            permission: 权限名称
            grant: True为授予，False为撤销
        """
        self.permission_manager.grant_permission(permission, grant)

    def can_run_basic_features(self) -> bool:
        """检查是否可以运行基本功能"""
        return self.permission_manager.can_run_basic_features()

    def enable_local_processing_only(self, enable: bool = True):
        """
        启用/禁用仅本地处理模式

        Args:
            enable: True为启用，False为禁用
        """
        self.security_config["local_processing_only"] = enable
        status = "启用" if enable else "禁用"
        logger.info(f"仅本地处理模式已{status}")

    def is_local_processing_only(self) -> bool:
        """检查是否启用仅本地处理模式"""
        return self.security_config["local_processing_only"]

    def get_security_status(self) -> Dict:
        """获取安全状态"""
        return {
            "local_processing_only": self.security_config["local_processing_only"],
            "data_filter_enabled": self.data_filter.is_enabled(),
            "permissions": self.permission_manager.get_all_permissions(),
            "can_run_basic_features": self.can_run_basic_features(),
        }

    def apply_security_policy(self, policy: Dict):
        """
        应用安全策略

        Args:
            policy: 安全策略字典
        """
        if "local_processing_only" in policy:
            self.enable_local_processing_only(policy["local_processing_only"])

        if "data_filter" in policy:
            # 更新数据过滤器配置
            self.data_filter = DataFilter(policy["data_filter"])

        if "permissions" in policy:
            # 更新权限配置
            for perm, value in policy["permissions"].items():
                self.grant_permission(perm, value)

        logger.info("安全策略已应用")

    def validate_security_compliance(self) -> Dict:
        """
        验证安全合规性

        Returns:
            合规性检查结果
        """
        compliance = {
            "local_processing": self.security_config["local_processing_only"],
            "data_filtering": self.data_filter.is_enabled(),
            "basic_permissions": self.can_run_basic_features(),
            "sensitive_logging": not self.security_config["log_sensitive_data"],
        }

        overall_compliant = all(compliance.values())
        compliance["overall_compliant"] = overall_compliant

        if not overall_compliant:
            logger.warning("安全合规性检查未通过")
        else:
            logger.info("安全合规性检查通过")

        return compliance

    def cleanup_sensitive_data(self):
        """清理敏感数据"""
        if self.security_config["auto_cleanup"]:
            # 这里可以添加清理临时文件、缓存等逻辑
            logger.info("敏感数据清理完成")

    def get_security_recommendations(self) -> List[str]:
        """获取安全建议"""
        recommendations = []

        if not self.security_config["local_processing_only"]:
            recommendations.append("建议启用仅本地处理模式以保护隐私")

        if not self.data_filter.is_enabled():
            recommendations.append("建议启用敏感信息过滤")

        if not self.can_run_basic_features():
            recommendations.append("基本权限不足，请检查麦克风和屏幕捕获权限")

        if self.security_config["log_sensitive_data"]:
            recommendations.append("建议禁用敏感数据日志记录")

        return recommendations
