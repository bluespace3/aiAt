#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视觉理解模型 - 多模态屏幕分析

支持 NVIDIA API 中的视觉模型进行图像理解。
"""

import logging
import base64
import io
from typing import Dict, Any, List, Optional, Union
from pathlib import Path

from openai import OpenAI

from PIL import Image as PILImage
from .model_interface import ModelInterface
from ..config.defaults import ModelDefaults
from ..exceptions import (
    ModelLoadError,
    ModelInferenceError,
    InitializationError
)

logger = logging.getLogger(__name__)


class VisionModel(ModelInterface):
    """视觉理解模型 - 多模态屏幕分析

    支持通过 NVIDIA API 或兼容的 OpenAI API 进行图像理解。
    支持的模型包括：
    - z-ai/glm-4v-9b
    - deepseek-vl-2
    - 等支持 vision 的模型
    """

    # 支持的视觉模型列表
    SUPPORTED_VISION_MODELS = [
        "meta/llama-3.2-90b-vision-instruct",
    ]

    def __init__(
        self,
        api_key: str = None,
        base_url: str = None,
        model: str = None,
        temperature: float = None,
        max_tokens: int = None,
        top_p: float = None,
        timeout: int = None
    ):
        """
        初始化视觉模型

        Args:
            api_key: API 密钥
            base_url: API 基础 URL
            model: 模型名称（默认第一个视觉模型）
            temperature: 温度参数
            max_tokens: 最大 token 数
            top_p: nucleus sampling 参数
            timeout: 请求超时时间（秒）
        """
        # 检查是否有视觉模型配置
        self.api_key = api_key or self._load_api_key()
        if not self.api_key:
            raise InitializationError(
                "VisionModel",
                "未设置 API 密钥"
            )

        self.base_url = base_url or ModelDefaults.NVIDIA_API_BASE_URL
        # 优先使用配置中的 vision_model，如果未提供则使用第一个支持的视觉模型
        if model:
            self.model_name = model
        else:
            try:
                from ..config.config_manager import ConfigManager
                config_mgr = ConfigManager()
                self.model_name = config_mgr.get("model.vision_model", self.SUPPORTED_VISION_MODELS[0])
            except ImportError:
                logger.debug("无法导入 ConfigManager，使用默认视觉模型")
                self.model_name = self.SUPPORTED_VISION_MODELS[0]
            except Exception as e:
                logger.warning(f"读取视觉模型配置失败: {e}，使用默认模型")
                self.model_name = self.SUPPORTED_VISION_MODELS[0]
        self.temperature = temperature if temperature is not None else ModelDefaults.TEMPERATURE
        self.max_tokens = max_tokens or ModelDefaults.MAX_TOKENS
        self.top_p = top_p if top_p is not None else ModelDefaults.TOP_P
        self.timeout = timeout or ModelDefaults.NVIDIA_TIMEOUT

        # 初始化客户端
        try:
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        except Exception as e:
            raise InitializationError("VisionModel", f"初始化失败: {e}")

        # 对话历史
        self.context_history: List[Dict[str, str]] = []

        # 系统提示词
        self.system_prompt = self._get_default_system_prompt()

        logger.info(f"视觉模型初始化成功: {self.model_name}")

    def _load_api_key(self) -> Optional[str]:
        """从环境变量或配置文件加载 API 密钥"""
        import os
        api_key = os.getenv("NVIDIA_API_KEY")
        if api_key:
            return api_key

        # 尝试从 .env 文件读取
        import re
        possible_paths = [
            Path(__file__).parent.parent / ".env",
            Path(__file__).parent.parent.parent / ".env",
        ]
        for config_path in possible_paths:
            if config_path.exists():
                try:
                    with open(config_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # 支持标准 .env 格式: NVIDIA_API_KEY=value
                        pattern = r'NVIDIA_API_KEY\s*=\s*([^\s#]+)'
                        match = re.search(pattern, content)
                        if match:
                            key_value = match.group(1)
                            if key_value.startswith("nvapi-"):
                                return key_value
                except Exception:
                    pass
        return None


    def _get_default_system_prompt(self) -> str:
        """获取默认系统提示词"""
        return """你是屏幕分析专家，擅长识别和理解屏幕内容。

你的任务：
1. 识别屏幕上的主要内容和场景类型
2. 检测重要的UI元素（按钮、输入框、菜单等）
3. 提取关键信息（数值、状态、文本内容）
4. 根据内容提供有用的建议或帮助

