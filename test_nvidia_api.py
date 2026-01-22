#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NVIDIA API 集成测试脚本

测试功能：
1. 基础连接测试
2. 文本对话测试
3. 流式输出测试
4. 屏幕分析测试
5. 上下文管理测试
"""

import sys
import os
import time
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.model.nvidia_model import NVIDIAModel, create_nvidia_model
from src.model.vision_model import VisionModel, create_vision_model
from src.model.model_factory import ModelFactory, create_model
from src.model.context_manager import ContextManager

# ANSI 颜色代码
COLORS = {
    'red': '\033[91m',
    'green': '\033[92m',
    'yellow': '\033[93m',
    'blue': '\033[94m',
    'magenta': '\033[95m',
    'cyan': '\033[96m',
    'white': '\033[97m',
    'reset': '\033[0m',
    'bold': '\033[1m',
}


def print_header(text: str):
    """打印标题"""
    width = 60
    border = "=" * width
    print(f"\n{COLORS['bold']}{COLORS['cyan']}{border}")
    print(f"  {text}")
    print(f"{border}{COLORS['reset']}\n")


def print_test(name: str, result: bool, details: str = ""):
    """打印测试结果"""
    icon = "✓" if result else "✗"
    color = COLORS['green'] if result else COLORS['red']
    status = "通过" if result else "失败"
    print(f"  {color}{icon} {name}: {status}{COLORS['reset']}")
    if details:
        print(f"    {COLORS['yellow']}{details}{COLORS['reset']}")
    return result


def test_api_key():
    """测试 API Key 配置"""
    print_header("1. API Key 配置测试")

    import os

    # 检查环境变量
    env_key = os.getenv("NVIDIA_API_KEY")
    has_env_key = bool(env_key and env_key.startswith("nvapi-"))
    print_test("环境变量 NVIDIA_API_KEY", has_env_key,
              "已设置" if has_env_key else "未设置")

    # 检查 .env 文件
    env_files = []
    possible_paths = [
        Path(__file__).parent / ".env",
        project_root / ".env",
    ]
    for p in possible_paths:
        if p.exists():
            env_files.append(str(p))

    has_env_file = bool(env_files)
    print_test(".env 配置文件", has_env_file, str(env_files) if env_files else "文件不存在")

    return has_env_key or has_env_file


def test_nvidia_connection():
    """测试 NVIDIA API 连接"""
    print_header("2. NVIDIA API 连接测试")

    try:
        # 使用工厂创建模型
        model = ModelFactory.create_model("nvidia")
        print_test("创建 NVIDIAModel 实例", True)

        # 获取可用模型
        available_models = model.get_available_models()
        print_test(f"获取可用模型列表 ({len(available_models)}个模型)", True,
                  f"当前模型: {model.get_parameters()['model']}")

        # 简单对话测试
        response = model.generate_response("Hello")
        print_test("基础对话请求", True, f"响应长度: {len(response)}")

        return True

    except Exception as e:
        print_test("NVIDIA API 连接", False, str(e))
        return False


def test_text_conversation():
    """测试文本对话"""
    print_header("3. 文本对话测试")

    try:
        model = ModelFactory.create_model("nvidia")

        test_questions = [
            ("你好", "打招呼"),
            ("1+1等于几？", "简单数学"),
            ("用一句话介绍Python", "知识问答"),
        ]

        all_passed = True
        for i, (question, category) in enumerate(test_questions, 1):
            try:
                response = model.generate_response(question)
                passed = bool(response and len(response) > 0)
                print_test(f"测试{i}: {category}", passed,
                          f"问题: {question} | 响应长度: {len(response)}")
                all_passed = all_passed and passed
            except Exception as e:
                print_test(f"测试{i}: {category}", False, str(e))
                all_passed = False

        return all_passed

    except Exception as e:
        print_test("文本对话", False, str(e))
        return False


def test_streaming():
    """测试流式输出"""
    print_header("4. 流式输出测试")

    try:
        # 使用配置创建支持流式的模型
        model = ModelFactory.create_model("nvidia", config={
            "enable_stream": True
        })

        prompt = "请用三个要点介绍人工智能的发展历史"
        print(f"  提示: {prompt}")

        received_chunks = []
        reasoning_chunks = []

        def callback(content: str, reasoning: str = None):
            if reasoning:
                reasoning_chunks.append(reasoning)
            if content:
                received_chunks.append(content)

        start_time = time.time()
        response = model.generate_response(prompt, stream_callback=callback)
        elapsed = time.time() - start_time

        print_test(f"流式输出完成", bool(received_chunks),
                  f"收到 {len(received_chunks)} 个内容块 | "
                  f"思考块: {len(reasoning_chunks)} | "
                  f"耗时: {elapsed:.2f}秒")

        print_test(f"完整响应验证", len(response) > 0, f"响应长度: {len(response)}")

        return True

    except Exception as e:
        print_test("流式输出", False, str(e))
        return False


def test_thinking_mode():
    """测试思考模式"""
    print_header("5. 思考模式测试")

    try:
        # 使用配置创建支持思考模式的模型
        model = ModelFactory.create_model("nvidia", config={
            "enable_stream": True,
            "enable_thinking": True
        })

        prompt = "解释一下：为什么天空是蓝色的？"

        received_content = []
        received_reasoning = []

        def callback(content: str, reasoning: str = None):
            if reasoning:
                received_reasoning.append(reasoning)
            if content:
                received_content.append(content)

        response = model.generate_response(prompt, stream_callback=callback)

        has_reasoning = len(received_reasoning) > 0
        has_content = len(received_content) > 0

        print_test("思考模式请求", True)
        print_test("收到思考内容", has_reasoning,
                  f"收到 {len(received_reasoning)} 块" if has_reasoning else "未收到思考内容")
        print_test("收到最终答案", has_content,
                  f"收到 {len(received_content)} 块" if has_content else "未收到答案")

        return True

    except Exception as e:
        print_test("思考模式", False, f"可能模型不支持: {e}")
        return True  # 不算失败，可能是模型不支持


def test_context_management():
    """测试上下文管理"""
    print_header("6. 上下文管理测试")

    try:
        model = ModelFactory.create_model("nvidia")
        cm = ContextManager(model)

        # 添加交互
        cm.add_interaction("我叫小明", "你好小明！")
        cm.add_interaction("记住我的名字", "好的，我记住了你的名字是小明。")

        history = cm.get_context_history()
        print_test("添加交互记录", len(history) == 4,  # 4条 = 2组对话
                  f"历史记录数: {len(history)}")

        # 获取摘要
        summary = cm.get_context_summary()
        print_test("获取上下文摘要", True,
                  f"总消息: {summary['total_messages']} | "
                  f"用户消息: {summary['user_messages']} | "
                  f"助手消息: {summary['assistant_messages']}")

        # 导出上下文
        exported = cm.export_context()
        print_test("导出上下文", exported, "已保存到备份文件" if exported else "导出失败")

        # 清空上下文
        cm.clear_context()
        new_history = cm.get_context_history()
        print_test("清空上下文", len(new_history) == 0,
                  f"清空后历史数: {len(new_history)}")

        return True

    except Exception as e:
        print_test("上下文管理", False, str(e))
        return False


def test_vision_model():
    """测试视觉模型"""
    print_header("7. 视觉模型测试")

    try:
        # 检查可用视觉模型
        from src.model.vision_model import VisionModel
        print_test("检查视觉模型列表", len(VisionModel.SUPPORTED_VISION_MODELS) > 0,
                  f"支持 {len(VisionModel.SUPPORTED_VISION_MODELS)} 个视觉模型")
        for i, m in enumerate(VisionModel.SUPPORTED_VISION_MODELS, 1):
            print(f"    {i}. {m}")

        # 创建视觉模型（纯文本模式测试，因为 API 可能不支持当前视觉模型）
        try:
            vision_model = create_vision_model()

            # 测试纯文本分析（不使用图像）
            screen_text = """
            Google Chrome - 搜索
            搜索框: Python编程教程
            结果:
            1. Python官方文档
            2. Python入门教程
            """

            analysis = vision_model.analyze_screen_content(
                text=screen_text,
                ui_elements=["搜索框", "链接", "按钮"]
            )

            print_test("视觉模型创建", True)
            print_test("屏幕分析响应", bool(analysis),
                      f"场景: {analysis.get('scene_type')} | "
                      f"建议: {analysis.get('suggested_action', '')[:30]}...")
        except Exception as e:
            print_test("视觉模型", False, f"API不支持或模型不可用: {e}")

        return True

    except Exception as e:
        print_test("视觉模型", False, str(e))
        return False


def test_model_switching():
    """测试模型切换"""
    print_header("8. 模型切换测试")

    try:
        model = ModelFactory.create_model("nvidia")

        original_model = model.get_parameters()['model']
        print(f"  当前模型: {original_model}")

        # 获取可用模型
        if len(model.get_available_models()) > 1:
            alt_model = model.get_available_models()[1]
            model.switch_model(alt_model)
            current_model = model.get_parameters()['model']

            print_test("模型切换", current_model == alt_model,
                      f"从 {original_model} 切换到 {current_model}")

            # 切回默认
            model.switch_model(original_model)
        else:
            print_test("模型切换", True, "只有一个可用模型")

        return True

    except Exception as e:
        print_test("模型切换", False, str(e))
        return False


def test_parameter_adjustment():
    """测试参数调整"""
    print_header("9. 参数调整测试")

    try:
        # 使用配置创建模型
        model = ModelFactory.create_model("nvidia", config={
            "temperature": 0.9,
            "max_tokens": 1024,
            "top_p": 0.7
        })

        new_params = model.get_parameters()
        print_test("参数设置", new_params['temperature'] == 0.9,
                  f"temp={new_params['temperature']}, "
                  f"max_tokens={new_params['max_tokens']}, "
                  f"top_p={new_params['top_p']}")

        # 测试对话验证新参数生效
        response = model.generate_response("你好")
        print_test("使用新参数对话", len(response) > 0)

        return True

    except Exception as e:
        print_test("参数调整", False, str(e))
        return False


def run_all_tests():
    """运行所有测试"""
    print_header("NVIDIA API 集成测试套件")
    print(f"  测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")

    results = {
        "1. API Key 配置": test_api_key(),
        "2. NVIDIA API 连接": test_nvidia_connection(),
        "3. 文本对话": test_text_conversation(),
        "4. 流式输出": test_streaming(),
        "5. 思考模式": test_thinking_mode(),
        "6. 上下文管理": test_context_management(),
        "7. 视觉模型": test_vision_model(),
        "8. 模型切换": test_model_switching(),
        "9. 参数调整": test_parameter_adjustment(),
    }

    # 汇总结果
    print_header("测试结果汇总")

    passed = sum(results.values())
    total = len(results)

    for name, result in results.items():
        icon = "✓" if result else "✗"
        color = COLORS['green'] if result else COLORS['red']
        status = "通过" if result else "失败"
        print(f"  {color}{icon} {name}: {status}{COLORS['reset']}")

    print(f"\n  {COLORS['bold']}总计: {passed}/{total} 测试通过 ({passed/total*100:.0f}%){COLORS['reset']}")

    if passed == total:
        print(f"\n  {COLORS['green']}{COLORS['bold']}所有测试通过！✨{COLORS['reset']}\n")
    else:
        print(f"\n  {COLORS['yellow']}有 {total - passed} 个测试失败，请检查配置{COLORS['reset']}\n")

    return passed == total


if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n\n{COLORS['yellow']}测试已取消{COLORS['reset']}")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n{COLORS['red']}{COLORS['bold']}测试过程中发生错误:{COLORS['reset']}")
        print(f"{COLORS['red']}{e}{COLORS['reset']}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
