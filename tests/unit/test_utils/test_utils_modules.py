#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具类模块单元测试
"""

import pytest
import unittest.mock as mock
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
from src.utils.event_listener import EventListener
from src.utils.performance import PerformanceMonitor
from src.utils.logger import LoggerManager


class TestEventListener:
    """EventListener类的单元测试"""

    @patch('platform.system')
    def test_init_unsupported_platform(self, mock_platform):
        """测试不支持的平台初始化"""
        mock_platform.return_value = "Unknown"
        event_listener = EventListener()

        # 验证监听器未被初始化
        assert event_listener.keyboard_listener is None
        assert event_listener.mouse_listener is None

    @patch('platform.system')
    def test_on_key_press_callback(self, mock_platform):
        """测试键盘按键回调设置"""
        mock_platform.return_value = "Windows"
        event_listener = EventListener()
        callback = Mock()

        event_listener.on_key_press(callback)
        assert event_listener.key_press_callback == callback

    @patch('platform.system')
    def test_on_mouse_click_callback(self, mock_platform):
        """测试鼠标点击回调设置"""
        mock_platform.return_value = "Windows"
        event_listener = EventListener()
        callback = Mock()

        event_listener.on_mouse_click(callback)
        assert event_listener.mouse_click_callback == callback

    @patch('platform.system')
    def test_on_mouse_move_callback(self, mock_platform):
        """测试鼠标移动回调设置"""
        mock_platform.return_value = "Windows"
        event_listener = EventListener()
        callback = Mock()

        event_listener.on_mouse_move(callback)
        assert event_listener.mouse_move_callback == callback

    @patch('platform.system')
    def test_on_text_select_callback(self, mock_platform):
        """测试文本选择回调设置"""
        mock_platform.return_value = "Windows"
        event_listener = EventListener()
        callback = Mock()

        event_listener.on_text_select(callback)
        assert event_listener.text_select_callback == callback

    @patch('platform.system')
    def test_on_double_click_callback(self, mock_platform):
        """测试双击回调设置"""
        mock_platform.return_value = "Windows"
        event_listener = EventListener()
        callback = Mock()

        event_listener.on_double_click(callback)
        assert event_listener.double_click_callback == callback

    @patch('platform.system')
    def test_is_active(self, mock_platform):
        """测试是否活跃"""
        mock_platform.return_value = "Windows"
        event_listener = EventListener()
        event_listener.is_listening = True
        assert event_listener.is_active() is True

        event_listener.is_listening = False
        assert event_listener.is_active() is False


class TestPerformanceMonitor:
    """PerformanceMonitor类的单元测试"""

    @patch('src.utils.performance.psutil')
    def test_init_with_default_config(self, mock_psutil):
        """测试默认配置初始化"""
        monitor = PerformanceMonitor()

        assert monitor.monitoring_config["interval"] == 5.0
        assert monitor.monitoring_config["cpu_threshold"] == 80.0
        assert monitor.monitoring_config["memory_threshold"] == 80.0
        assert monitor.monitoring_config["disk_threshold"] == 90.0
        assert monitor.monitoring_config["enable_alerts"] is True

    @patch('src.utils.performance.psutil')
    def test_init_with_custom_config(self, mock_psutil):
        """测试自定义配置初始化"""
        config = {
            "interval": 10.0,
            "cpu_threshold": 90.0,
            "memory_threshold": 90.0,
            "disk_threshold": 95.0,
            "enable_alerts": False
        }
        monitor = PerformanceMonitor(config)

        assert monitor.monitoring_config["interval"] == 10.0
        assert monitor.monitoring_config["cpu_threshold"] == 90.0
        assert monitor.monitoring_config["memory_threshold"] == 90.0
        assert monitor.monitoring_config["disk_threshold"] == 95.0
        assert monitor.monitoring_config["enable_alerts"] is False

    @patch('src.utils.performance.psutil')
    @patch('src.utils.performance.time')
    def test_get_current_metrics_success(self, mock_time, mock_psutil):
        """测试获取当前性能指标成功"""
        # 设置mock返回值
        mock_psutil.cpu_percent.return_value = 50.0
        mock_psutil.cpu_count.return_value = 4
        mock_memory = Mock()
        mock_memory.percent = 60.0
        mock_memory.available = 2 * 1024 * 1024 * 1024  # 2GB
        mock_memory.total = 8 * 1024 * 1024 * 1024  # 8GB
        mock_psutil.virtual_memory.return_value = mock_memory
        mock_disk = Mock()
        mock_disk.used = 50 * 1024 * 1024 * 1024  # 50GB
        mock_disk.total = 100 * 1024 * 1024 * 1024  # 100GB
        mock_disk.free = 50 * 1024 * 1024 * 1024  # 50GB
        mock_psutil.disk_usage.return_value = mock_disk
        mock_process = Mock()
        mock_process.memory_info.return_value.rss = 100 * 1024 * 1024  # 100MB
        mock_process.cpu_percent.return_value = 10.0
        mock_psutil.Process.return_value = mock_process
        mock_time.time.return_value = 1234567890.0

        monitor = PerformanceMonitor()
        metrics = monitor.get_current_metrics()

        assert metrics["cpu"]["percent"] == 50.0
        assert metrics["cpu"]["count"] == 4
        assert metrics["memory"]["percent"] == 60.0
        assert metrics["disk"]["percent"] == 50.0
        assert metrics["process"]["memory_mb"] == 100.0
        assert metrics["timestamp"] == 1234567890.0

    @patch('src.utils.performance.psutil')
    def test_get_current_metrics_failure(self, mock_psutil):
        """测试获取性能指标失败"""
        mock_psutil.cpu_percent.side_effect = Exception("获取CPU信息失败")

        monitor = PerformanceMonitor()
        metrics = monitor.get_current_metrics()

        assert metrics == {}

    @patch('src.utils.performance.psutil')
    def test_set_monitoring_config(self, mock_psutil):
        """测试设置监控配置"""
        monitor = PerformanceMonitor()
        new_config = {"interval": 3.0, "new_key": "new_value"}

        monitor.set_monitoring_config(new_config)

        assert monitor.monitoring_config["interval"] == 3.0
        assert monitor.monitoring_config["new_key"] == "new_value"

    @patch('src.utils.performance.psutil')
    def test_get_monitoring_config(self, mock_psutil):
        """测试获取监控配置"""
        monitor = PerformanceMonitor()
        config = monitor.get_monitoring_config()

        assert isinstance(config, dict)
        assert "interval" in config

    @patch('src.utils.performance.psutil')
    def test_is_monitoring_active(self, mock_psutil):
        """测试监控活跃状态"""
        monitor = PerformanceMonitor()
        monitor.is_monitoring = True

        assert monitor.is_monitoring_active() is True

        monitor.is_monitoring = False
        assert monitor.is_monitoring_active() is False

    @patch('src.utils.performance.psutil')
    def test_get_metrics_history_length(self, mock_psutil):
        """测试获取指标历史记录长度"""
        monitor = PerformanceMonitor()
        monitor.metrics_history = [{"test": 1}, {"test": 2}]

        length = monitor.get_metrics_history_length()

        assert length == 2

    @patch('src.utils.performance.psutil')
    def test_get_average_metrics_empty_history(self, mock_psutil):
        """测试空历史记录的平均指标"""
        monitor = PerformanceMonitor()
        avg_metrics = monitor.get_average_metrics()

        assert avg_metrics == {}

    @patch('src.utils.performance.psutil')
    def test_get_peak_metrics_empty_history(self, mock_psutil):
        """测试空历史记录的峰值指标"""
        monitor = PerformanceMonitor()
        peak_metrics = monitor.get_peak_metrics()

        assert peak_metrics == {}


class TestLoggerManager:
    """LoggerManager类的单元测试"""

    def test_init_with_default_config(self):
        """测试默认配置初始化"""
        logger_manager = LoggerManager("test.log")

        assert logger_manager.log_file == "test.log"
        assert logger_manager.log_level == 20  # INFO level
        assert logger_manager.max_bytes == 10485760
        assert logger_manager.backup_count == 5

    def test_init_with_custom_config(self):
        """测试自定义配置初始化"""
        logger_manager = LoggerManager(
            log_file="custom.log",
            log_level="DEBUG",
            max_bytes=5242880,  # 5MB
            backup_count=3
        )

        assert logger_manager.log_file == "custom.log"
        assert logger_manager.log_level == 10  # DEBUG level
        assert logger_manager.max_bytes == 5242880
        assert logger_manager.backup_count == 3

    def test_get_logger_with_name(self):
        """测试获取指定名称的日志记录器"""
        logger_manager = LoggerManager("test.log")

        custom_logger = logger_manager.get_logger("custom_name")
        assert custom_logger.name == "custom_name"

    def test_get_logger_without_name(self):
        """测试获取默认日志记录器"""
        logger_manager = LoggerManager("test.log")

        default_logger = logger_manager.get_logger()
        # 验证logger不是None
        assert default_logger is not None

    def test_set_log_level(self):
        """测试设置日志级别"""
        logger_manager = LoggerManager("test.log")

        logger_manager.set_log_level("WARNING")
        assert logger_manager.logger.level == 30  # WARNING level

    def test_log_system_info(self):
        """测试记录系统信息（简化版本）"""
        logger_manager = LoggerManager("test.log")

        with patch.object(logger_manager.logger, 'info') as mock_info:
            logger_manager.log_system_info()
            mock_info.assert_called_once()

    def test_log_performance_metrics(self):
        """测试记录性能指标"""
        logger_manager = LoggerManager("test.log")

        metrics = {"cpu": 50.0, "memory": 60.0}
        with patch.object(logger_manager.logger, 'info') as mock_info:
            logger_manager.log_performance_metrics(metrics)
            mock_info.assert_called_once()

    def test_log_error_with_context(self):
        """测试记录错误及上下文"""
        logger_manager = LoggerManager("test.log")

        error = ValueError("测试错误")
        context = "测试上下文"
        with patch.object(logger_manager.logger, 'error') as mock_error:
            logger_manager.log_error_with_context(error, context)
            mock_error.assert_called_once()

    def test_cleanup_old_logs(self):
        """测试清理旧日志文件（仅验证方法存在）"""
        logger_manager = LoggerManager("test.log")
        # 只验证方法可以被调用，不测试具体实现
        assert hasattr(logger_manager, 'cleanup_old_logs')