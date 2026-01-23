#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
性能监控模块 - 监控CPU、内存、磁盘等系统资源
"""

import logging
import psutil
import threading
import time
from typing import Dict, Optional, Callable

from ..config.defaults import PerformanceDefaults

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """性能监控器类"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.is_monitoring = False
        self.monitoring_thread = None
        self.metrics_callback = None

        # 监控配置 - 使用配置常量
        self.monitoring_config = {
            "interval": self.config.get("interval", PerformanceDefaults.MONITORING_INTERVAL),
            "cpu_threshold": self.config.get("cpu_threshold", PerformanceDefaults.CPU_THRESHOLD),
            "memory_threshold": self.config.get("memory_threshold", PerformanceDefaults.MEMORY_THRESHOLD),
            "disk_threshold": self.config.get("disk_threshold", PerformanceDefaults.DISK_THRESHOLD),
            "enable_alerts": self.config.get("enable_alerts", True)
        }

        # 性能指标历史
        self.metrics_history = []

        # 跟踪当前活跃的告警状态，避免重复告警
        self.active_alerts = {
            "cpu": False,
            "memory": False,
            "disk": False
        }

    def start_monitoring(self, callback: Callable[[Dict], None] = None):
        """
        开始性能监控

        Args:
            callback: 性能指标回调函数
        """
        if self.is_monitoring:
            logger.warning("性能监控已经在运行中")
            return

        self.metrics_callback = callback
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            daemon=True
        )
        self.monitoring_thread.start()
        logger.info("性能监控已启动")

    def stop_monitoring(self):
        """停止性能监控"""
        if not self.is_monitoring:
            return

        self.is_monitoring = False
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=2)
        logger.info("性能监控已停止")

    def _monitoring_loop(self):
        """监控循环"""
        while self.is_monitoring:
            try:
                metrics = self.get_current_metrics()
                self.metrics_history.append(metrics)

                # 保持历史记录长度合理 - 使用配置常量
                if len(self.metrics_history) > PerformanceDefaults.METRICS_HISTORY_MAX_LENGTH:
                    self.metrics_history = self.metrics_history[
                        -PerformanceDefaults.METRICS_HISTORY_DEFAULT_KEEP:
                    ]

                # 检查是否需要发出警报
                if self.monitoring_config["enable_alerts"]:
                    self._check_alerts(metrics)

                # 调用回调函数
                if self.metrics_callback:
                    self.metrics_callback(metrics)

                # 等待下一个监控周期
                interval = self.monitoring_config["interval"]
                time.sleep(interval)

            except Exception as e:
                logger.error(f"性能监控循环错误: {e}")
                time.sleep(1)

    def get_current_metrics(self) -> Dict:
        """
        获取当前性能指标

        Returns:
            性能指标字典
        """
        try:
            # CPU使用率
            cpu_percent = psutil.cpu_percent(interval=0.1)
            cpu_count = psutil.cpu_count()

            # 内存使用情况
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_available = memory.available
            memory_total = memory.total

            # 磁盘使用情况
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            disk_free = disk.free

            # 进程信息
            process = psutil.Process()
            process_memory = process.memory_info().rss / 1024 / 1024  # MB
            process_cpu = process.cpu_percent(interval=0.1)

            metrics = {
                "timestamp": time.time(),
                "cpu": {
                    "percent": cpu_percent,
                    "count": cpu_count
                },
                "memory": {
                    "percent": memory_percent,
                    "available_mb": memory_available / 1024 / 1024,
                    "total_mb": memory_total / 1024 / 1024
                },
                "disk": {
                    "percent": disk_percent,
                    "free_gb": disk_free / 1024 / 1024 / 1024
                },
                "process": {
                    "memory_mb": process_memory,
                    "cpu_percent": process_cpu
                }
            }

            logger.debug(f"性能指标: CPU={cpu_percent:.1f}%, Memory={memory_percent:.1f}%, "
                        f"Disk={disk_percent:.1f}%, Process Memory={process_memory:.1f}MB")

            return metrics

        except Exception as e:
            logger.error(f"获取性能指标失败: {e}")
            return {}

    def _check_alerts(self, metrics: Dict):
        """检查是否需要发出警报"""
        cpu_threshold = self.monitoring_config["cpu_threshold"]
        memory_threshold = self.monitoring_config["memory_threshold"]
        disk_threshold = self.monitoring_config["disk_threshold"]

        # CPU使用率警报
        cpu_percent = metrics.get("cpu", {}).get("percent", 0)
        if cpu_percent > cpu_threshold:
            if not self.active_alerts["cpu"]:
                logger.warning(f"性能警报: CPU使用率过高: {cpu_percent:.1f}% > {cpu_threshold}%")
                self.active_alerts["cpu"] = True
        else:
            if self.active_alerts["cpu"]:
                logger.info("性能告警解除: CPU使用率已恢复正常")
                self.active_alerts["cpu"] = False

        # 内存使用率警报
        memory_percent = metrics.get("memory", {}).get("percent", 0)
        if memory_percent > memory_threshold:
            if not self.active_alerts["memory"]:
                logger.warning(f"性能警报: 内存使用率过高: {memory_percent:.1f}% > {memory_threshold}%")
                self.active_alerts["memory"] = True
        else:
            if self.active_alerts["memory"]:
                logger.info("性能告警解除: 内存使用率已恢复正常")
                self.active_alerts["memory"] = False

        # 磁盘使用率警报
        disk_percent = metrics.get("disk", {}).get("percent", 0)
        if disk_percent > disk_threshold:
            if not self.active_alerts["disk"]:
                logger.warning(f"性能警报: 磁盘使用率过高: {disk_percent:.1f}% > {disk_threshold}%")
                self.active_alerts["disk"] = True
        else:
            if self.active_alerts["disk"]:
                logger.info("性能告警解除: 磁盘使用率已恢复正常")
                self.active_alerts["disk"] = False

    def get_average_metrics(self, last_n: int = 10) -> Dict:
        """
        获取最近N次的平均性能指标

        Args:
            last_n: 最近N次的指标

        Returns:
            平均性能指标字典
        """
        if not self.metrics_history:
            return {}

        recent_metrics = self.metrics_history[-last_n:]
        if not recent_metrics:
            return {}

        avg_metrics = {}
        for key in recent_metrics[0].keys():
            if key == "timestamp":
                continue
            if isinstance(recent_metrics[0][key], dict):
                avg_metrics[key] = {}
                for sub_key in recent_metrics[0][key].keys():
                    values = [m[key][sub_key] for m in recent_metrics if key in m and sub_key in m[key]]
                    avg_metrics[key][sub_key] = sum(values) / len(values) if values else 0
            else:
                values = [m[key] for m in recent_metrics if key in m]
                avg_metrics[key] = sum(values) / len(values) if values else 0

        return avg_metrics

    def get_peak_metrics(self) -> Dict:
        """获取峰值性能指标"""
        if not self.metrics_history:
            return {}

        peak_metrics = {}
        for key in self.metrics_history[0].keys():
            if key == "timestamp":
                continue
            if isinstance(self.metrics_history[0][key], dict):
                peak_metrics[key] = {}
                for sub_key in self.metrics_history[0][key].keys():
                    values = [m[key][sub_key] for m in self.metrics_history if key in m and sub_key in m[key]]
                    peak_metrics[key][sub_key] = max(values) if values else 0
            else:
                values = [m[key] for m in self.metrics_history if key in m]
                peak_metrics[key] = max(values) if values else 0

        return peak_metrics

    def set_monitoring_config(self, config: dict):
        """设置监控配置"""
        self.monitoring_config.update(config)
        logger.info(f"性能监控配置已更新: {config}")

    def get_monitoring_config(self) -> dict:
        """获取监控配置"""
        return self.monitoring_config.copy()

    def is_monitoring_active(self) -> bool:
        """检查监控是否活跃"""
        return self.is_monitoring

    def get_metrics_history_length(self) -> int:
        """获取性能指标历史记录长度"""
        return len(self.metrics_history)

    def cleanup(self):
        """清理资源"""
        self.stop_monitoring()
        self.metrics_history.clear()