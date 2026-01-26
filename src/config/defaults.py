#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置常量定义 - 统一管理项目中的硬编码值
"""

from enum import Enum
from typing import Final


# ==================== 窗口配置 ====================
class WindowDefaults:
    """窗口配置常量"""

    # 窗口尺寸
    WINDOW_WIDTH: Final[int] = 300
    WINDOW_HEIGHT: Final[int] = 400

    # 透明度范围
    MIN_TRANSPARENCY: Final[float] = 0.1
    MAX_TRANSPARENCY: Final[float] = 1.0
    DEFAULT_TRANSPARENCY: Final[float] = 0.9

    # 宠物表情/图标
    DEFAULT_PET_EMOJI: Final[str] = "🤖"
    PET_FONT_NAME: Final[str] = "Arial"
    PET_FONT_SIZE: Final[int] = 48

    # 背景颜色
    DEFAULT_BG_COLOR: Final[str] = "white"
    WINDOWS_TRANSPARENT_COLOR: Final[str] = "white"

    # 悬浮图标配置
    ICON_SIZE: Final[int] = 64
    ICON_FONT_SIZE: Final[int] = 48
    ICON_HOVER_SCALE: Final[float] = 1.1
    ICON_DRAG_THRESHOLD: Final[int] = 5

    # 聊天框配置
    CHAT_WIDTH: Final[int] = 600
    CHAT_HEIGHT: Final[int] = 500
    CHAT_MIN_WIDTH: Final[int] = 400
    CHAT_MIN_HEIGHT: Final[int] = 300
    CHAT_INPUT_FONT_SIZE: Final[int] = 10
    CHAT_DISPLAY_FONT_SIZE: Final[int] = 10


# ==================== 日志配置 ====================
class LogDefaults:
    """日志配置常量"""

    # 日志文件
    DEFAULT_LOG_FILE: Final[str] = "ai_pet.log"
    CUSTOM_LOG_FILE: Final[str] = "custom.log"
    TEST_LOG_FILE: Final[str] = "test.log"

    # 日志轮转
    MAX_FILE_SIZE_BYTES: Final[int] = 10 * 1024 * 1024  # 10MB
    BACKUP_COUNT: Final[int] = 5

    # 日志级别
    DEFAULT_LOG_LEVEL: Final[str] = "INFO"
    LOG_LEVELS: Final[tuple] = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

    # 日志清理
    LOG_RETENTION_DAYS: Final[int] = 30

    # 日志格式
    LOG_FORMAT: Final[str] = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_DATE_FORMAT: Final[str] = "%Y-%m-%d %H:%M:%S"


# ==================== 性能配置 ====================
class PerformanceDefaults:
    """性能监控配置常量"""

    # 监控间隔（秒）
    MONITORING_INTERVAL: Final[float] = 5.0

    # 使用率阈值
    CPU_THRESHOLD: Final[float] = 80.0
    MEMORY_THRESHOLD: Final[float] = 80.0
    DISK_THRESHOLD: Final[float] = 90.0

    # 性能指标历史
    METRICS_HISTORY_MAX_LENGTH: Final[int] = 1000
    METRICS_HISTORY_DEFAULT_KEEP: Final[int] = 100

    # 排序选项
    DEFAULT_METRICS_COUNT: Final[int] = 10


# ==================== 语音配置 ====================
class VoiceDefaults:
    """语音配置常量"""

    # 语音识别
    DEFAULT_LANGUAGE: Final[str] = "zh-CN"
    DEFAULT_ENERGY_THRESHOLD: Final[int] = 300
    MIN_ENERGY_THRESHOLD: Final[int] = 50
    MAX_ENERGY_THRESHOLD: Final[int] = 4000

    # 采样率
    DEFAULT_SAMPLE_RATE: Final[int] = 16000
    SAMPLE_RATE_LOW: Final[int] = 8000
    SAMPLE_RATE_HIGH: Final[int] = 48000

    # TTS设置
    DEFAULT_VOICE_RATE: Final[int] = 150
    MIN_VOICE_RATE: Final[int] = 50
    MAX_VOICE_RATE: Final[int] = 300
    DEFAULT_VOLUME: Final[float] = 0.8
    DEFAULT_AUTO_TTS_ENABLED: Final[bool] = True

    # 语音识别超时
    LISTEN_TIMEOUT: Final[float] = 5.0
    PHRASE_TIME_LIMIT: Final[float] = 10.0
    PAUSE_THRESHOLD: Final[float] = 0.8

    # 静音校准
    CALIBRATION_DURATION: Final[float] = 1.0


# ==================== 屏幕配置 ====================
class ScreenDefaults:
    """屏幕配置常量"""

    # OCR配置
    DEFAULT_OCR_LANGUAGE: Final[str] = "chi_sim+eng"
    ENGLISH_OCR_LANGUAGE: Final[str] = "eng"
    CHINESE_OCR_LANGUAGE: Final[str] = "chi_sim"

    # PSM模式 (Page Segmentation Modes)
    PSM_MODES = {
        0: "Orientation and script detection (OSD) only.",
        1: "Automatic page segmentation with OSD.",
        2: "Automatic page segmentation, but no OSD, or OCR.",
        3: "Fully automatic page segmentation, but no OSD. (Default)",
        4: "Assume a single column of text of variable sizes.",
        5: "Assume a single uniform block of vertically aligned text.",
        6: "Assume a single uniform block of text.",
        7: "Treat the image as a single text line.",
        8: "Treat the image as a single word.",
        9: "Treat the image as a single word in a circle.",
        10: "Treat the image as a single character.",
        11: "Sparse text. Find as much text as possible in no particular order.",
        12: "Sparse text with OSD.",
        13: "Raw line. Treat the image as a single text line,",
    }
    DEFAULT_PSM_MODE: Final[int] = 3

    # OEM模式 (OCR Engine Modes)
    OEM_MODES = {
        0: "Legacy engine only.",
        1: "Neural nets LSTM engine only.",
        2: "Legacy + LSTM engines.",
        3: "Default, based on what is available.",
    }
    DEFAULT_OEM_MODE: Final[int] = 3

    # 图像预处理
    DEFAULT_CONTRAST_FACTOR: Final[float] = 1.5
    MIN_CONTRAST_FACTOR: Final[float] = 1.0
    MAX_CONTRAST_FACTOR: Final[float] = 3.0
    DEFAULT_RESIZE_FACTOR: Final[float] = 1.0
    BINARIZE_THRESHOLD: Final[int] = 128

    # 分析间隔
    DEFAULT_ANALYSIS_INTERVAL: Final[float] = 2.0
    MIN_ANALYSIS_INTERVAL: Final[float] = 0.5
    MAX_ANALYSIS_INTERVAL: Final[float] = 30.0

    # Vosk模型路径
    DEFAULT_VOSK_MODEL_PATH: Final[str] = "models/vosk-model-small-cn-0.22"


# ==================== 模式配置 ====================
class ModeDefaults:
    """模式配置常量"""

    # 应用模式
    class AppMode(Enum):
        """应用模式枚举"""

        SILENT = "silent"  # 静音模式
        COMPANION = "companion"  # 陪伴模式

    # 灵敏度级别
    class Sensitivity(Enum):
        """灵敏度枚举"""

        LOW = "low"
        MEDIUM = "medium"
        HIGH = "high"

    DEFAULT_MODE: Final[str] = AppMode.SILENT.value
    DEFAULT_SENSITIVITY: Final[str] = Sensitivity.MEDIUM.value

    # 唤醒词
    WAKE_WORDS: Final[list] = ["小助手", "你好", "hello"]


# ==================== 安全配置 ====================
class SecurityDefaults:
    """安全配置常量"""

    # 数据过滤
    class ReplacementStrategy(Enum):
        """替换策略枚举"""

        MASK = "mask"  # 用*号掩码
        REMOVE = "remove"  # 删除
        HASH = "hash"  # 用哈希值替换
        FIXED = "fixed"  # 固定文本替换

    DEFAULT_REPLACEMENT_CHAR: Final[str] = "*"
    DEFAULT_REPLACEMENT_STRATEGY: Final[str] = ReplacementStrategy.MASK.value
    FIXED_REPLACEMENT_TEXT: Final[str] = "[SENSITIVE]"
    MIN_REPLACEMENT_LENGTH: Final[int] = 10

    # 敏感信息类型
    SENSITIVE_TYPES: Final[list] = [
        "password",
        "email",
        "phone",
        "id_card",
        "bank_card",
        "credit_card",
        "ip_address",
        "url_token",
        "file_path",
        "social_security",
    ]

    # 权限标志
    MICROPHONE_PERMISSION: Final[bool] = True
    SCREEN_CAPTURE_PERMISSION: Final[bool] = True
    KEYBOARD_MONITORING_PERMISSION: Final[bool] = False
    MOUSE_MONITORING_PERMISSION: Final[bool] = False
    FILE_ACCESS_PERMISSION: Final[bool] = False
    NETWORK_ACCESS_PERMISSION: Final[bool] = True

    # 本地处理
    LOCAL_PROCESSING_ONLY: Final[bool] = True
    LOG_SENSITIVE_DATA: Final[bool] = False
    AUTO_CLEANUP: Final[bool] = True


# ==================== 模型配置 ====================
class ModelDefaults:
    """模型配置常量"""

    class ModelType(Enum):
        """模型类型枚举"""

        MOCK = "mock"  # 模拟模型
        OLLAMA = "ollama"  # Ollama本地模型
        NVIDIA = "nvidia"  # NVIDIA API
        OPENAI = "openai"  # OpenAI API
        ANTHROPIC = "anthropic"  # Anthropic Claude

    DEFAULT_MODEL: Final[str] = ModelType.MOCK.value

    # 统一的模型名称配置
    TEXT_MODEL_NAME: Final[str] = "openai/gpt-oss-120b"
    VISION_MODEL_NAME: Final[str] = "meta/llama-3.2-90b-vision-instruct"

    # Ollama配置
    OLLAMA_DEFAULT_HOST: Final[str] = "http://localhost:11434"
    OLLAMA_DEFAULT_MODEL: Final[str] = "llama3"
    OLLAMA_SUPPORTED_MODELS: Final[list] = [
        "llama3",
        "llama3:8b",
        "llama3:70b",
        "qwen",
        "qwen2",
        "qwen:7b",
        "qwen:14b",
        "gemma",
        "gemma:2b",
        "gemma:7b",
    ]
    OLLAMA_TIMEOUT: Final[int] = 60

    # NVIDIA配置
    NVIDIA_DEFAULT_MODEL: Final[str] = "z-ai/glm4.7"
    NVIDIA_ALTERNATIVE_MODELS: Final[list] = [
        "z-ai/glm4.7",
        "deepseek-ai/deepseek-v3.2",
        "deepseek-ai/deepseek-r1",
        "meta/llama-3.1-405b-instruct",
        "meta/llama-3.1-70b-instruct",
        "meta/llama-3.1-8b-instruct",
        "microsoft/phi-3-medium-128k-instruct",
        "mistralai/mistral-large",
    ]
    NVIDIA_API_BASE_URL: Final[str] = "https://integrate.api.nvidia.com/v1"
    NVIDIA_CHAT_COMPLETIONS_PATH: Final[str] = "/chat/completions"
    NVIDIA_TIMEOUT: Final[int] = 120

    # NVIDIA 流式输出配置
    NVIDIA_STREAM_ENABLED: Final[bool] = True
    NVIDIA_THINKING_ENABLED: Final[bool] = True
    NVIDIA_STREAM_DELAY: Final[float] = 0.01  # 流式输出延迟（秒）

    # 通用配置
    MAX_TOKENS: Final[int] = 2048
    TEMPERATURE: Final[float] = 0.7
    TOP_P: Final[float] = 0.9

    # 上下文管理
    MAX_CONTEXT_LENGTH: Final[int] = 8192
    MAX_HISTORY_MESSAGES: Final[int] = 10
    MIN_HISTORY_MESSAGES: Final[int] = 3


# ==================== 外观配置 ====================
class AppearanceDefaults:
    """外观配置常量"""

    # 窗口设置
    DEFAULT_ALWAYS_ON_TOP: Final[bool] = True
    DEFAULT_SHOW_TRAY_ICON: Final[bool] = True

    # 颜色配置
    DEFAULT_BG_COLOR: Final[str] = "white"
    WINDOWS_TRANSPARENT_COLOR: Final[str] = "white"

    # 动画配置
    ANIMATION_DURATION_MS: Final[int] = 200
    BLINK_INTERVAL_MS: Final[int] = 5000


# ==================== 错误配置 ====================
class ErrorDefaults:
    """错误处理配置常量"""

    # 重试配置
    MAX_RETRY_ATTEMPTS: Final[int] = 3
    RETRY_DELAY_BASE: Final[float] = 1.0
    RETRY_DELAY_MAX: Final[float] = 10.0

    # 超时配置
    NETWORK_TIMEOUT: Final[float] = 30.0
    API_TIMEOUT: Final[float] = 60.0
    FILE_OPERATION_TIMEOUT: Final[float] = 10.0


# ==================== 正则表达式缓存 ====================
class RegexDefaults:
    """正则表达式配置常量"""

    # 敏感信息过滤器使用的正则表达式
    SENSITIVE_PATTERNS: Final[dict] = {
        "password": r"(?i)(password|passwd|pwd|口令|密码)[:：\s]*[^\s]+",
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "phone": r"(?<!\d)(1[3-9]\d{9})(?!\d)",
        "id_card": r"(?<!\d)(\d{17}[\dXx]|\d{15})(?!\d)",
        "bank_card": r"(?<!\d)(\d{16}|\d{19})(?!\d)",
        "credit_card": r"(?<!\d)(\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4})(?!\d)",
        "ip_address": r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b",
        "url_token": r"(?i)(token|api[_-]?key|access[_-]?token)[:：\s]*[a-zA-Z0-9_-]+",
        "file_path": r"(?i)(c:\\|/home/|/Users/)[^:\n\r]*",
        "social_security": r"(?<!\d)(\d{3}-\d{2}-\d{4})(?!\d)",
    }

    # 正则表达式编译标志
    DEFAULT_REGEX_FLAGS: Final = 0
    MULTI_LINE_FLAG: Final = 0  # re.MULTILINE 将在使用时动态导入
    IGNORECASE_FLAG: Final = 0  # re.IGNORECASE 将在使用时动态导入


# ==================== 翻译配置 ====================
class TranslationDefaults:
    """翻译配置常量"""

    # 默认翻译方向
    DEFAULT_TARGET_LANG: Final[str] = "zh"  # 中文
    DEFAULT_SOURCE_LANG: Final[str] = "auto"

    # 支持的目标语言
    SUPPORTED_TARGET_LANGUAGES: Final[dict] = {
        "zh": "中文",
        "en": "English",
        "ja": "日本語",
        "ko": "한국어"
    }

# ==================== 应用信息 ====================
class AppInfo:
    """应用信息常量"""

    NAME: Final[str] = "AI宠物小助手"
    VERSION: Final[str] = "0.1.0"
    AUTHOR: Final[str] = "Your Name"
    DESCRIPTION: Final[str] = "常驻桌面AI宠物应用"

    # 窗口标题
    WINDOW_TITLE: Final[str] = "AI宠物小助手"
    SETTINGS_WINDOW_TITLE: Final[str] = "设置"

    # 菜单项目
    MENU_TOGGLE_MODE: Final[str] = "切换模式"
    MENU_SETTINGS: Final[str] = "设置"
    MENU_EXIT: Final[str] = "退出"

    # 状态消息
    STATUS_READY: Final[str] = "准备就绪！"
    STATUS_SILENT_ACTIVATED: Final[str] = "静音模式激活！"
    STATUS_COMPANION_ACTIVATED: Final[str] = "陪伴模式激活！"


# ==================== 按钮文本 ====================
class ButtonLabels:
    """按钮文本常量"""

    BTN_TOGGLE_TO_COMPANION: Final[str] = "切换到陪伴模式"
    BTN_TOGGLE_TO_SILENT: Final[str] = "切换到静音模式"
    BTN_SETTINGS: Final[str] = "设置"
    BTN_EXIT: Final[str] = "退出"
    BTN_SAVE: Final[str] = "保存"
    BTN_CANCEL: Final[str] = "取消"
    BTN_APPLY: Final[str] = "应用"


# ==================== 屏幕分析配置 ====================
class ScreenAnalysisDefaults:
    """屏幕分析配置常量"""

    # 快捷键
    SCREEN_CAPTURE_HOTKEY: Final[str] = "f2"

    # 图片限制
    MAX_UPLOAD_IMAGE_SIZE_MB: Final[float] = 10.0
    MAX_IMAGE_WIDTH: Final[int] = 4096
    MAX_IMAGE_HEIGHT: Final[int] = 4096

    # 选择器配置
    SELECTOR_OPACITY: Final[float] = 0.3
    SELECTOR_MIN_SIZE: Final[int] = 10  # 最小选择区域（像素）
    SELECTOR_BORDER_COLOR: Final[str] = "#00FF00"  # 绿色边框
    SELECTOR_BORDER_WIDTH: Final[int] = 2

    # 支持的图片格式
    SUPPORTED_IMAGE_FORMATS: Final[tuple] = ("png", "jpg", "jpeg", "bmp", "gif", "webp")

    # 分析提示
    ANALYZING_MESSAGE: Final[str] = "📷 正在分析..."
    ANALYSIS_TIMEOUT: Final[int] = 60  # 分析超时时间（秒）
