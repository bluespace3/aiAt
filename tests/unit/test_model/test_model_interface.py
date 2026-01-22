#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ModelInterface和MockModel单元测试
"""

import pytest
import tempfile
from pathlib import Path
from src.model.model_interface import ModelInterface
from src.model.mock_model import MockModel
from src.model.context_manager import ContextManager


class TestModelInterface:
    """ModelInterface抽象类的测试（主要验证MockModel是否正确实现接口）"""

    def test_mock_model_implements_interface(self):
        """测试MockModel正确实现了ModelInterface"""
        model = MockModel()

        # 验证是ModelInterface的实例
        assert isinstance(model, ModelInterface)

        # 验证所有抽象方法都已实现
        assert hasattr(model, 'generate_response')
        assert hasattr(model, 'analyze_screen_content')
        assert hasattr(model, 'get_context_history')
        assert hasattr(model, 'clear_context')


class TestMockModel:
    """MockModel类的单元测试"""

    def test_init(self):
        """测试初始化"""
        model = MockModel()
        assert model.context_history == []
        assert len(model.scene_responses) > 0

    def test_generate_response_greeting(self):
        """测试问候语响应"""
        model = MockModel()
        response = model.generate_response("你好")
        assert "你好" in response
        assert "AI宠物小助手" in response

    def test_generate_response_help(self):
        """测试帮助请求响应"""
        model = MockModel()
        response = model.generate_response("帮助")
        assert "我可以帮你" in response
        assert "语音交互" in response
        assert "屏幕内容识别" in response

    def test_generate_response_game(self):
        """测试游戏场景响应"""
        model = MockModel()
        response = model.generate_response("我在玩游戏")
        assert "游戏界面" in response
        assert "血量" in response or "得分" in response

    def test_generate_response_video(self):
        """测试视频场景响应"""
        model = MockModel()
        response = model.generate_response("播放视频")
        assert "视频播放器" in response
        assert "暂停" in response or "音量" in response

    def test_generate_response_browser(self):
        """测试浏览器场景响应"""
        model = MockModel()
        response = model.generate_response("打开网页")
        assert "浏览器" in response
        assert "查找页面上的信息" in response

    def test_generate_response_document(self):
        """测试文档场景响应"""
        model = MockModel()
        response = model.generate_response("编辑文档")
        assert "文档编辑" in response
        assert "总结内容" in response

    def test_generate_response_chat(self):
        """测试聊天场景响应"""
        model = MockModel()
        response = model.generate_response("发送消息")
        assert "聊天界面" in response
        assert "回复消息" in response

    def test_generate_response_default(self):
        """测试默认响应"""
        model = MockModel()
        response = model.generate_response("随机问题")
        assert "调试阶段" in response
        assert "稍后会接入更强大的AI能力" in response

    def test_generate_response_context_history(self):
        """测试上下文历史记录"""
        model = MockModel()
        prompt = "你好"
        response = model.generate_response(prompt)

        history = model.get_context_history()
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[0]["content"] == prompt
        assert history[1]["role"] == "assistant"
        assert history[1]["content"] == response

    def test_analyze_screen_content_game(self):
        """测试游戏场景分析"""
        model = MockModel()
        text = "当前血量：100/100，得分：5000"
        result = model.analyze_screen_content(text)

        assert result["scene_type"] == "game"
        assert result["detected_text"] == text
        assert "游戏界面" in result["suggested_action"]
        assert result["confidence"] == 0.8

    def test_analyze_screen_content_video(self):
        """测试视频场景分析"""
        model = MockModel()
        text = "视频播放器 - 音量：80%"
        result = model.analyze_screen_content(text)

        assert result["scene_type"] == "video"
        assert result["detected_text"] == text
        assert "视频播放器" in result["suggested_action"]

    def test_analyze_screen_content_browser(self):
        """测试浏览器场景分析"""
        model = MockModel()
        text = "https://www.example.com - Google搜索"
        result = model.analyze_screen_content(text)

        assert result["scene_type"] == "browser"
        assert result["detected_text"] == text
        assert "浏览器" in result["suggested_action"]

    def test_analyze_screen_content_document(self):
        """测试文档场景分析"""
        model = MockModel()
        text = "Word文档 - 编辑模式"
        result = model.analyze_screen_content(text)

        assert result["scene_type"] == "document"
        assert result["detected_text"] == text
        assert "文档编辑" in result["suggested_action"]

    def test_analyze_screen_content_chat(self):
        """测试聊天场景分析"""
        model = MockModel()
        text = "微信聊天 - 在线状态"
        result = model.analyze_screen_content(text)

        assert result["scene_type"] == "chat"
        assert result["detected_text"] == text
        assert "聊天界面" in result["suggested_action"]

    def test_analyze_screen_content_default(self):
        """测试默认场景分析"""
        model = MockModel()
        text = "普通文本内容"
        result = model.analyze_screen_content(text)

        assert result["scene_type"] == "default"
        assert result["detected_text"] == text
        assert "分析了当前屏幕内容" in result["suggested_action"]

    def test_analyze_screen_content_with_ui_elements(self):
        """测试带UI元素的屏幕分析"""
        model = MockModel()
        text = "按钮：确定"
        ui_elements = ["button", "text_field"]
        result = model.analyze_screen_content(text, ui_elements)

        assert result["scene_type"] == "default"
        assert result["ui_elements"] == ui_elements

    def test_get_context_history(self):
        """测试获取上下文历史"""
        model = MockModel()
        model.generate_response("测试1")
        model.generate_response("测试2")

        history = model.get_context_history()
        assert len(history) == 4
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"
        assert history[2]["role"] == "user"
        assert history[3]["role"] == "assistant"

    def test_clear_context(self):
        """测试清空上下文"""
        model = MockModel()
        model.generate_response("测试")
        assert len(model.get_context_history()) > 0

        model.clear_context()
        assert model.get_context_history() == []


class TestContextManager:
    """ContextManager类的单元测试"""

    def test_init(self):
        """测试初始化"""
        model = MockModel()
        context_manager = ContextManager(model)
        assert context_manager.model == model
        assert context_manager.max_history_length == 10

    def test_get_current_context(self):
        """测试获取当前上下文"""
        model = MockModel()
        model.generate_response("测试")
        context_manager = ContextManager(model)

        current_context = context_manager.get_current_context()
        assert len(current_context) == 2
        assert current_context[0]["role"] == "user"
        assert current_context[1]["role"] == "assistant"

    def test_clear_context(self):
        """测试清空上下文"""
        model = MockModel()
        model.generate_response("测试")
        context_manager = ContextManager(model)

        assert len(context_manager.get_current_context()) > 0
        context_manager.clear_context()
        assert context_manager.get_current_context() == []

    def test_save_and_load_context(self):
        """测试保存和加载上下文"""
        with tempfile.TemporaryDirectory() as temp_dir:
            context_file = Path(temp_dir) / "context_history.json"

            # 创建并保存上下文
            model = MockModel()
            model.generate_response("测试保存")
            context_manager = ContextManager(model, str(context_file))
            context_manager._save_context()

            # 验证文件已创建
            assert context_file.exists()

            # 创建新模型并加载上下文
            new_model = MockModel()
            new_context_manager = ContextManager(new_model, str(context_file))
            new_context_manager.load_context()

            loaded_context = new_context_manager.get_current_context()
            assert len(loaded_context) == 2
            assert loaded_context[0]["content"] == "测试保存"

    def test_add_interaction(self):
        """测试添加交互记录（验证接口存在）"""
        model = MockModel()
        context_manager = ContextManager(model)
        # 这个方法在MockModel中实际上由模型内部处理，但接口应该存在
        context_manager.add_interaction("用户输入", "AI响应")
        # 验证方法调用不会报错