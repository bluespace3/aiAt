#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自定义异常类 - 项目专用的异常类型定义

此模块定义了桌面助手项目的自定义异常类体系，
用于更精确地捕获和处理不同类型的错误。
"""

from typing import Optional, Any


# ==================== 基础异常类 ====================
class PetHelperException(Exception):
    """桌面助手基础异常类

    所有项目自定义异常的基类。
    """

    def __init__(self, message: str, details: Optional[dict] = None):
        """
        初始化异常

        Args:
            message: 错误消息
            details: 额外的错误详情（可选）
        """
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.details:
            return f"{self.message} - 详情: {self.details}"
        return self.message


# ==================== 配置相关异常 ====================
class ConfigurationError(PetHelperException):
    """配置错误异常

    当配置加载、验证或应用失败时抛出。
    """


class ConfigFileNotFoundError(ConfigurationError):
    """配置文件未找到异常"""

    def __init__(self, file_path: str):
        super().__init__(
            f"配置文件未找到: {file_path}",
            {"file_path": file_path}
        )
        self.file_path = file_path


class ConfigValidationError(ConfigurationError):
    """配置验证失败异常"""

    def __init__(self, config_key: str, expected: Any, actual: Any):
        super().__init__(
            f"配置验证失败: {config_key}",
            {"config_key": config_key, "expected": expected, "actual": actual}
        )
        self.config_key = config_key


class ConfigParseError(ConfigurationError):
    """配置解析失败异常"""

    def __init__(self, file_path: str, parse_error: str):
        super().__init__(
            f"配置文件解析失败: {file_path}",
            {"file_path": file_path, "parse_error": parse_error}
        )


# ==================== 语音相关异常 ====================
class VoiceError(PetHelperException):
    """语音处理错误异常基类"""


class VoiceRecognitionError(VoiceError):
    """语音识别失败异常"""

    def __init__(self, message: str = "语音识别失败"):
        super().__init__(message)


class VoiceDeviceNotFoundError(VoiceError):
    """语音设备未找到异常"""

    def __init__(self, device_type: str = "麦克风"):
        super().__init__(
            f"语音设备未找到: {device_type}",
            {"device_type": device_type}
        )
        self.device_type = device_type


class VoicePermissionError(VoiceError):
    """语音权限错误异常"""

    def __init__(self, permission: str):
        super().__init__(
            f"缺少必要的语音权限: {permission}",
            {"permission": permission}
        )


class TTSError(VoiceError):
    """文字转语音错误异常"""

    def __init__(self, message: str = "文字转语音失败"):
        super().__init__(message)


# ==================== 屏幕相关异常 ====================
class ScreenError(PetHelperException):
    """屏幕处理错误异常基类"""


class OCRError(ScreenError):
    """OCR识别失败异常"""

    def __init__(self, message: str = "OCR识别失败"):
        super().__init__(message)


class ScreenshotError(ScreenError):
    """截图失败异常"""

    def __init__(self, reason: str = "未知原因"):
        super().__init__(
            f"截图失败: {reason}",
            {"reason": reason}
        )


class ScreenPermissionError(ScreenError):
    """屏幕访问权限错误异常"""

    def __init__(self):
        super().__init__(
            "缺少屏幕访问权限",
            {"required_permission": "screen_capture"}
        )


# ==================== AI模型相关异常 ====================
class ModelError(PetHelperException):
    """AI模型错误异常基类"""


class ModelLoadError(ModelError):
    """模型加载失败异常"""

    def __init__(self, model_name: str, reason: str = "未知原因"):
        super().__init__(
            f"模型加载失败: {model_name}",
            {"model_name": model_name, "reason": reason}
        )
        self.model_name = model_name


class ModelInferenceError(ModelError):
    """模型推理失败异常"""

    def __init__(self, model_name: str, error: str):
        super().__init__(
            f"模型推理失败: {model_name}",
            {"model_name": model_name, "error": error}
        )


class ModelNotAvailableError(ModelError):
    """模型不可用异常"""

    def __init__(self, model_name: str):
        super().__init__(
            f"模型不可用: {model_name}",
            {"model_name": model_name}
        )


class ModelTimeoutError(ModelError):
    """模型响应超时异常"""

    def __init__(self, model_name: str, timeout: float):
        super().__init__(
            f"模型响应超时: {model_name} ({timeout}秒)",
            {"model_name": model_name, "timeout": timeout}
        )


class ModelAPIError(ModelError):
    """模型API调用错误异常"""

    def __init__(self, api_endpoint: str, status_code: int = None, error: str = None):
        details = {"api_endpoint": api_endpoint}
        if status_code:
            details["status_code"] = status_code
        if error:
            details["error"] = error

        message = f"模型API调用失败: {api_endpoint}"
        if status_code:
            message += f" (状态码: {status_code})"

        super().__init__(message, details)
        self.api_endpoint = api_endpoint
        self.status_code = status_code


# ==================== 安全相关异常 ====================
class SecurityError(PetHelperException):
    """安全错误异常基类"""


class PermissionDeniedError(SecurityError):
    """权限拒绝异常"""

    def __init__(self, permission: str):
        super().__init__(
            f"权限拒绝: {permission}",
            {"permission": permission}
        )


class DataFilterError(SecurityError):
    """数据过滤错误异常"""

    def __init__(self, filter_type: str, reason: str):
        super().__init__(
            f"数据过滤失败: {filter_type}",
            {"filter_type": filter_type, "reason": reason}
        )


class SecurityValidationError(SecurityError):
    """安全验证失败异常"""

    def __init__(self, validation_type: str, reason: str):
        super().__init__(
            f"安全验证失败: {validation_type}",
            {"validation_type": validation_type, "reason": reason}
        )


# ==================== 网络相关异常 ====================
class NetworkError(PetHelperException):
    """网络错误异常基类"""


class ConnectionError(NetworkError):
    """连接错误异常"""

    def __init__(self, endpoint: str, reason: str = "未知原因"):
        super().__init__(
            f"连接失败: {endpoint}",
            {"endpoint": endpoint, "reason": reason}
        )


class RequestTimeoutError(NetworkError):
    """请求超时异常"""

    def __init__(self, url: str, timeout: float):
        super().__init__(
            f"请求超时: {url} ({timeout}秒)",
            {"url": url, "timeout": timeout}
        )


class APIError(NetworkError):
    """API错误异常"""

    def __init__(self, endpoint: str, status_code: int, error_message: str = None):
        details = {"endpoint": endpoint, "status_code": status_code}
        if error_message:
            details["error_message"] = error_message

        message = f"API错误: {endpoint} (状态码: {status_code})"
        if error_message:
            message += f" - {error_message}"

        super().__init__(message, details)
        self.endpoint = endpoint
        self.status_code = status_code


# ==================== 文件系统相关异常 ====================
class FileSystemError(PetHelperException):
    """文件系统错误异常基类"""


class FileNotFoundError(FileSystemError):
    """文件未找到异常"""

    def __init__(self, file_path: str):
        super().__init__(
            f"文件未找到: {file_path}",
            {"file_path": file_path}
        )
        self.file_path = file_path


class DirectoryNotFoundError(FileSystemError):
    """目录未找到异常"""

    def __init__(self, dir_path: str):
        super().__init__(
            f"目录未找到: {dir_path}",
            {"dir_path": dir_path}
        )
        self.dir_path = dir_path


class FileWriteError(FileSystemError):
    """文件写入失败异常"""

    def __init__(self, file_path: str, reason: str = "未知原因"):
        super().__init__(
            f"文件写入失败: {file_path}",
            {"file_path": file_path, "reason": reason}
        )


class FileReadError(FileSystemError):
    """文件读取失败异常"""

    def __init__(self, file_path: str, reason: str = "未知原因"):
        super().__init__(
            f"文件读取失败: {file_path}",
            {"file_path": file_path, "reason": reason}
        )


# ==================== UI相关异常 ====================
class UIError(PetHelperException):
    """UI错误异常基类"""


class WindowError(UIError):
    """窗口错误异常"""

    def __init__(self, message: str):
        super().__init__(message)


class WidgetError(UIError):
    """组件错误异常"""

    def __init__(self, widget_name: str, reason: str = "未知原因"):
        super().__init__(
            f"组件错误: {widget_name}",
            {"widget_name": widget_name, "reason": reason}
        )


# ==================== 性能相关异常 ====================
class PerformanceError(PetHelperException):
    """性能错误异常基类"""


class ResourceLimitExceededError(PerformanceError):
    """资源超出限制异常"""

    def __init__(self, resource_type: str, current: float, limit: float):
        super().__init__(
            f"资源超出限制: {resource_type}",
            {"resource_type": resource_type, "current": current, "limit": limit}
        )


# ==================== 插件相关异常 ====================
class PluginError(PetHelperException):
    """插件错误异常基类"""


class PluginLoadError(PluginError):
    """插件加载失败异常"""

    def __init__(self, plugin_name: str, reason: str = "未知原因"):
        super().__init__(
            f"插件加载失败: {plugin_name}",
            {"plugin_name": plugin_name, "reason": reason}
        )


class PluginNotFoundError(PluginError):
    """插件未找到异常"""

    def __init__(self, plugin_name: str):
        super().__init__(
            f"插件未找到: {plugin_name}",
            {"plugin_name": plugin_name}
        )


class PluginVersionError(PluginError):
    """插件版本不兼容异常"""

    def __init__(self, plugin_name: str, required_version: str, actual_version: str = None):
        details = {
            "plugin_name": plugin_name,
            "required_version": required_version
        }
        if actual_version:
            details["actual_version"] = actual_version

        message = f"插件版本不兼容: {plugin_name} (需要: {required_version}"
        if actual_version:
            message += f", 当前: {actual_version}"
        message += ")"

        super().__init__(message, details)


# ==================== 上下文管理相关异常 ====================
class ContextError(PetHelperException):
    """上下文管理错误异常基类"""


class ContextOverflowError(ContextError):
    """上下文溢出异常"""

    def __init__(self, current_length: int, max_length: int):
        super().__init__(
            f"上下文超出最大长度",
            {"current_length": current_length, "max_length": max_length}
        )


class ContextNotFoundError(ContextError):
    """上下文未找到异常"""

    def __init__(self, context_id: str):
        super().__init__(
            f"上下文未找到: {context_id}",
            {"context_id": context_id}
        )


# ==================== 初始化相关异常 ====================
class InitializationError(PetHelperException):
    """初始化错误异常基类"""

    def __init__(self, component: str, reason: str = "初始化失败"):
        super().__init__(
            f"{component} 初始化失败: {reason}",
            {"component": component, "reason": reason}
        )
        self.component = component


# ==================== 输入验证相关异常 ====================
class ValidationError(PetHelperException):
    """输入验证错误异常"""

    def __init__(self, field_name: str, value: Any, error_message: str = None):
        details = {"field_name": field_name, "value": value}
        if error_message:
            details["error_message"] = error_message

        message = f"输入验证失败: {field_name}"
        if error_message:
            message += f" - {error_message}"

        super().__init__(message, details)
        self.field_name = field_name
        self.value = value


# ==================== 异常处理工具函数 ====================
def handle_exception(exception: Exception, context: str = None, logger=None) -> str:
    """
    处理异常并返回用户友好的错误消息

    Args:
        exception: 捕获的异常
        context: 错误发生的上下文（可选）
        logger: 日志记录器（可选）

    Returns:
        用户友好的错误消息
    """
    if isinstance(exception, PetHelperException):
        message = str(exception)
    else:
        message = f"发生未预期的错误: {str(exception)}"

    if context:
        message = f"[{context}] {message}"

    # 记录日志
    if logger:
        if isinstance(exception, PetHelperException):
            logger.warning(message)
        else:
            logger.error(message, exc_info=True)

    return message
