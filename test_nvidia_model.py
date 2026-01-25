#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 NVIDIA 模型是否正常工作
"""

import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.model.config_loader import model_config_loader
from src.model.model_factory import create_model

print("=" * 60)
print("NVIDIA 模型测试")
print("=" * 60)

try:
    # 获取模型配置
    model_type = model_config_loader.get_model_type()
    print(f"模型类型: {model_type}")

    model_config = model_config_loader.get_model_config(model_type)
    print(f"模型配置: {model_config.get('model', 'unknown')}")

    # 创建模型实例
    print("\n正在创建模型实例...")
    model = create_model(model_type, model_config)
    print("✅ 模型创建成功")

    # 测试 generate_response
    print("\n测试 generate_response...")
    response = model.generate_response("你好", context={}, stream_callback=None)
    print(f"✅ 响应: {response[:100]}...")

    print("\n" + "=" * 60)
    print("🎉 NVIDIA 模型测试成功！")
    print("=" * 60)

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
