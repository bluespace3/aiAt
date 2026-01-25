#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code PostToolUse Hook
在写入Python文件后自动检查代码质量
"""

import subprocess
import sys
import os
from pathlib import Path

def get_modified_python_files():
    """获取修改过的Python文件"""
    try:
        # 检查暂存区和工作目录的Python文件
        result = subprocess.run([
            'git', 'diff', '--name-only', 'HEAD'
        ], capture_output=True, text=True)

        files = []
        for line in result.stdout.strip().split('\n'):
            if line.endswith('.py') and os.path.exists(line):
                files.append(line)

        return files
    except:
        return []

def check_syntax(file_path):
    """检查Python语法"""
    try:
        result = subprocess.run([
            sys.executable, '-m', 'py_compile', file_path
        ], capture_output=True, text=True)

        if result.returncode != 0:
            print(f"❌ 语法错误 ({file_path}):")
            print(result.stderr)
            return False
        return True
    except Exception as e:
        print(f"⚠️  语法检查失败 ({file_path}): {e}")
        return False

def check_style(file_path):
    """使用flake8检查代码风格（如果可用）"""
    try:
        result = subprocess.run([
            'flake8', file_path,
            '--max-line-length=100',
            '--ignore=E203,W503'
        ], capture_output=True, text=True, timeout=10)

        if result.stdout.strip():
            print(f"📝 代码风格建议 ({file_path}):")
            print(result.stdout)
            return False
        return True
    except FileNotFoundError:
        # flake8未安装，跳过
        return True
    except subprocess.TimeoutExpired:
        print(f"⚠️  代码风格检查超时 ({file_path})")
        return True
    except Exception as e:
        print(f"⚠️  风格检查失败 ({file_path}): {e}")
        return True

def check_security(file_path):
    """简单的安全检查"""
    security_issues = []

    # 读取文件内容
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 检查常见安全问题
        dangerous_patterns = [
            ('eval(', '使用eval()可能导致代码注入'),
            ('exec(', '使用exec()可能导致代码注入'),
            ('pickle.loads(', '使用pickle可能不安全'),
            ('shell=True', 'shell=True可能存在命令注入风险'),
        ]

        for pattern, warning in dangerous_patterns:
            if pattern in content:
                security_issues.append(f"  - {warning}")

        if security_issues:
            print(f"🔒 安全检查 ({file_path}):")
            for issue in security_issues:
                print(issue)
            return False
        return True
    except Exception as e:
        print(f"⚠️  安全检查失败 ({file_path}): {e}")
        return True

def main():
    """主函数"""
    files = get_modified_python_files()

    if not files:
        # 没有修改的Python文件
        sys.exit(0)

    print(f"\n🔍 检查 {len(files)} 个Python文件...")

    all_ok = True
    for file_path in files:
        print(f"\n📄 {file_path}")

        # 语法检查（必须通过）
        if not check_syntax(file_path):
            all_ok = False
            continue

        # 代码风格检查（可选）
        check_style(file_path)

        # 安全检查（警告）
        check_security(file_path)

    if all_ok:
        print("\n✅ 所有检查通过")
    else:
        print("\n⚠️  发现问题，请检查上述错误")

    sys.exit(0 if all_ok else 1)

if __name__ == "__main__":
    main()