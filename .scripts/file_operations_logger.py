#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code PostToolUse Hook
记录文件操作用于审计和统计
"""

import json
import os
from datetime import datetime
from pathlib import Path

LOG_FILE = ".claude/file_operations.log"
MAX_LOG_SIZE = 10000  # 10KB

def log_operation(operation, details):
    """记录文件操作"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "operation": operation,
        "details": details
    }

    # 确保日志目录存在
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

    # 追加日志
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')

    # 轮转日志（避免过大）
    if os.path.exists(LOG_FILE):
        size = os.path.getsize(LOG_FILE)
        if size > MAX_LOG_SIZE:
            rotate_log()

def rotate_log():
    """轮转日志文件"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    archive_name = f"{LOG_FILE}.{timestamp}.bak"

    try:
        os.rename(LOG_FILE, archive_name)
        print(f"📝 日志已轮转到: {archive_name}")
    except OSError as e:
        print(f"⚠️  日志轮转失败: {e}")

def get_operation_stats():
    """获取操作统计"""
    if not os.path.exists(LOG_FILE):
        return {}

    stats = {
        "Read": 0,
        "Write": 0,
        "Edit": 0,
        "Glob": 0,
        "Grep": 0,
        "Bash": 0
    }

    try:
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    op = entry.get("operation", "")
                    if op in stats:
                        stats[op] += 1
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f"⚠️  读取日志失败: {e}")

    return stats

def main():
    """主函数"""
    # 从环境变量或参数获取操作信息
    # 注意：这只是一个示例框架
    # 实际使用时需要根据Claude Code提供的上下文信息调整

    # 示例：记录一次Write操作
    # log_operation("Write", {"file": "example.py", "lines": 10})

    # 显示统计信息
    stats = get_operation_stats()
    if any(stats.values()):
        print("📊 当前会话操作统计:")
        for op, count in stats.items():
            if count > 0:
                print(f"  {op}: {count} 次")

if __name__ == "__main__":
    main()