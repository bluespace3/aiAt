#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NVIDIA API 模型集成 - 使用 NVIDIA NIM API 进行对话和屏幕分析

使用 OpenAI SDK 连接 NVIDIA API，支持流式输出和思考模式。
"""

import logging
import os
import time
from threading import Lock
from typing import Any, Callable, Dict, Iterator, List, Optional

from openai import OpenAI

from ..config.config_manager import ConfigManager
from ..config.defaults import ErrorDefaults, ModelDefaults
from ..exceptions import (
    InitializationError,
    ModelAPIError,
    ModelInferenceError,
    ModelLoadError,
    ModelNotAvailableError,
    ModelTimeoutError,
)
from .model_config import model_config_manager
from .model_interface import ModelInterface

logger = logging.getLogger(__name__)


class NVIDIAModel(ModelInterface):
    """NVIDIA API 模型实现

    通过 NVIDIA NIM API 提供大语言模型服务，
    支持流式输出、思考模式和多模型切换。
    """

    def __init__(
        self,
        api_key: str = None,
        model: str = None,
        base_url: str = None,
        temperature: float = None,
        max_tokens: int = None,
        top_p: float = None,
        enable_stream: bool = None,
        enable_thinking: bool = None,
        timeout: int = None,
    ):
        """
        初始化 NVIDIA 模型

        Args:
            api_key: NVIDIA API 密钥（默认从环境变量 NVIDIA_API_KEY 读取）
            model: 模型名称（默认使用配置常量）
            base_url: API 基础 URL（默认使用配置常量）
            temperature: 温度参数（默认 0.7）
            max_tokens: 最大 token 数（默认 2048）
            top_p: nucleus sampling 参数（默认 0.9）
            enable_stream: 是否启用流式输出（默认 True）
            enable_thinking: 是否启用思考模式（仅支持部分模型）
            timeout: 请求超时时间（秒，默认 120）
        """
        # 使用模型配置管理器加载配置
        config_manager = model_config_manager

        # API 密钥配置
        # 确保 api_key 是字符串，如果是字典或其他类型则回退到配置管理器
        if isinstance(api_key, str) and api_key:
            self.api_key = api_key
        else:
            self.api_key = config_manager.get_api_key() or os.getenv("NVIDIA_API_KEY")

        if not self.api_key:
            raise InitializationError("NVIDIAModel", "未设置 NVIDIA_API_KEY 环境变量或配置文件")

        # 模型配置 - 支持热插拔，优先使用配置管理器中的text_model配置
        if isinstance(model, str):
            self.model_name = model
        else:
            # 优先从 ConfigManager 获取 text_model 配置
            try:
                config_mgr = ConfigManager()
                self.model_name = config_mgr.get(
                    "model.text_model", config_manager.get_chat_model()
                )
            except Exception as e:
                logger.debug(
                    f"从 ConfigManager 读取 text_model 失败: {e}，使用 ModelConfigManager 的值"
                )
                self.model_name = config_manager.get_chat_model()
        self.base_url = base_url if isinstance(base_url, str) else config_manager.get_base_url()

        # 从配置管理器获取参数，支持覆盖
        model_params = config_manager.get_model_params()
        self.temperature = temperature if temperature is not None else model_params["temperature"]
        self.max_tokens = max_tokens or model_params["max_tokens"]
        self.top_p = top_p if top_p is not None else model_params["top_p"]
        self.enable_stream = (
            enable_stream if enable_stream is not None else model_params["enable_stream"]
        )
        self.enable_thinking = (
            enable_thinking if enable_thinking is not None else model_params["enable_thinking"]
        )
        self.timeout = timeout or ModelDefaults.NVIDIA_TIMEOUT

        # 初始化 OpenAI 客户端
        try:
            self.client = OpenAI(base_url=self.base_url, api_key=self.api_key)
        except Exception as e:
            raise InitializationError("NVIDIAModel", f"初始化 OpenAI 客户端失败: {e}")

        # 对话历史
        self.context_history: List[Dict[str, str]] = []
        self._history_lock = Lock()

        # 系统提示词
        self.system_prompt = self._get_default_system_prompt()

        # 注释掉初始化时的模型验证，避免不必要的API调用
        # 模型将在首次使用时进行验证
        # self._validate_model()

        logger.info(
            f"NVIDIA模型初始化成功: {self.model_name}, "
            f"流式输出={'启用' if self.enable_stream else '禁用'}, "
            f"思考模式={'启用' if self.enable_thinking else '禁用'}"
        )

    def _load_api_key_from_config(self) -> Optional[str]:
        """
        从本地配置文件加载 API 密钥

        Returns:
            API 密钥字符串，如果未找到则返回 None
        """
        import re

        # 尝试加载 python-dotenv
        try:
            from dotenv import load_dotenv

            # 加载项目根目录的 .env 文件
            env_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env"
            )
            if os.path.exists(env_path):
                load_dotenv(env_path)
                # 如果加载成功，检查环境变量
                env_key = os.getenv("NVIDIA_API_KEY")
                if env_key and env_key.startswith("nvapi-"):
                    logger.debug(f"从 .env 加载了 API Key")
                    return env_key
        except ImportError:
            pass

        # 手动读取 .env 文件（如果没有 python-dotenv）
        env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
        if os.path.exists(env_path):
            try:
                with open(env_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    pattern = r"NVIDIA_API_KEY\s*=\s*([^\s#]+)"
                    match = re.search(pattern, content)
                    if match:
                        key_value = match.group(1).strip()
                        if key_value.startswith("nvapi-"):
                            return key_value
            except Exception as e:
                logger.warning(f"读取配置文件 {env_path} 失败: {e}")

        return None

    def _get_default_system_prompt(self) -> str:
        """获取默认系统提示词"""
        return """你是桌面AI宠物小助手，是一个友好、智能的AI助手。

