#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试 - 验证 .env 密钥加载
"""

import sys
import os
from pathlib import Path
import re

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("="*50)
print("  .env 密钥加载测试")
print("="*50)

# 模拟模型代码中的密钥加载逻辑
def load_api_key_from_config() -> str:
    """模拟 NVIDIAModel._load_api_key_from_config"""
    possible_config_paths = [
        os.path.join(project_root, "src/.env"),
        os.path.join(project_root, ".env"),
    ]

    for config_path in possible_config_paths:
        if os.path.exists(config_path):
            print(f"\n找到配置文件: {config_path}")
            with open(config_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"文件内容:\n{content}\n")

                # 标准格式解析
                pattern = r'NVIDIA_API_KEY\s*=\s*([^\s#]+)'
                match = re.search(pattern, content)
                if match:
                    key_value = match.group(1)
                    if key_value.startswith("nvapi-"):
                        print(f"✓ 使用标准格式解析成功")
                        print(f"  密钥长度: {len(key_value)}")
                        print(f"  密钥前缀: {key_value[:10]}...{key_value[-4:]}")
                        return key_value
                    else:
                        print(f"✗ 密钥不以 'nvapi-' 开头")
                else:
                    print(f"✗ 未找到 NVIDIA_API_KEY 配置")
    return None

# 测试加载
api_key = load_api_key_from_config()

if api_key:
    print(f"\n✓ 密钥加载成功！")

    # 尝试使用密钥创建 OpenAI 客户端
    try:
        from openai import OpenAI

        print("\n测试 OpenAI 客户端创建...")
        client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key,
            timeout=30
        )

        print("✓ 客户端创建成功")

        # 简单测试请求
        print("\n测试 API 连接...")
        response = client.chat.completions.create(
            model="meta/llama-3.1-8b-instruct",
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=5,
            timeout=30
        )

        content = response.choices[0].message.content
        print(f"✓ API 响应: {content}")

    except Exception as e:
        print(f"✗ API 调用失败: {e}")
else:
    print(f"\n✗ 密钥加载失败")

print("\n" + "="*50)
