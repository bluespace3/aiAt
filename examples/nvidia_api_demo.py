#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NVIDIA API 使用示例

演示如何使用 NVIDIAModel 进行对话和屏幕分析。
"""

import os
import sys

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.model.nvidia_model import NVIDIAModel, create_nvidia_model
from src.model.model_factory import ModelFactory, create_model


def demo_basic_chat():
    """演示基本对话功能"""
    print("\n=== 基本对话示例 ===\n")

    # 创建模型实例
    model = create_nvidia_model()

    # 发送消息
    prompt = "你好！请用一句话简单介绍一下你自己。"
    print(f"用户: {prompt}")

    response = model.generate_response(prompt)
    print(f"AI: {response}\n")

    # 获取参数信息
    print("当前参数:")
    for key, value in model.get_parameters().items():
        print(f"  {key}: {value}")


def demo_streaming_chat():
    """演示流式输出"""
    print("\n=== 流式输出示例 ===\n")

    model = create_nvidia_model(enable_stream=True)

    prompt = "请用三个要点介绍Python的特点。"
    print(f"用户: {prompt}")
    print("AI: ", end="", flush=True)

    def stream_callback(content: str, reasoning: str = None):
        """流式回调函数"""
        if reasoning:
            print(f"[思考] {reasoning}", end="", flush=True)
        if content:
            print(content, end="", flush=True)

    response = model.generate_response(prompt, stream_callback=stream_callback)
    print("\n")


def demo_thinking_mode():
    """演示思考模式"""
    print("\n=== 思考模式示例 ===\n")

    model = create_nvidia_model(
        enable_stream=True,
        enable_thinking=True
    )

    prompt = "分析一下：为什么1+1=2？"
    print(f"用户: {prompt}")
    print("AI思考过程:\n")

    def thinking_callback(content: str, reasoning: str = None):
        if reasoning:
            print(reasoning, end="", flush=True)
        if content:
            print("\n\n最终答案:\n" + content)

    response = model.generate_response(prompt, stream_callback=thinking_callback)
    print("\n")


def demo_context_history():
    """演示对话历史管理"""
    print("\n=== 对话历史示例 ===\n")

    model = create_model("nvidia")

    # 进行多次对话
    conversations = [
        "我叫小明",
        "你记得我的名字吗？",
        "我的职业是什么？"  # 故意问一个没有答案的问题
    ]

    for prompt in conversations:
        print(f"用户: {prompt}")
        response = model.generate_response(prompt)
        print(f"AI: {response}\n")

    # 查看历史记录
    print(f"对话历史条数: {len(model.get_context_history())}")
    print(f"历史记录:")
    for msg in model.get_context_history():
        print(f"  {msg['role']}: {msg['content'][:50]}...")

    # 清空历史
    print("\n清空对话历史...")
    model.clear_context()
    print(f"清空后历史条数: {len(model.get_context_history())}")


def demo_screen_analysis():
    """演示屏幕内容分析"""
    print("\n=== 屏幕内容分析示例 ===\n")

    model = create_model("nvidia")

    # 模拟屏幕内容
    screen_text = """
    Google Chrome
    搜索框: 如何学习Python编程
    推荐结果:
    - Python官方文档
    - Python教程 - 廖雪峰
    - Python入门教程
    """

    ui_elements = ["搜索框", "链接", "按钮"]

    print("屏幕内容:")
    print(screen_text)

    analysis = model.analyze_screen_content(screen_text, ui_elements)
    print("\n分析结果:")
    print(f"  场景类型: {analysis['scene_type']}")
    print(f"  建议操作: {analysis['suggested_action']}")
    print(f"  AI分析: {analysis['ai_analysis'][:100]}...")


def demo_model_switching():
    """演示模型切换"""
    print("\n=== 模型切换示例 ===\n")

    model = create_nvidia_model(model="z-ai/glm4.7")

    # 查看可用模型
    print("可用模型:")
    for i, m in enumerate(model.get_available_models(), 1):
        current = " [当前]" if m == model.get_parameters()["model"] else ""
        print(f"  {i}. {m}{current}")

    # 切换模型
    print("\n切换到 deepseek-ai/deepseek-v3.2...")
    model.switch_model("deepseek-ai/deepseek-v3.2")

    print(f"当前模型: {model.get_parameters()['model']}")


def demo_parameters():
    """演示参数设置"""
    print("\n=== 参数设置示例 ===\n")

    model = create_nvidia_model()

    print("初始参数:")
    for key, value in model.get_parameters().items():
        print(f"  {key}: {value}")

    # 修改参数
    print("\n修改参数...")
    model.set_parameters(
        temperature=0.5,
        max_tokens=1024,
        top_p=0.8
    )

    print("修改后参数:")
    for key, value in model.get_parameters().items():
        print(f"  {key}: {value}")


def main():
    """主函数"""
    print("=" * 60)
    print("NVIDIA API 使用示例")
    print("=" * 60)

    # 设置日志级别
    import logging
    logging.basicConfig(level=logging.INFO)

    demos = [
        ("基本对话", demo_basic_chat),
        ("流式输出", demo_streaming_chat),
        ("思考模式", demo_thinking_mode),
        ("对话历史", demo_context_history),
        ("屏幕分析", demo_screen_analysis),
        ("模型切换", demo_model_switching),
        ("参数设置", demo_parameters),
    ]

    print("\n请选择演示示例:")
    for i, (name, _) in enumerate(demos, 1):
        print(f"  {i}. {name}")
    print("  0. 全部运行")
    print("  q. 退出")

    choice = input("\n请输入选择: ").strip()

    if choice.lower() == 'q':
        return

    try:
        if choice == '0':
            for name, demo_func in demos:
                try:
                    demo_func()
                except Exception as e:
                    print(f"\n错误: {e}\n")
        else:
            idx = int(choice) - 1
            if 0 <= idx < len(demos):
                demos[idx][1]()
            else:
                print("无效选择")

    except KeyboardInterrupt:
        print("\n\n演示已取消")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