你的主要功能包括：
1. 语音交互 - 自然地与用户对话
2. 屏幕识别 - 分析用户屏幕内容并提供帮助
3. 任务辅助 - 帮助用户解决日常问题
4. 学习记忆 - 记住用户的偏好和习惯

请用简洁、友好、自然的中文回答。当分析屏幕内容时，请提供有针对性的建议和帮助。
"""

    def _validate_model(self):
        """验证模型可用性"""
        try:
            # 发送一个简单的测试请求
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": "Hi"}],
                max_tokens=5,
                temperature=0,
            )
            logger.debug(f"模型验证成功: {self.model_name}")
        except Exception as e:
            logger.error(f"模型验证失败: {e}")
            raise ModelLoadError(self.model_name, str(e))

    def generate_response(
        self,
        prompt: str,
        context: Dict[str, Any] = None,
        stream_callback: Callable[[str, Optional[str]], None] = None,
    ) -> str:
        """
        生成响应（支持流式输出）

        Args:
            prompt: 输入提示
            context: 上下文信息
            stream_callback: 流式回调函数，接收 (content, reasoning)

        Returns:
            生成的响应文本
        """
        context = context or {}

        # 构建消息列表
        messages = [{"role": "system", "content": self.system_prompt}]

        # 添加历史对话上下文
        with self._history_lock:
            if len(self.context_history) > 0:
                messages.extend(self.context_history)

        # 添加当前用户消息
        messages.append({"role": "user", "content": prompt})

        # 调用 NVIDIA API
        try:
            if self.enable_stream and stream_callback:
                # 流式输出模式
                return self._stream_generate(messages, context, stream_callback)
            else:
                # 非流式模式
                return self._non_stream_generate(messages, context)
        except Exception as e:
            logger.error(f"生成响应失败: {e}")
            raise ModelInferenceError(self.model_name, str(e))

    def _non_stream_generate(self, messages: List[Dict], context: Dict) -> str:
        """非流式生成响应"""
        extra_body = {}
        if self.enable_thinking:
            extra_body["chat_template_kwargs"] = {"thinking": True}

        # 打印调试信息
        if isinstance(self.api_key, str) and len(self.api_key) > 16:
            api_key_mask = f"{self.api_key[:8]}...{self.api_key[-8:]}"
        else:
            api_key_mask = f"{self.api_key}" if self.api_key else "None"
        logger.info(f"=== API 调用调试信息 ===")
        logger.info(f"模型: {self.model_name}")
        logger.info(f"API密钥: {api_key_mask}")
        logger.info(f"Base URL: {self.base_url}")
        logger.info(f"Thinking: {self.enable_thinking}")
        logger.info(f"Stream: {self.enable_stream}")
        logger.info(f"Temperature: {self.temperature}")
        logger.info(f"Max Tokens: {self.max_tokens}")
        logger.info(f"Extra Body: {extra_body}")
        logger.info(f"消息数量: {len(messages)}")

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=self.temperature,
            top_p=self.top_p,
            max_tokens=self.max_tokens,
            extra_body=extra_body if extra_body else None,
            timeout=self.timeout,
        )

        content = response.choices[0].message.content

        # 保存到历史记录
        self._update_history("user", messages[-1]["content"])
        self._update_history("assistant", content)

        logger.debug(f"非流式响应生成完成，长度: {len(content)}")
        return content

    def _stream_generate(
        self, messages: List[Dict], context: Dict, callback: Callable[[str, Optional[str]], None]
    ) -> str:
        """流式生成响应"""
        full_content = ""
        full_reasoning = ""

        extra_body = {}
        if self.enable_thinking:
            extra_body["chat_template_kwargs"] = {"thinking": True}

        logger.info(f"开始流式生成（模型: {self.model_name}）")

        stream = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=self.temperature,
            top_p=self.top_p,
            max_tokens=self.max_tokens,
            stream=True,
            extra_body=extra_body if extra_body else None,
            timeout=self.timeout,
        )

        try:
            for chunk in stream:
                if not hasattr(chunk, "choices") or not chunk.choices:
                    continue

                delta = chunk.choices[0].delta

                # 处理思考内容
                reasoning = getattr(delta, "reasoning_content", None)
                if reasoning:
                    full_reasoning += reasoning
                    # 不发送reasoning到UI，避免刷屏

                # 处理主要内容
                if delta.content is not None:
                    chunk_content = delta.content
                    full_content += chunk_content
                    callback(chunk_content, None)

                    # 流式输出延迟
                    time.sleep(ModelDefaults.NVIDIA_STREAM_DELAY)

            logger.info(f"流式生成完成，输出长度: {len(full_content)} 字符")

        except Exception as e:
            logger.error(f"流式生成中断: {e}")
            raise ModelInferenceError(self.model_name, f"流式生成失败: {e}")

        # 保存到历史记录
        self._update_history("user", messages[-1]["content"])
        self._update_history("assistant", full_content)

        logger.debug(
            f"流式响应生成完成，内容长度: {len(full_content)}, " f"思考长度: {len(full_reasoning)}"
        )
        return full_content

    def analyze_screen_content(
        self, text: str, ui_elements: List[str] = None, additional_context: str = None
    ) -> Dict[str, Any]:
        """
        分析屏幕内容

        Args:
            text: OCR识别的文本
            ui_elements: UI元素列表
            additional_context: 额外的上下文信息

        Returns:
            分析结果字典，包含场景类型、建议操作、置信度等
        """
        ui_elements = ui_elements or []

        # 构建分析提示词
        analysis_prompt = self._build_analysis_prompt(text, ui_elements, additional_context)

        # 临时切换到非流式模式进行屏幕分析
        was_streaming = self.enable_stream
        self.enable_stream = False

        try:
            response = self.generate_response(analysis_prompt)
        finally:
            self.enable_stream = was_streaming

        # 解析响应（简单实现，实际可能需要结构化输出）
        result = {
            "scene_type": self._infer_scene_type(text, response),
            "detected_text": text,
            "ui_elements": ui_elements,
            "ai_analysis": response,
            "suggested_action": self._extract_suggested_action(response),
            "confidence": 0.9,
            "analysis_method": "nvidia_model",
        }

        logger.info(f"屏幕内容分析完成，场景类型: {result['scene_type']}")
        return result

    def _build_analysis_prompt(
        self, text: str, ui_elements: List[str], additional_context: str
    ) -> str:
        """构建屏幕分析提示词"""
        prompt_parts = [
            "请分析以下屏幕内容，并提供简洁、有用的建议：\n\n",
            f"识别到的文本内容：\n{text[:2000]}\n\n",  # 限制文本长度
        ]

        if ui_elements:
            prompt_parts.append(f"检测到的UI元素：{', '.join(ui_elements)}\n\n")

        if additional_context:
            prompt_parts.append(f"补充信息：\n{additional_context}\n\n")

        prompt_parts.append(
            "请以JSON格式返回分析结果（注意不要使用Markdown代码块），格式如下：\n"
            "{\n"
            '  "scene_type": "场景类型（game/video/browser/document/chat/code/other）",\n'
            '  "summary": "屏幕内容简短总结（10-20字）",\n'
            '  "suggested_action": "具体的、可操作的建议"\n'
            "}"
        )

        return "".join(prompt_parts)

    def _infer_scene_type(self, text: str, ai_response: str) -> str:
        """从文本和AI响应推断场景类型"""
        text_lower = text.lower()

        # 关键词映射
        scene_keywords = {
            "game": ["游戏", "血量", "hp", "得分", "分数", "level", "关卡", "boss", "怪物"],
            "video": ["视频", "播放", "暂停", "音量", "进度", "movie", "youtube", "bilibili"],
            "browser": ["浏览器", "网址", "链接", "搜索", "http", "www", "网页"],
            "document": ["文档", "word", "pdf", "编辑", "保存", "excel", "ppt"],
            "chat": ["聊天", "消息", "对话", "微信", "qq", "钉钉", "whatsapp"],
            "code": ["代码", "编程", "python", "java", "function", "class", "import"],
        }

        # 检查关键词
        for scene, keywords in scene_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return scene

        # 尝试从AI响应中提取
        try:
            import json

            # 清理可能的 Markdown 代码块标记
            clean_response = ai_response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            elif clean_response.startswith("```"):
                clean_response = clean_response[3:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            clean_response = clean_response.strip()

            result = json.loads(clean_response)
            if "scene_type" in result:
                return result["scene_type"]
        except (json.JSONDecodeError, KeyError):
            pass

        return "other"

    def _extract_suggested_action(self, response: str) -> str:
        """从AI响应中提取建议操作"""
        try:
            import json

            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            elif clean_response.startswith("```"):
                clean_response = clean_response[3:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            clean_response = clean_response.strip()

            result = json.loads(clean_response)
            if "suggested_action" in result:
                return result["suggested_action"]
        except (json.JSONDecodeError, KeyError):
            pass

        # 如果无法解析JSON，返回响应的前两句话
        sentences = response.split("。")
        if len(sentences) >= 2:
            return sentences[0] + "。" + sentences[1] + "。"
        return response[:100]

    def get_context_history(self) -> List[Dict[str, str]]:
        """获取上下文历史"""
        with self._history_lock:
            return self.context_history.copy()

    def clear_context(self):
        """清空上下文"""
        with self._history_lock:
            self.context_history.clear()
        logger.info("对话历史已清空")

    def _update_history(self, role: str, content: str):
        """更新对话历史（自动限制长度）"""
        with self._history_lock:
            self.context_history.append({"role": role, "content": content})

            # 限制历史长度
            max_len = ModelDefaults.MAX_HISTORY_MESSAGES * 2  # 用户+助手消息
            if len(self.context_history) > max_len:
                # 保留最近的对话
                keep_from = len(self.context_history) - max_len
                self.context_history = self.context_history[keep_from:]

    def set_system_prompt(self, prompt: str):
        """设置系统提示词"""
        self.system_prompt = prompt
        logger.info("系统提示词已更新")

    def switch_model(self, model_name: str):
        """
        切换模型

        Args:
            model_name: 要切换的模型名称

        Raises:
            ModelNotAvailableError: 模型不可用
        """
        if model_name not in ModelDefaults.NVIDIA_ALTERNATIVE_MODELS:
            logger.warning(f"模型 {model_name} 不在推荐列表中，但仍尝试切换")

        old_model = self.model_name
        self.model_name = model_name

        try:
            self._validate_model()
            logger.info(f"模型已从 {old_model} 切换到 {model_name}")
        except Exception as e:
            # 切换失败，恢复原模型
            self.model_name = old_model
            raise ModelNotAvailableError(model_name)

    def get_available_models(self) -> List[str]:
        """获取可用的模型列表"""
        return ModelDefaults.NVIDIA_ALTERNATIVE_MODELS.copy()

    def set_parameters(
        self,
        temperature: float = None,
        max_tokens: int = None,
        top_p: float = None,
        enable_stream: bool = None,
        enable_thinking: bool = None,
    ):
        """设置生成参数"""
        if temperature is not None:
            self.temperature = max(0.0, min(2.0, temperature))
        if max_tokens is not None:
            self.max_tokens = max(1, min(4096, max_tokens))
        if top_p is not None:
            self.top_p = max(0.0, min(1.0, top_p))
        if enable_stream is not None:
            self.enable_stream = enable_stream
        if enable_thinking is not None:
            self.enable_thinking = enable_thinking

        logger.info(
            f"参数已更新: temperature={self.temperature}, "
            f"max_tokens={self.max_tokens}, top_p={self.top_p}"
        )

    def get_parameters(self) -> Dict[str, Any]:
        """获取当前参数"""
        return {
            "model": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p,
            "enable_stream": self.enable_stream,
            "enable_thinking": self.enable_thinking,
            "timeout": self.timeout,
        }


# ==================== 工厂函数 ====================
def create_nvidia_model(
    api_key: str = None, model: str = None, config: Dict[str, Any] = None
) -> NVIDIAModel:
    """
    创建 NVIDIA 模型实例（工厂函数）

    Args:
        api_key: NVIDIA API 密钥
        model: 模型名称
        config: 其他配置参数

    Returns:
        NVIDIAModel 实例
    """
    config = config or {}
    return NVIDIAModel(
        api_key=api_key or config.get("api_key"),
        model=model or config.get("model"),
        base_url=config.get("base_url"),
        temperature=config.get("temperature"),
        max_tokens=config.get("max_tokens"),
        top_p=config.get("top_p"),
        enable_stream=config.get("enable_stream"),
        enable_thinking=config.get("enable_thinking"),
        timeout=config.get("timeout"),
    )
