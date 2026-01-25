#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多模态分析模块 - 调试阶段使用规则引擎进行简单分析
"""

import logging
import re
from threading import RLock
from typing import Dict
from typing import Dict as TypingDict
from typing import List, Optional

from PIL import Image

logger = logging.getLogger(__name__)


class MultimodalAnalyzer:
    """多模态分析器（调试阶段）- 使用缓存的正则表达式提升性能"""

    def __init__(self, config: dict = None):
        self.config = config or {}

        # 预定义的场景关键词
        self.scene_keywords = {
            "game": [
                "血",
                "生命",
                "HP",
                "MP",
                "得分",
                "分数",
                "level",
                "关卡",
                "boss",
                "怪物",
                "敌人",
                "技能",
                "装备",
                "金币",
                "经验",
                "升级",
            ],
            "video": [
                "播放",
                "暂停",
                "停止",
                "音量",
                "进度",
                "视频",
                "movie",
                "film",
                "youtube",
                "bilibili",
                "netflix",
                "腾讯视频",
                "爱奇艺",
                "优酷",
            ],
            "browser": [
                "http",
                "https",
                "www",
                "网址",
                "链接",
                "搜索",
                "google",
                "baidu",
                "浏览器",
                "chrome",
                "firefox",
                "edge",
                "safari",
                "网页",
                "网站",
            ],
            "document": [
                "文档",
                "word",
                "pdf",
                "excel",
                "ppt",
                "编辑",
                "保存",
                "打印",
                "格式",
                "字体",
                "段落",
                "表格",
                "图片",
                "页眉",
                "页脚",
            ],
            "chat": [
                "消息",
                "聊天",
                "对话",
                "发送",
                "接收",
                "在线",
                "offline",
                "群聊",
                "私聊",
                "表情",
                "文件",
                "语音",
                "视频通话",
                "微信",
                "QQ",
                "钉钉",
            ],
            "code": [
                "代码",
                "编程",
                "python",
                "java",
                "javascript",
                "html",
                "css",
                "function",
                "class",
                "import",
                "def",
                "return",
                "console",
                "log",
            ],
        }

        # UI元素识别规则
        self.ui_patterns: TypingDict[str, str] = {
            "button": r"(按钮|button|click|点击)",
            "input": r"(输入框|input|text|password|用户名|密码)",
            "menu": r"(菜单|menu|dropdown|下拉)",
            "checkbox": r"(复选框|checkbox|勾选)",
            "radio": r"(单选框|radio|选项)",
            "slider": r"(滑块|slider|进度条)",
        }

        # 关键信息提取规则
        self.info_patterns: TypingDict[str, str] = {
            "hp": r"血量[:：]?\s*(\d+)",
            "score": r"(得分|分数)[:：]?\s*(\d+)",
            "time": r"(\d+:\d+:\d+|\d+:\d+)",
            "url": r"https?://[^\s]+",
            "word_count": r"字数[:：]?\s*(\d+)",
        }

        # 正则表达式缓存
        self._pattern_cache: Dict[str, re.Pattern] = {}
        self._cache_lock = RLock()

    def _get_compiled_pattern(self, pattern_str: str) -> re.Pattern:
        """
        获取编译后的正则表达式（带缓存）

        Args:
            pattern_str: 正则表达式字符串

        Returns:
            编译后的正则表达式对象
        """
        with self._cache_lock:
            if pattern_str in self._pattern_cache:
                return self._pattern_cache[pattern_str]

            try:
                compiled = re.compile(pattern_str, flags=re.IGNORECASE)
                self._pattern_cache[pattern_str] = compiled
                logger.debug(f"已缓存正则表达式: {pattern_str[:30]}...")
                return compiled
            except re.error as e:
                logger.error(f"编译正则表达式失败: {e}")
                return re.compile(pattern_str)  # 失败则返回默认编译

    def analyze_screen_content(self, text: str, image: Optional[Image.Image] = None) -> Dict:
        """
        分析屏幕内容

        Args:
            text: OCR识别的文本
            image: 屏幕截图（可选，调试阶段可能不使用）

        Returns:
            分析结果字典
        """
        try:
            # 识别场景类型
            scene_type = self._detect_scene_type(text)

            # 识别UI元素
            ui_elements = self._detect_ui_elements(text)

            # 提取关键信息
            key_info = self._extract_key_info(text, scene_type)

            # 生成建议操作
            suggested_action = self._generate_suggested_action(scene_type, key_info)

            result = {
                "scene_type": scene_type,
                "detected_text": text,
                "ui_elements": ui_elements,
                "key_info": key_info,
                "suggested_action": suggested_action,
                "confidence": 0.8,  # 调试阶段固定置信度
                "analysis_method": "rule_engine",  # 规则引擎
            }

            logger.info(f"屏幕内容分析完成，场景类型: {scene_type}")
            return result

        except Exception as e:
            logger.error(f"屏幕内容分析失败: {e}")
            return {
                "scene_type": "unknown",
                "detected_text": text,
                "ui_elements": [],
                "key_info": {},
                "suggested_action": "无法分析当前屏幕内容",
                "confidence": 0.0,
                "analysis_method": "rule_engine",
            }

    def _detect_scene_type(self, text: str) -> str:
        """检测场景类型"""
        if not text:
            return "unknown"

        text_lower = text.lower()

        # 计算每个场景的匹配分数
        scores = {}
        for scene, keywords in self.scene_keywords.items():
            score = sum(1 for keyword in keywords if keyword.lower() in text_lower)
            scores[scene] = score

        # 返回最高分的场景
        best_scene = max(scores, key=scores.get)
        if scores[best_scene] > 0:
            return best_scene
        else:
            return "unknown"

    def _detect_ui_elements(self, text: str) -> List[str]:
        """检测UI元素（使用缓存的正则表达式）"""
        if not text:
            return []

        detected_elements = []
        text_lower = text.lower()

        for element_type, pattern in self.ui_patterns.items():
            compiled_pattern = self._get_compiled_pattern(pattern)
            if compiled_pattern.search(text_lower):
                detected_elements.append(element_type)

        return detected_elements

    def _extract_key_info(self, text: str, scene_type: str) -> Dict:
        """提取关键信息（使用缓存的正则表达式）"""
        key_info: Dict[str, any] = {}

        if scene_type == "game":
            # 提取游戏相关数据
            hp_pattern = self._get_compiled_pattern(self.info_patterns["hp"])
            hp_match = hp_pattern.search(text)
            if hp_match:
                key_info["hp"] = int(hp_match.group(1))

            score_pattern = self._get_compiled_pattern(self.info_patterns["score"])
            score_match = score_pattern.search(text)
            if score_match:
                key_info["score"] = int(score_match.group(2))

        elif scene_type == "video":
            # 提取视频相关信息
            time_pattern = self._get_compiled_pattern(self.info_patterns["time"])
            time_match = time_pattern.search(text)
            if time_match:
                key_info["current_time"] = time_match.group(1)

        elif scene_type == "browser":
            # 提取URL或搜索关键词
            url_pattern = self._get_compiled_pattern(self.info_patterns["url"])
            url_match = url_pattern.search(text)
            if url_match:
                key_info["url"] = url_match.group(0)

        elif scene_type == "document":
            # 提取文档相关信息
            word_count_pattern = self._get_compiled_pattern(self.info_patterns["word_count"])
            word_count_match = word_count_pattern.search(text)
            if word_count_match:
                key_info["word_count"] = int(word_count_match.group(1))

        return key_info

    def _generate_suggested_action(self, scene_type: str, key_info: Dict) -> str:
        """生成建议操作"""
        suggestions = {
            "game": "检测到游戏界面！需要我帮你查看血量或得分吗？",
            "video": "检测到视频播放器！需要暂停或调整音量吗？",
            "browser": "检测到浏览器！需要我帮你查找页面上的信息吗？",
            "document": "检测到文档编辑！需要我帮你总结内容吗？",
            "chat": "检测到聊天界面！需要我帮你回复消息吗？",
            "code": "检测到代码编辑！需要我帮你解释这段代码吗？",
            "unknown": "我已经分析了当前屏幕内容，有什么我可以帮您的吗？",
        }

        return suggestions.get(scene_type, suggestions["unknown"])

    def add_scene_keywords(self, scene_type: str, keywords: List[str]):
        """添加场景关键词"""
        if scene_type not in self.scene_keywords:
            self.scene_keywords[scene_type] = []
        self.scene_keywords[scene_type].extend(keywords)
        logger.info(f"已添加 {len(keywords)} 个关键词到场景 '{scene_type}'")

    def add_ui_pattern(self, element_type: str, pattern: str):
        """
        添加UI元素识别模式

        Args:
            element_type: UI元素类型
            pattern: 正则表达式模式
        """
        self.ui_patterns[element_type] = pattern
        # 清除缓存，强制重新编译
        with self._cache_lock:
            if pattern in self._pattern_cache:
                del self._pattern_cache[pattern]
        logger.info(f"已添加UI模式 '{element_type}': {pattern}")

    def add_info_pattern(self, pattern_name: str, pattern: str):
        """
        添加关键信息提取模式

        Args:
            pattern_name: 模式名称
            pattern: 正则表达式
        """
        self.info_patterns[pattern_name] = pattern
        logger.info(f"已添加信息提取模式 '{pattern_name}': {pattern}")

    def get_supported_scenes(self) -> List[str]:
        """获取支持的场景类型"""
        return list(self.scene_keywords.keys())

    def get_supported_ui_elements(self) -> List[str]:
        """获取支持的UI元素类型"""
        return list(self.ui_patterns.keys())

    def clear_pattern_cache(self):
        """清除正则表达式缓存"""
        with self._cache_lock:
            self._pattern_cache.clear()
        logger.info("已清除多模态分析器的正则表达式缓存")

    def get_cache_size(self) -> int:
        """获取缓存大小"""
        with self._cache_lock:
            return len(self._pattern_cache)
