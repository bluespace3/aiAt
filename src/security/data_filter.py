#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
敏感信息过滤器 - 屏蔽密码、账号等敏感内容
"""

import logging
import re
from typing import List, Dict, Optional
from functools import lru_cache
from threading import RLock

from ..config.defaults import SecurityDefaults, RegexDefaults

logger = logging.getLogger(__name__)


class DataFilter:
    """敏感信息过滤器类 - 使用缓存的正则表达式提升性能"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.enabled = self.config.get("enabled", True)

        # 正则表达式缓存（使用线程锁保证安全）
        self._pattern_cache: Dict[str, re.Pattern] = {}
        self._cache_lock = RLock()

        # 敏感信息正则表达式模式 - 从配置常量加载
        self.sensitive_patterns = RegexDefaults.SENSITIVE_PATTERNS.copy()

        # 自定义敏感词列表
        self.custom_sensitive_words = self.config.get("custom_words", [])

        # 替换策略 - 使用配置常量
        self.replacement_char = self.config.get(
            "replacement_char",
            SecurityDefaults.DEFAULT_REPLACEMENT_CHAR
        )
        self.replacement_strategy = self.config.get(
            "replacement_strategy",
            SecurityDefaults.DEFAULT_REPLACEMENT_STRATEGY
        )

    def _get_compiled_pattern(self, pattern_name: str) -> Optional[re.Pattern]:
        """
        获取编译后的正则表达式（带缓存）

        Args:
            pattern_name: 模式名称

        Returns:
            编译后的正则表达式对象
        """
        with self._cache_lock:
            if pattern_name in self._pattern_cache:
                return self._pattern_cache[pattern_name]

            if pattern_name not in self.sensitive_patterns:
                return None

            try:
                # 编译正则表达式并缓存
                compiled = re.compile(
                    self.sensitive_patterns[pattern_name],
                    flags=re.MULTILINE | re.IGNORECASE
                )
                self._pattern_cache[pattern_name] = compiled
                logger.debug(f"已缓存正则表达式模式: {pattern_name}")
                return compiled
            except re.error as e:
                logger.error(f"编译正则表达式失败 {pattern_name}: {e}")
                return None

    def filter_text(self, text: str) -> str:
        """
        过滤文本中的敏感信息

        Args:
            text: 输入文本

        Returns:
            过滤后的文本
        """
        if not self.enabled or not text:
            return text

        try:
            filtered_text = text

            # 应用正则表达式模式（使用缓存的编译后的模式）
            for pattern_name in self.sensitive_patterns.keys():
                if self.config.get(f"filter_{pattern_name}", True):
                    compiled_pattern = self._get_compiled_pattern(pattern_name)
                    if compiled_pattern:
                        filtered_text = self._apply_pattern_filter(
                            filtered_text,
                            compiled_pattern,
                            pattern_name
                        )

            # 应用自定义敏感词
            for word in self.custom_sensitive_words:
                if word in filtered_text:
                    filtered_text = filtered_text.replace(
                        word,
                        self._get_replacement(len(word))
                    )

            logger.debug(
                f"敏感信息过滤完成，原文长度: {len(text)}, "
                f"过滤后长度: {len(filtered_text)}"
            )
            return filtered_text

        except Exception as e:
            logger.error(f"敏感信息过滤失败: {e}")
            return text

    def filter_analysis_result(self, analysis_result: Dict) -> Dict:
        """
        过滤分析结果中的敏感信息

        Args:
            analysis_result: 分析结果字典

        Returns:
            过滤后的分析结果字典
        """
        if not self.enabled or not analysis_result:
            return analysis_result

        try:
            filtered_result = analysis_result.copy()

            # 过滤检测到的文本
            if "detected_text" in filtered_result:
                filtered_result["detected_text"] = self.filter_text(
                    filtered_result["detected_text"]
                )

            # 过滤关键信息
            if "key_info" in filtered_result:
                filtered_result["key_info"] = self._filter_key_info(
                    filtered_result["key_info"]
                )

            # 过滤建议操作
            if "suggested_action" in filtered_result:
                filtered_result["suggested_action"] = self.filter_text(
                    filtered_result["suggested_action"]
                )

            logger.debug("分析结果敏感信息过滤完成")
            return filtered_result

        except Exception as e:
            logger.error(f"分析结果过滤失败: {e}")
            return analysis_result

    def _apply_pattern_filter(
        self,
        text: str,
        pattern: re.Pattern,
        pattern_name: str
    ) -> str:
        """应用正则表达式模式过滤（使用预编译的对象）"""
        try:
            def replace_match(match):
                matched_text = match.group(0)
                if self.replacement_strategy == "mask":
                    return self._get_replacement(len(matched_text))
                elif self.replacement_strategy == "remove":
                    return ""
                elif self.replacement_strategy == "hash":
                    import hashlib
                    return hashlib.md5(matched_text.encode()).hexdigest()[:8]
                else:
                    return self._get_replacement(len(matched_text))

            return pattern.sub(replace_match, text)

        except Exception as e:
            logger.warning(f"模式 {pattern_name} 过滤失败: {e}")
            return text

    def _filter_key_info(self, key_info: Dict) -> Dict:
        """过滤关键信息中的敏感内容"""
        filtered_key_info = {}
        for key, value in key_info.items():
            if isinstance(value, str):
                filtered_key_info[key] = self.filter_text(value)
            else:
                filtered_key_info[key] = value
        return filtered_key_info

    def _get_replacement(self, length: int) -> str:
        """获取替换字符串"""
        if self.replacement_strategy == "mask":
            return self.replacement_char * length
        elif self.replacement_strategy == "fixed":
            return SecurityDefaults.FIXED_REPLACEMENT_TEXT
        else:
            return self.replacement_char * min(
                length,
                SecurityDefaults.MIN_REPLACEMENT_LENGTH
            )

    def add_sensitive_pattern(self, name: str, pattern: str):
        """
        添加自定义敏感信息模式

        Args:
            name: 模式名称
            pattern: 正则表达式
        """
        self.sensitive_patterns[name] = pattern
        # 清除缓存，强制重新编译
        with self._cache_lock:
            if name in self._pattern_cache:
                del self._pattern_cache[name]
        logger.info(f"已添加敏感信息模式: {name}")

    def add_sensitive_word(self, word: str):
        """添加敏感词"""
        if word not in self.custom_sensitive_words:
            self.custom_sensitive_words.append(word)
            logger.info(f"已添加敏感词: {word}")

    def remove_sensitive_word(self, word: str):
        """移除敏感词"""
        if word in self.custom_sensitive_words:
            self.custom_sensitive_words.remove(word)
            logger.info(f"已移除敏感词: {word}")

    def enable_filtering(self, enable: bool):
        """启用/禁用过滤"""
        self.enabled = enable
        logger.info(f"敏感信息过滤 {'启用' if enable else '禁用'}")

    def get_filtered_patterns(self) -> List[str]:
        """获取当前启用的过滤模式列表"""
        enabled_patterns = []
        for pattern_name in self.sensitive_patterns.keys():
            if self.config.get(f"filter_{pattern_name}", True):
                enabled_patterns.append(pattern_name)
        return enabled_patterns

    def is_enabled(self) -> bool:
        """检查过滤是否启用"""
        return self.enabled

    def clear_pattern_cache(self):
        """清除正则表达式缓存"""
        with self._cache_lock:
            self._pattern_cache.clear()
        logger.info("已清除正则表达式缓存")

    def get_cache_size(self) -> int:
        """获取缓存大小"""
        with self._cache_lock:
            return len(self._pattern_cache)
