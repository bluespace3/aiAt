#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
常驻桌面AI宠物 - 主程序入口
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径（这样可以使用 src.xxx 的绝对导入）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 转换相对导入为绝对导入：当前目录作为 src 包
# 将 src 目录也添加到路径以便导入
src_dir = Path(__file__).parent
sys.path.insert(0, str(src_dir))

# 初始化日志管理器
from src.utils.logger import LoggerManager
logger_manager = LoggerManager()
logger = logger_manager.get_logger(__name__)

def main():
    """主函数"""
    logger.info("启动常驻桌面AI宠物应用")

    try:
        # 导入核心模块（使用绝对导入）
        from src.config.config_manager import ConfigManager
        from src.ui.pet_window import AIPetWindow
        from src.model.mock_model import MockModel
        from src.voice.voice_manager import VoiceManager
        from src.screen.screen_manager import ScreenManager
        from src.security.security_manager import SecurityManager
        from src.utils.performance import PerformanceMonitor

        # 记录系统信息
        logger_manager.log_system_info()

        # 初始化配置管理器
        config_manager = ConfigManager()

        # 验证配置
        if not config_manager.validate_config():
            logger.warning("配置验证失败，使用默认配置")
            config_manager.reset_to_default()

        # 初始化安全与隐私管理器
        security_manager = SecurityManager(config_manager.get_section("security"))

        # 检查基本权限
        if not security_manager.can_run_basic_features():
            logger.error("缺少必要权限，无法运行基本功能")
            sys.exit(1)

        # 初始化性能监控器
        performance_monitor = PerformanceMonitor(config_manager.get_section("performance"))
        performance_monitor.start_monitoring(
            lambda metrics: logger_manager.log_performance_metrics(metrics)
        )

        # 初始化模型
        model_type = config_manager.get("model.type", "mock")
        model = None

        if model_type == "nvidia":
            try:
                from src.model.model_factory import create_model
                # 构建模型配置
                model_config = {}
                # 从配置中读取可选参数
                if config_manager.get("model.model"):
                    model_config["model"] = config_manager.get("model.model")
                if config_manager.get("model.temperature"):
                    model_config["temperature"] = config_manager.get("model.temperature")
                if config_manager.get("model.max_tokens"):
                    model_config["max_tokens"] = config_manager.get("model.max_tokens")
                if config_manager.get("model.top_p"):
                    model_config["top_p"] = config_manager.get("model.top_p")

                model = create_model(model_type, model_config)
                logger.info(f"模型初始化成功: {model_type}")

            except Exception as e:
                logger.error(f"初始化 {model_type} 模型失败: {e}")
                # 尝试重新加载配置（热插拔）
                try:
                    from src.model.model_config import model_config_manager
                    model_config_manager.reload_config()
                    # 再次尝试
                    model = create_model(model_type, model_config)
                    logger.info(f"重新加载配置后模型初始化成功: {model_type}")
                except Exception as retry_e:
                    logger.warning(f"重试后仍然失败，使用 MockModel: {retry_e}")
                    from src.model.mock_model import MockModel
                    model = MockModel()
        else:
            # 非 NVIDIA 模型
            try:
                from src.model.model_factory import create_model
                model = create_model(model_type)
                logger.info(f"模型初始化成功: {model_type}")
            except Exception as e:
                logger.warning(f"初始化 {model_type} 模型失败: {e}，使用 MockModel")
                from src.model.mock_model import MockModel
                model = MockModel()

        # 初始化AI宠物窗口（传入模型）
        pet_window = AIPetWindow(model=model)

        # 初始化语音交互管理器
        voice_manager = VoiceManager(config_manager.get_section("voice"))

        # 初始化屏幕感知管理器
        screen_manager = ScreenManager(config_manager.get_section("screen"))

        # 根据配置设置默认模式
        default_mode = config_manager.get("mode.default_mode", "silent")
        if default_mode == "companion":
            from src.modes.companion_mode import CompanionMode
            companion_mode = CompanionMode(model, pet_window, config_manager.get_section("mode"))
            companion_mode.activate()
        else:
            from src.modes.silent_mode import SilentMode
            silent_mode = SilentMode(model, pet_window, config_manager.get_section("mode"))
            silent_mode.activate()

        # 启动应用
        pet_window.run()

    except Exception as e:
        logger.error(f"应用启动失败: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()