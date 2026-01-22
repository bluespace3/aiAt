#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大模型接口 - 调试阶段固定响应实现
"""

from typing import Dict, Any, List
from .model_interface import ModelInterface


class MockModel(ModelInterface):
    """调试阶段的大模型模拟实现，返回固定响应"""

    def __init__(self):
        self.context_history = []
        # 预定义的场景响应映射
        self.scene_responses = {
            "game": "检测到游戏界面！需要我帮你查看血量或得分吗？",
            "video": "检测到视频播放器！需要暂停或调整音量吗？",
            "browser": "检测到浏览器！需要我帮你查找页面上的信息吗？",
            "document": "检测到文档编辑！需要我帮你总结内容吗？",
            "chat": "检测到聊天界面！需要我帮你回复消息吗？",
            "default": "我已经分析了当前屏幕内容，有什么我可以帮您的吗？"
        }

    def generate_response(self, prompt: str, context: Dict[str, Any] = None) -> str:
        """
        生成固定响应（调试阶段）
        """
        # 简单的关键词匹配
        prompt_lower = prompt.lower()

        if "你好" in prompt_lower or "hello" in prompt_lower:
            response = "你好！我是你的AI宠物小助手，很高兴见到你！"
        elif "帮助" in prompt_lower or "help" in prompt_lower:
            response = "我可以帮你：\n1. 语音交互\n2. 屏幕内容识别\n3. 系统监控\n4. 快速操作\n请告诉我你需要什么帮助！"
        elif "游戏" in prompt_lower or "game" in prompt_lower:
            response = self.scene_responses["game"]
        elif "视频" in prompt_lower or "video" in prompt_lower or "播放" in prompt_lower:
            response = self.scene_responses["video"]
        elif "网页" in prompt_lower or "browser" in prompt_lower or "网站" in prompt_lower:
            response = self.scene_responses["browser"]
        elif "文档" in prompt_lower or "document" in prompt_lower or "文件" in prompt_lower:
            response = self.scene_responses["document"]
        elif "聊天" in prompt_lower or "chat" in prompt_lower or "消息" in prompt_lower:
            response = self.scene_responses["chat"]
        else:
            response = "我收到了你的请求，但目前还在调试阶段，稍后会接入更强大的AI能力！"

        # 保存到上下文历史
        self.context_history.append({
            "role": "user",
            "content": prompt
        })
        self.context_history.append({
            "role": "assistant",
            "content": response
        })

        return response

    def analyze_screen_content(self, text: str, ui_elements: List[str] = None) -> Dict[str, Any]:
        """
        分析屏幕内容（调试阶段使用规则引擎）
        """
        if ui_elements is None:
            ui_elements = []

        # 简单的场景识别规则
        scene_type = "default"

        # 检测游戏相关关键词
        game_keywords = ["血", "生命", "HP", "得分", "分数", "level", "关卡", "boss", "怪物"]
        if any(keyword in text for keyword in game_keywords):
            scene_type = "game"

        # 检测视频相关关键词
        video_keywords = ["播放", "暂停", "音量", "进度", "视频", "movie", "film"]
        if any(keyword in text for keyword in video_keywords):
            scene_type = "video"

        # 检测浏览器相关关键词
        browser_keywords = ["http", "www", "网址", "链接", "搜索", "google", "baidu"]
        if any(keyword in text for keyword in browser_keywords):
            scene_type = "browser"

        # 检测文档相关关键词
        doc_keywords = ["文档", "word", "pdf", "编辑", "保存", "打印", "格式"]
        if any(keyword in text for keyword in doc_keywords):
            scene_type = "document"

        # 检测聊天相关关键词
        chat_keywords = ["消息", "聊天", "对话", "发送", "接收", "在线", "offline"]
        if any(keyword in text for keyword in chat_keywords):
            scene_type = "chat"

        analysis_result = {
            "scene_type": scene_type,
            "detected_text": text,
            "ui_elements": ui_elements,
            "suggested_action": self.scene_responses.get(scene_type, self.scene_responses["default"]),
            "confidence": 0.8  # 调试阶段固定置信度
        }

        return analysis_result

    def get_context_history(self) -> List[Dict[str, str]]:
        """获取上下文历史"""
        return self.context_history.copy()

    def clear_context(self):
        """清空上下文"""
        self.context_history.clear()