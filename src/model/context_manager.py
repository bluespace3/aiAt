#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上下文管理 - 维护会话历史和状态
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

from .model_interface import ModelInterface
from ..config.defaults import ModelDefaults
from ..exceptions import FileNotFoundError as PetHelperFileNotFoundError

logger = logging.getLogger(__name__)


class ContextManager:
    """上下文管理器，用于维护会话历史和状态"""

    def __init__(self, model: ModelInterface, context_file: str = None):
        """
        初始化上下文管理器

        Args:
            model: 模型实例
            context_file: 上下文历史文件路径
        """
        self.model = model
        self.context_file = context_file or str(
            Path(__file__).parent.parent / "config" / "context_history.json"
        )
        self.max_history_length = ModelDefaults.MAX_HISTORY_MESSAGES

        # 确保配置目录存在
        Path(self.context_file).parent.mkdir(parents=True, exist_ok=True)

    def add_interaction(self, user_input: str, ai_response: str):
        """
        添加交互记录到上下文

        Args:
            user_input: 用户输入
            ai_response: AI响应
        """
        # 对于有自己上下文管理的模型，这里保持接口一致性
        # 实际的上下文由模型内部维护
        if hasattr(self.model, 'context_history'):
            self.model.context_history.append({
                "role": "user",
                "content": user_input
            })
            self.model.context_history.append({
                "role": "assistant",
                "content": ai_response
            })
            self._trim_history()
            self._save_context()

    def _trim_history(self):
        """裁剪历史记录以保持在限制内"""
        if hasattr(self.model, 'context_history'):
            max_messages = self.max_history_length * 2  # 用户+助手消息对
            if len(self.model.context_history) > max_messages:
                # 保留最近的对话
                keep_from = len(self.model.context_history) - max_messages
                self.model.context_history = self.model.context_history[keep_from:]

    def get_current_context(self) -> List[Dict[str, str]]:
        """
        获取当前上下文

        Returns:
            当前上下文历史
        """
        return self.model.get_context_history()

    def clear_context(self):
        """清空上下文"""
        self.model.clear_context()
        self._save_context()
        logger.info("上下文已清空")

    def _save_context(self):
        """保存上下文到文件"""
        try:
            context_data = self.get_current_context()
            with open(self.context_file, 'w', encoding='utf-8') as f:
                json.dump(context_data, f, ensure_ascii=False, indent=2)
            logger.debug(f"上下文已保存到: {self.context_file}")
        except Exception as e:
            logger.error(f"保存上下文失败: {e}")

    def load_context(self) -> bool:
        """
        从文件加载上下文

        Returns:
            是否成功加载
        """
        try:
            context_path = Path(self.context_file)
            if not context_path.exists():
                logger.info("上下文文件不存在，使用空上下文")
                return False

            with open(self.context_file, 'r', encoding='utf-8') as f:
                context_data = json.load(f)

            # 对于有 context_history 属性的模型，设置上下文
            if hasattr(self.model, 'context_history'):
                self.model.context_history = context_data
                logger.info(f"已加载 {len(context_data)} 条上下文记录")
                return True
            else:
                logger.warning("当前模型不支持加载上下文")
                return False

        except json.JSONDecodeError as e:
            logger.error(f"上下文文件格式错误: {e}")
            return False
        except Exception as e:
            logger.error(f"加载上下文失败: {e}")
            return False

    def export_context(self, export_path: str = None) -> bool:
        """
        导出上下文到指定路径

        Args:
            export_path: 导出路径（默认为 context_file.backup）

        Returns:
            是否成功导出
        """
        export_path = export_path or str(Path(self.context_file).with_suffix('.backup.json'))
        try:
            context_data = self.get_current_context()
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(context_data, f, ensure_ascii=False, indent=2)
            logger.info(f"上下文已导出到: {export_path}")
            return True
        except Exception as e:
            logger.error(f"导出上下文失败: {e}")
            return False

    def get_context_summary(self) -> Dict[str, Any]:
        """
        获取上下文摘要信息

        Returns:
            上下文摘要字典
        """
        history = self.get_context_history()

        summary = {
            "total_messages": len(history),
            "user_messages": sum(1 for msg in history if msg.get("role") == "user"),
            "assistant_messages": sum(1 for msg in history if msg.get("role") == "assistant"),
            "total_characters": sum(len(msg.get("content", "")) for msg in history),
            "context_file": self.context_file,
            "file_exists": Path(self.context_file).exists()
        }

        # 计算最近消息的平均长度
        if history:
            recent_messages = history[-10:]
            summary["recent_avg_length"] = sum(
                len(msg.get("content", "")) for msg in recent_messages
            ) / len(recent_messages)

        return summary

    def get_context_history(self) -> List[Dict[str, str]]:
        """
        获取上下文历史（别名方法）

        Returns:
            对话历史列表
        """
        return self.get_current_context()
