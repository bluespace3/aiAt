#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code SessionStart Hook
在会话开始时检查项目状态和环境
"""

import subprocess
import sys
import os
from pathlib import Path

def check_git_status():
    """检查Git状态"""
    try:
        result = subprocess.run(['git', 'status', '--short'],
                              capture_output=True, text=True)
        if result.stdout.strip():
            lines = result.stdout.strip().split('\n')
            modified = len([l for l in lines if l.strip()])
            print(f"📊 Git状态: {modified} 个文件有更改")
            return True
        return False
    except:
        return False

def check_virtual_env():
    """检查虚拟环境"""
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )

    if in_venv:
        print(f"✅ 虚拟环境: {sys.prefix}")
        return True
    else:
        print("⚠️  未检测到虚拟环境")
        return False

def check_dependencies():
    """检查关键依赖"""
    required_packages = ['pytest', 'flet']
    missing = []

    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)

    if missing:
        print(f"⚠️  缺少依赖: {', '.join(missing)}")
        return False
    else:
        print("✅ 关键依赖已安装")
        return True

def show_project_info():
    """显示项目信息"""
    project_root = Path.cwd()

    print(f"\n📁 项目: {project_root.name}")
    print(f"📍 路径: {project_root}")

    # 检查README
    readme_files = ['README.md', 'readme.md', 'README.txt']
    for readme in readme_files:
        readme_path = project_root / readme
        if readme_path.exists():
            print(f"📖 文档: {readme}")
            break

def main():
    """主函数"""
    print("=" * 50)
    print("🚀 Claude Code 会话开始")
    print("=" * 50)

    show_project_info()
    check_git_status()
    check_virtual_env()
    check_dependencies()

    print("=" * 50)
    print("✅ 环境检查完成，开始工作！")
    print("=" * 50)

if __name__ == "__main__":
    main()