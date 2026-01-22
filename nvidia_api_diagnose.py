#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NVIDIA API 诊断工具

帮助诊断 API 连接问题
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from openai import OpenAI


def print_header(text: str):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")


def check_env_vars():
    """检查环境变量"""
    print_header("1. 环境变量检查")

    api_key = os.getenv("NVIDIA_API_KEY")
    if api_key:
        print(f"  ✓ NVIDIA_API_KEY 已设置")
        print(f"    长度: {len(api_key)} 字符")
        print(f"    前缀: {api_key[:10]}...{api_key[-4:]}")
        if not api_key.startswith("nvapi-"):
            print(f"    ⚠ 警告: 密钥应以 'nvapi-' 开头")
    else:
        print(f"  ✗ NVIDIA_API_KEY 未设置")

    return api_key


def check_env_file():
    """检查 .env 文件"""
    print_header("2. .env 文件检查")

    env_paths = [
        project_root / ".env",
        Path("E:/code/桌面助手/.env"),
    ]

    api_key = None
    for p in env_paths:
        if p.exists():
            print(f"  ✓ 找到配置文件: {p}")
            with open(p, 'r', encoding='utf-8') as f:
                content = f.read()
                # 尝试提取标准 .env 格式 KEY=value
                import re
                pattern = r'NVIDIA_API_KEY\s*=\s*([^\s#]+)'
                match = re.search(pattern, content)
                if match:
                    api_key = match.group(1)
                    print(f"    格式: 标准 .env KEY=value")
                    print(f"    长度: {len(api_key)} 字符")
                    print(f"    前缀: {api_key[:10]}...{api_key[-4:]}")
                else:
                    print(f"    ⚠ 未找到 NVIDIA_API_KEY")

    return api_key


def test_api_connection(api_key: str, base_url: str = None):
    """测试 API 连接"""
    print_header("3. API 连接测试")

    if not api_key:
        print("  ✗ 没有 API 密钥，跳过连接测试")
        return False

    base_url = base_url or "https://integrate.api.nvidia.com/v1"

    try:
        client = OpenAI(api_key=api_key, base_url=base_url)

        print(f"  测试端点: {base_url}")
        print(f"  尝试连接 NVIDIA API...")

        # 简单的测试请求
        response = client.chat.completions.create(
            model="meta/llama-3.1-8b-instruct",  # 使用已知的小模型测试
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=5,
            timeout=30
        )

        content = response.choices[0].message.content
        print(f"  ✓ API 连接成功")
        print(f"    响应: {content}")
        return True

    except Exception as e:
        print(f"  ✗ API 连接失败")
        print(f"    错误: {e}")

        # 分析错误类型
        error_str = str(e).lower()
        if '401' in error_str or '403' in error_str:
            print(f"\n  ⚠ 诊断: API 密钥无效或已过期")
            print(f"    请访问 https://build.nvidia.com 获取新的 API 密钥")
        elif 'timeout' in error_str:
            print(f"\n  ⚠ 诊断: 请求超时")
            print(f"    请检查网络连接")
        elif '404' in error_str:
            print(f"\n  ⚠ 诊断: 模型不存在")

        return False


def check_available_models(api_key: str, base_url: str = None):
    """检查可用模型"""
    print_header("4. 可用模型检查")

    if not api_key:
        print("  ✗ 没有 API 密钥")
        return

    base_url = base_url or "https://integrate.api.nvidia.com/v1"

    # NVIDIA 已知可用的模型（截至2025年初）
    known_models = [
        "meta/llama-3.1-8b-instruct",
        "meta/llama-3.1-70b-instruct",
        "meta/llama-3.1-405b-instruct",
        "meta/llama-3.2-3b-instruct",
        "meta/llama-3.2-90b-vision-instruct",
        "deepseek-ai/deepseek-v3.2",
        "deepseek-ai/deepseek-r1",
        "z-ai/glm-4.7",
        "microsoft/phi-3-medium-128k-instruct",
    ]

    print(f"  已知模型列表 (共 {len(known_models)} 个):")
    for i, model in enumerate(known_models, 1):
        print(f"    {i}. {model}")

    print("\n  ⚠ 注意: 实际可用性取决于您的 API 密钥权限")
    print(f"  查看: https://build.nvidia.com/explore/discover")


def show_setup_instructions():
    """显示设置说明"""
    print_header("5. 设置说明")

    print("""
  获取 NVIDIA API 密钥:

  1. 访问 https://build.nvidia.com
  2. 注册/登录账号
  3. 进入 "API Keys" 页面
  4. 创建新的 API 密钥 (以 nvapi- 开头)

  配置 API 密钥 (任选一种方式):

  方式1 - 环境变量:
    Windows PowerShell:
      $env:NVIDIA_API_KEY="nvapi-xxxxxxxxxxxx"

    Windows CMD:
      set NVIDIA_API_KEY=nvapi-xxxxxxxxxxxx

    Linux/Mac:
      export NVIDIA_API_KEY="nvapi-xxxxxxxxxxxx"

  方式2 - .env 文件 (在项目根目录创建):
    "api_key": "nvapi-xxxxxxxxxxxx"

  方式3 - 暴露设置 (仅供测试):
    获取后直接在代码中指定:
      model = create_nvidia_model(api_key="nvapi-xxxxxxxxxxxx")
  """)


if __name__ == "__main__":
    print("="*60)
    print("  NVIDIA API 诊断工具")
    print("="*60)

    env_key = check_env_vars()
    file_key = check_env_file()

    api_key = env_key or file_key

    if api_key:
        test_api_connection(api_key)
        check_available_models(api_key)
    else:
        print_header("警告")
        print("  未找到有效的 API 密钥！")

    show_setup_instructions()

    print("\n" + "="*60)
    print("  诊断完成")
    print("="*60 + "\n")
