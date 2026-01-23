#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聊天控制器 - 管理聊天逻辑和状态
"""

import json
import threading
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable


class ChatController:
    """聊天控制器 - 管理聊天历史和模型交互"""

    def __init__(self, model, history_file: str = None):
        """
        初始化聊天控制器

        Args:
            model: AI模型实例
            history_file: 历史记录文件路径
        """
        self.model = model
        self.chat_history: List[Dict[str, str]] = []
        self.history_file = history_file or "config/context_history.json"

        # 回调函数
        self.on_message_callback: Optional[Callable] = None
        self.on_stream_chunk_callback: Optional[Callable] = None
        self.on_error_callback: Optional[Callable] = None

        # 加载历史记录
        self._load_history()

    def _load_history(self):
        """从文件加载聊天历史"""
        try:
            history_path = Path(self.history_file)
            if history_path.exists():
                with open(history_path, 'r', encoding='utf-8') as f:
                    self.chat_history = json.load(f)
        except Exception as e:
            print(f"加载历史记录失败: {e}")
            self.chat_history = []

    def _save_history(self):
        """保存聊天历史到文件"""
        try:
            history_path = Path(self.history_file)
            history_path.parent.mkdir(parents=True, exist_ok=True)

            with open(history_path, 'w', encoding='utf-8') as f:
                json.dump(self.chat_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史记录失败: {e}")

    def set_callbacks(
        self,
        on_message: Callable = None,
        on_stream_chunk: Callable = None,
        on_error: Callable = None
    ):
        """
        设置回调函数

        Args:
            on_message: 消息回调 (message_type, content)
            on_stream_chunk: 流式内容块回调 (content_chunk)
            on_error: 错误回调 (error_message)
        """
        self.on_message_callback = on_message
        self.on_stream_chunk_callback = on_stream_chunk
        self.on_error_callback = on_error

    def send_message(self, user_message: str):
        """
        发送用户消息

        Args:
            user_message: 用户消息内容
        """
        if not user_message.strip():
            return

        # 添加用户消息到历史
        self.chat_history.append({
            "role": "user",
            "content": user_message
        })

        # 触发消息回调
        if self.on_message_callback:
            self.on_message_callback("user", user_message)

        # 在后台线程调用AI
        threading.Thread(
            target=self._get_ai_response,
            args=(user_message,),
            daemon=True
        ).start()

    def _get_ai_response(self, user_message: str):
        """
        异步获取AI响应

        Args:
            user_message: 用户消息内容
        """
        try:
            # 检查是否启用了流式回调
            enable_streaming = self.on_stream_chunk_callback is not None

            # 如果启用了流式输出，先发送"正在思考"消息
            if enable_streaming:
                if self.on_message_callback:
                    self.on_message_callback("system", "💭 正在思考...")

            # 创建流式回调
            def stream_callback(content: str, reasoning: str = None):
                """流式回调函数"""
                if enable_streaming and self.on_stream_chunk_callback:
                    self.on_stream_chunk_callback(content)

            # 调用模型
            if self.model:
                response = self.model.generate_response(
                    user_message,
                    context={"history": self.chat_history},
                    stream_callback=stream_callback if enable_streaming else None
                )

                # 添加AI回复到历史
                self.chat_history.append({
                    "role": "assistant",
                    "content": response
                })

                # 保存历史
                self._save_history()

                # 如果有流式回调，说明消息已经在流式过程中显示了，不需要再触发完整消息回调
                if self.on_stream_chunk_callback:
                    # 流式输出已完成，通知UI结束流式状态
                    if self.on_message_callback:
                        self.on_message_callback("stream_end", response)
                else:
                    # 没有流式输出，触发完整消息回调
                    if self.on_message_callback:
                        self.on_message_callback("assistant", response)
            else:
                # 模拟回复（未配置模型时）
                import random
                mock_responses = [
                    "我明白了，这是一个很好的问题！",
                    "让我思考一下...",
                    "这个话题很有趣，我们可以深入讨论。",
                    "我需要更多信息来回答这个问题。",
                    "谢谢你的提问，我会尽力帮助你。"
                ]
                response = random.choice(mock_responses)

                self.chat_history.append({
                    "role": "assistant",
                    "content": response
                })

                self._save_history()

                if self.on_message_callback:
                    self.on_message_callback("assistant", response)

        except Exception as e:
            error_msg = f"获取回复失败: {str(e)}"
            if self.on_error_callback:
                self.on_error_callback(error_msg)
            elif self.on_message_callback:
                self.on_message_callback("error", error_msg)

    def clear_history(self):
        """清空聊天历史"""
        self.chat_history = []
        self._save_history()

    def get_history(self) -> List[Dict[str, str]]:
        """获取聊天历史"""
        return self.chat_history.copy()

    def reload_model(self, model_type: str, model_config: Dict[str, Any]):
        """
        重新加载模型

        Args:
            model_type: 模型类型
            model_config: 模型配置
        """
        try:
            from src.model.model_factory import create_model

            new_model = create_model(model_type, model_config)
            self.model = new_model

            return True
        except Exception as e:
            if self.on_error_callback:
                self.on_error_callback(f"模型重载失败: {str(e)}")
            return False
