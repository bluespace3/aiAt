#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
路径解析助手
用于从.scripts目录解析项目路径和导入src模块
"""

import os
import sys
from pathlib import Path


def get_script_dir() -> Path:
    """获取当前脚本所在目录（.scripts/hook_utils）"""
    # 从__file__获取当前脚本路径
    script_path = Path(__file__).resolve()
    # script_path 是 .../.scripts/hook_utils/path_helper.py
    # 我们需要返回 .../.scripts
    return script_path.parent.parent


def resolve_project_path() -> Path:
    """
    解析项目根目录路径
    假设.hook_utils在.scripts目录下，.scripts在项目根目录下
    """
    script_dir = get_script_dir()
    # .scripts的父目录就是项目根目录
    return script_dir.parent


def get_src_path() -> Path:
    """获取src目录路径"""
    project_root = resolve_project_path()
    return project_root / "src"


def add_src_to_path() -> bool:
    """
    将src目录添加到Python路径
    返回是否成功添加
    """
    src_path = get_src_path()
    if src_path.exists() and str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))
        return True
    return False


def import_src_module(module_name: str):
    """
    导入src目录下的模块

    Args:
        module_name: 模块名（如 'voice.tts'）

    Returns:
        模块对象，失败返回None
    """
    try:
        # 确保src在路径中
        src_path = get_src_path()
        src_str = str(src_path)

        # 只添加一次
        if src_str not in sys.path:
            sys.path.insert(0, src_str)

        # 使用importlib来正确处理模块导入
        import importlib
        return importlib.import_module(module_name)
    except ImportError as e:
        print(f"⚠️ 无法导入模块 {module_name}: {e}")
        return None


# 初始化时自动添加src到路径
add_src_to_path()
