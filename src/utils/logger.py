#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志管理器 - 配置和管理应用日志
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional

from ..config.defaults import LogDefaults


class LoggerManager:
    """日志管理器类"""

    def __init__(self, log_file: str = None, log_level: str = None,
                 max_bytes: int = None, backup_count: int = None):
        """
        初始化日志管理器

        Args:
            log_file: 日志文件路径（默认使用配置常量）
            log_level: 日志级别（默认使用配置常量）
            max_bytes: 单个日志文件最大大小（字节，默认使用配置常量）
            backup_count: 保留的备份文件数量（默认使用配置常量）
        """
        self.log_file = log_file or LogDefaults.DEFAULT_LOG_FILE
        level = log_level or LogDefaults.DEFAULT_LOG_LEVEL
        self.log_level = getattr(logging, level.upper())
        self.max_bytes = max_bytes or LogDefaults.MAX_FILE_SIZE_BYTES
        self.backup_count = backup_count or LogDefaults.BACKUP_COUNT

        # 确保日志目录存在
        Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)

        self._setup_logger()

    def _setup_logger(self):
        """设置日志配置 - 使用配置常量"""
        # 创建日志格式 - 使用配置常量
        formatter = logging.Formatter(
            LogDefaults.LOG_FORMAT,
            datefmt=LogDefaults.LOG_DATE_FORMAT
        )

        # 创建文件处理器（带轮转）
        file_handler = logging.handlers.RotatingFileHandler(
            self.log_file,
            maxBytes=self.max_bytes,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)

        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        # 配置根日志记录器
        root_logger = logging.getLogger()
        root_logger.setLevel(self.log_level)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)

        self.logger = logging.getLogger(__name__)

    def get_logger(self, name: Optional[str] = None):
        """
        获取指定名称的日志记录器

        Args:
            name: 日志记录器名称

        Returns:
            日志记录器实例
        """
        if name:
            return logging.getLogger(name)
        return self.logger

    def set_log_level(self, level: str):
        """
        设置日志级别

        Args:
            level: 日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL）
        """
        log_level = getattr(logging, level.upper())
        self.logger.setLevel(log_level)
        for handler in self.logger.handlers:
            handler.setLevel(log_level)

    def log_system_info(self):
        """记录系统信息"""
        import platform
        import sys

        system_info = {
            "platform": platform.platform(),
            "python_version": sys.version,
            "processor": platform.processor(),
            "architecture": platform.architecture()
        }

        self.logger.info(f"系统信息: {system_info}")

    def log_performance_metrics(self, metrics: dict):
        """
        记录性能指标

        Args:
            metrics: 性能指标字典
        """
        self.logger.info(f"性能指标: {metrics}")

    def log_error_with_context(self, error: Exception, context: str = ""):
        """
        记录错误及上下文

        Args:
            error: 异常对象
            context: 错误上下文描述
        """
        if context:
            self.logger.error(f"{context}: {str(error)}", exc_info=True)
        else:
            self.logger.error(str(error), exc_info=True)

    def cleanup_old_logs(self, days_to_keep: int = 30):
        """
        清理旧日志文件

        Args:
            days_to_keep: 保留日志的天数
        """
        import os
        from datetime import datetime, timedelta

        try:
            log_dir = Path(self.log_file).parent
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)

            for log_file in log_dir.glob("*.log*"):
                if log_file.stat().st_mtime < cutoff_date.timestamp():
                    log_file.unlink()
                    self.logger.info(f"已删除旧日志文件: {log_file}")

        except Exception as e:
            self.logger.error(f"清理旧日志失败: {e}")