#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码格式化工具
自动格式化Python代码（black + isort）
"""

import subprocess
import sys
from pathlib import Path
from typing import List, Optional

# Ensure the hook_utils package is in the path
hook_utils_dir = Path(__file__).parent
if str(hook_utils_dir) not in sys.path:
    sys.path.insert(0, str(hook_utils_dir))


class CodeFormatter:
    """Python代码格式化器"""

    def __init__(self, line_length: int = 100, timeout: int = 30):
        """
        初始化代码格式化器

        Args:
            line_length: 最大行长度（默认100）
            timeout: 命令超时时间（秒，默认30）
        """
        self.line_length = line_length
        self.timeout = timeout

    def _run_command(
        self,
        cmd: List[str],
        cwd: Optional[Path] = None,
        check: bool = True
    ) -> subprocess.CompletedProcess:
        """
        运行命令

        Args:
            cmd: 命令列表
            cwd: 工作目录
            check: 是否检查返回码

        Returns:
            命令执行结果
        """
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=cwd,
                timeout=self.timeout,
                check=check
            )
            return result
        except subprocess.TimeoutExpired:
            print(f"⚠️ 命令超时（{self.timeout}秒）: {' '.join(cmd)}")
            raise
        except subprocess.CalledProcessError as e:
            print(f"⚠️ 命令执行失败: {' '.join(cmd)}")
            print(f"  错误: {e.stderr}")
            raise
        except FileNotFoundError:
            print(f"⚠️ 命令不存在: {cmd[0]}")
            print("  请确保已安装相关工具（pip install black isort flake8）")
            raise

    def format_python_files(self, files: Optional[List[Path]] = None) -> bool:
        """
        格式化Python文件

        Args:
            files: 要格式化的文件列表，None表示格式化src/目录下所有文件

        Returns:
            是否成功格式化
        """
        try:
            # 确定要格式化的文件
            if files is None:
                # 默认格式化src/目录
                project_root = Path(__file__).parent.parent.parent
                src_dir = project_root / "src"
                if not src_dir.exists():
                    print(f"⚠️ src目录不存在: {src_dir}")
                    return False
                files = [src_dir]
            else:
                # 过滤出Python文件
                files = [f for f in files if f.suffix == ".py"]
                if not files:
                    print("⚠️ 没有Python文件需要格式化")
                    return False

            print(f"📝 开始格式化 {len(files)} 个文件/目录...")

            # 1. 使用black格式化
            print("  - 运行 black...")
            self._run_command([
                sys.executable, "-m", "black",
                "--line-length", str(self.line_length),
                "--quiet",
            ] + [str(f) for f in files])

            # 2. 使用isort排序导入
            print("  - 运行 isort...")
            self._run_command([
                sys.executable, "-m", "isort",
                "--profile", "black",
                "--line-length", str(self.line_length),
                "--quiet",
            ] + [str(f) for f in files])

            print("✅ 代码格式化完成")
            return True

        except Exception as e:
            print(f"⚠️ 代码格式化失败: {e}")
            print("  继续执行（格式化失败不阻塞）")
            return False

    def lint_python_files(self, files: Optional[List[Path]] = None) -> bool:
        """
        检查Python代码（非阻塞）

        Args:
            files: 要检查的文件列表，None表示检查src/目录

        Returns:
            是否通过检查
        """
        try:
            # 确定要检查的文件
            if files is None:
                project_root = Path(__file__).parent.parent.parent
                src_dir = project_root / "src"
                if not src_dir.exists():
                    return True
                files = [src_dir]
            else:
                files = [f for f in files if f.suffix == ".py"]
                if not files:
                    return True

            print(f"🔍 检查代码质量（flake8）...")

            # 运行flake8（非阻塞，仅报告）
            result = self._run_command([
                sys.executable, "-m", "flake8",
                "--max-line-length", str(self.line_length),
                "--extend-ignore", "E203,E266,W503",
            ] + [str(f) for f in files], check=False)

            if result.returncode == 0:
                print("✅ 代码检查通过")
                return True
            else:
                print("⚠️ 代码检查发现问题（非阻塞）:")
                # 打印前10行错误
                lines = result.stdout.strip().split("\n")[:10]
                for line in lines:
                    print(f"  {line}")
                if len(result.stdout.strip().split("\n")) > 10:
                    print(f"  ... 还有更多")
                return False

        except Exception as e:
            print(f"⚠️ 代码检查失败: {e}")
            print("  继续执行（检查失败不阻塞）")
            return False


# 便捷函数
def format_python_files(files=None) -> bool:
    """格式化Python文件便捷函数"""
    return CodeFormatter().format_python_files(files)


def lint_python_files(files=None) -> bool:
    """检查Python文件便捷函数"""
    return CodeFormatter().lint_python_files(files)


if __name__ == "__main__":
    # 测试代码格式化器
    print("测试代码格式化器...")

    formatter = CodeFormatter()

    print("\n1. 测试格式化src/目录...")
    success = formatter.format_python_files()
    print(f"  结果: {'成功' if success else '失败'}")

    print("\n2. 测试检查代码质量...")
    success = formatter.lint_python_files()
    print(f"  结果: {'通过' if success else '发现问题'}")

    print("\n测试完成！")