请用简洁、友好的中文回答。按照JSON格式返回结果：
{
  "scene_type": "场景类型(game/video/browser/document/chat/code/other)",
  "summary": "屏幕内容简短总结（10-20字）",
  "ui_elements": ["检测到的UI元素列表"],
  "key_info": {"关键信息": "值"},
  "suggested_action": "具体的、可操作的建议"
}
"""

    def generate_response(
        self,
        prompt: str,
        context: Dict[str, Any] = None
    ) -> str:
        """
        生成文本响应（仅文本模式）

        Args:
            prompt: 输入提示
            context: 上下文信息

        Returns:
            生成的响应文本
        """
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt}
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=self.temperature,
                top_p=self.top_p,
                max_tokens=self.max_tokens,
                timeout=self.timeout
            )

            content = response.choices[0].message.content

            # 保存历史
            self._update_history("user", prompt)
            self._update_history("assistant", content)

            return content

        except Exception as e:
            logger.error(f"生成响应失败: {e}")
            raise ModelInferenceError(self.model_name, str(e))

    def analyze_screen_content(
        self,
        text: str = None,
        ui_elements: List[str] = None,
        image: Union[str, PILImage.Image, bytes, Path] = None,
        additional_context: str = None
    ) -> Dict[str, Any]:
        """
        分析屏幕内容（多模态）

        Args:
            text: OCR识别的文本
            ui_elements: UI元素列表
            image: 图像（文件路径、PIL Image、bytes或Path对象）
            additional_context: 额外的上下文信息

        Returns:
            分析结果字典
        """
        ui_elements = ui_elements or []

        # 构建提示词
        prompt = self._build_vision_prompt(text, ui_elements, additional_context)

        # 转换图像为base64
        image_content = None
        if image is not None:
            image_content = self._encode_image(image)

        # 构建消息
        messages = [
            {"role": "system", "content": self.system_prompt},
        ]

        # 添加图像消息（如果有）
        user_message_content = []
        if image_content:
            user_message_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{image_content}"}
            })
        user_message_content.append({
            "type": "text",
            "text": prompt
        })
        messages.append({"role": "user", "content": user_message_content})

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=self.temperature,
                top_p=self.top_p,
                max_tokens=self.max_tokens,
                timeout=self.timeout
            )

            response_text = response.choices[0].message.content

            # 解析结果
            result = self._parse_vision_response(response_text, text, ui_elements)

            # 保存历史
            if image_content:
                history_msg = f"[图像分析] {len(ui_elements)}个UI元素, 文本长度{len(text) if text else 0}"
                self._update_history("user", history_msg)
            self._update_history("assistant", response_text)

            logger.info(f"屏幕分析完成，场景类型: {result.get('scene_type', 'unknown')}")
            return result

        except Exception as e:
            logger.error(f"屏幕分析失败: {e}")
            # 回退到纯文本分析
            if image_content:
                logger.info("回退到纯文本模式分析")
                return self._fallback_text_analysis(text, ui_elements, additional_context)
            raise ModelInferenceError(self.model_name, str(e))

    def _encode_image(self, image: Union[str, PILImage.Image, bytes, Path]) -> str:
        """
        将图像编码为base64字符串

        Args:
            image: 图像（多种格式）

        Returns:
            base64编码的图像
        """
        try:
            # 处理不同类型的图像输入
            pil_image: PILImage.Image

            if isinstance(image, str) or isinstance(image, Path):
                # 文件路径
                pil_image = PILImage.open(str(image))
            elif isinstance(image, bytes):
                # bytes数据
                pil_image = PILImage.open(io.BytesIO(image))
            elif isinstance(image, PILImage.Image):
                # 已经是PIL Image
                pil_image = image
            else:
                raise ValueError(f"不支持的图像类型: {type(image)}")

            # 转换为RGB
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')

            # 调整大小（限制最大尺寸）
            max_size = 2048
            width, height = pil_image.size
            if max(width, height) > max_size:
                ratio = max_size / max(width, height)
                new_size = (int(width * ratio), int(height * ratio))
                pil_image = pil_image.resize(new_size, PILImage.Resampling.LANCZOS)

            # 编码为base64
            buffered = io.BytesIO()
            pil_image.save(buffered, format="PNG", quality=95)
            img_bytes = buffered.getvalue()

            return base64.b64encode(img_bytes).decode('utf-8')

        except Exception as e:
            logger.error(f"图像编码失败: {e}")
            raise ModelInferenceError(self.model_name, f"图像编码失败: {e}")

    def _build_vision_prompt(
        self,
        text: str,
        ui_elements: List[str],
        additional_context: str
    ) -> str:
        """构建视觉分析提示词"""
        prompt_parts = []

        if text:
            prompt_parts.append(f"以下是图片中识别到的文本内容：\n{text[:2000]}\n")
        else:
            prompt_parts.append("请仔细查看这张图片。\n")

        prompt_parts.append("请按以下格式回复（使用Markdown格式）：\n")
        prompt_parts.append("## 识别内容\n")
        prompt_parts.append("请列出你在图片中看到的所有文字内容（包括按钮、标题、正文等）。\n\n")
        prompt_parts.append("## AI 回复\n")
        prompt_parts.append("请描述图片的内容，并给出你的理解和建议。\n")

        if additional_context:
            prompt_parts.append(f"\n补充信息：{additional_context}\n")

        return "".join(prompt_parts)

    def _parse_vision_response(
        self,
        response_text: str,
        text: str,
        ui_elements: List[str]
    ) -> Dict[str, Any]:
        """解析视觉分析响应"""
        try:
            # 尝试解析Markdown格式
            clean_response = response_text.strip()

            # 尝试提取"识别内容"和"AI回复"部分
            detected_text = ""
            ai_reply = ""

            if "## 识别内容" in clean_response:
                parts = clean_response.split("## AI 回复")
                if len(parts) >= 2:
                    # 提取识别内容
                    content_part = parts[0]
                    if "## 识别内容" in content_part:
                        detected_text = content_part.split("## 识别内容")[1].strip()
                    # 提取AI回复
                    ai_reply = parts[1].strip()
                else:
                    # 只有识别内容部分
                    if "## 识别内容" in clean_response:
                        detected_text = clean_response.split("## 识别内容")[1].strip()
                    ai_reply = clean_response
            else:
                # 没有明确分隔，整个作为AI回复
                detected_text = text or ""
                ai_reply = clean_response

            result = {
                "scene_type": self._infer_scene_type(text),
                "summary": ai_reply[:100] if ai_reply else "屏幕分析完成",
                "ui_elements": ui_elements,
                "suggested_action": "",
                "detected_text": detected_text,
                "ai_analysis": ai_reply,
                "confidence": 0.9,
                "analysis_method": f"vision_model_{self.model_name}"
            }

            return result

        except Exception as e:
            logger.warning(f"响应解析失败: {e}，使用原始响应")
            # 解析失败，直接使用原始响应
            return {
                "scene_type": "other",
                "summary": "屏幕分析完成",
                "ui_elements": ui_elements or [],
                "suggested_action": "",
                "detected_text": text or "",
                "ai_analysis": response_text,
                "confidence": 0.5,
                "analysis_method": f"vision_model_{self.model_name}"
            }

    def _infer_scene_type(self, text: str) -> str:
        """从文本推断场景类型"""
        if not text:
            return "other"

        text_lower = text.lower()

        scene_keywords = {
            "game": ["游戏", "血量", "hp", "得分", "分数", "level", "关卡", "boss"],
            "video": ["视频", "播放", "暂停", "音量", "进度", "movie", "youtube", "bilibili"],
            "browser": ["浏览器", "网址", "链接", "搜索", "http", "www", "网页"],
            "document": ["文档", "word", "pdf", "编辑", "保存", "excel", "ppt"],
            "chat": ["聊天", "消息", "对话", "微信", "qq", "钉钉", "whatsapp"],
            "code": ["代码", "编程", "python", "java", "function", "class", "import"]
        }

        for scene, keywords in scene_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return scene

        return "other"

    def _fallback_text_analysis(
        self,
        text: str,
        ui_elements: List[str],
        additional_context: str
    ) -> Dict[str, Any]:
        """回退到文本分析"""
        prompt = ""
        if text:
            prompt = f"请分析这个屏幕内容：{text[:500]}"
        else:
            prompt = "请告诉我你能帮用户做什么？"

        response = self.generate_response(prompt)

        return {
            "scene_type": self._infer_scene_type(text) if text else "other",
            "detected_text": text or "",
            "ui_elements": ui_elements,
            "ai_analysis": response,
            "suggested_action": response[:100],
            "confidence": 0.7,
            "analysis_method": f"vision_text_fallback_{self.model_name}"
        }

    def get_context_history(self) -> List[Dict[str, str]]:
        """获取上下文历史"""
        return self.context_history.copy()

    def clear_context(self):
        """清空上下文"""
        self.context_history.clear()
        logger.info("对话历史已清空")

    def _update_history(self, role: str, content: str):
        """更新对话历史"""
        self.context_history.append({"role": role, "content": content})

        # 限制历史长度
        max_len = ModelDefaults.MAX_HISTORY_MESSAGES * 2
        if len(self.context_history) > max_len:
            self.context_history = self.context_history[-max_len:]

    def get_available_models(self) -> List[str]:
        """获取可用的视觉模型列表"""
        return self.SUPPORTED_VISION_MODELS.copy()

    def switch_model(self, model_name: str):
        """切换模型"""
        old_model = self.model_name
        self.model_name = model_name
        logger.info(f"模型已从 {old_model} 切换到 {model_name}")

    def get_parameters(self) -> Dict[str, Any]:
        """获取当前参数"""
        return {
            "model": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p,
            "timeout": self.timeout
        }


class VisionModelFactory:
    """视觉模型工厂"""

    @staticmethod
    def create_model(
        api_key: str = None,
        model: str = None,
        base_url: str = None,
        **kwargs
    ) -> VisionModel:
        """
        创建视觉模型实例

        Args:
            api_key: API 密钥
            model: 模型名称
            base_url: API 基础 URL
            **kwargs: 其他参数

        Returns:
            VisionModel 实例
        """
        return VisionModel(
            api_key=api_key,
            base_url=base_url,
            model=model,
            **kwargs
        )


# 便捷函数
def create_vision_model(
    api_key: str = None,
    model: str = None,
    **kwargs
) -> VisionModel:
    """
    创建视觉模型（便捷函数）

    Args:
        api_key: API 密钥
        model: 模型名称
        **kwargs: 其他参数

    Returns:
        VisionModel 实例
    """
    return VisionModelFactory.create_model(api_key, model, **kwargs)
