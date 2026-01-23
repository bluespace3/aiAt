#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
常驻桌面AI宠物 - 主程序入口 (混合模式: Tkinter悬浮图标 + Flet聊天窗口)
"""

import os
import sys
import threading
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


import subprocess
import sys
import os


class ChatWindowLauncher:
    """Flet聊天窗口启动器"""

    def __init__(self, model_config_loader):
        self.model_config_loader = model_config_loader
        self.is_chat_open = False
        self.chat_process = None

    def open_chat_window(self):
        """打开Flet聊天窗口（使用独立进程）"""
        if self.is_chat_open:
            return

        try:
            logger.info("开始创建Flet聊天窗口独立进程...")

            # 获取当前Python解释器路径
            python_executable = sys.executable
            logger.info(f"Python解释器路径: {python_executable}")

            # 构建Flet聊天窗口脚本路径
            script_path = os.path.join(os.path.dirname(__file__), "flet_chat_standalone.py")
            logger.info(f"Flet脚本路径: {script_path}")

            # 创建独立的Flet聊天窗口脚本
            self._create_standalone_script(script_path)
            logger.info("Flet脚本创建成功")

            # 使用subprocess启动独立进程
            self.chat_process = subprocess.Popen([
                python_executable,
                script_path
            ])
            logger.info(f"Flet进程已启动，PID: {self.chat_process.pid}")

            self.is_chat_open = True
            logger.info("Flet聊天窗口已启动（独立进程）")

        except Exception as e:
            logger.error(f"Flet聊天窗口启动失败: {e}")

    def _create_standalone_script(self, script_path):
        """创建独立的Flet聊天窗口脚本"""
        # 获取模型配置
        model_type = self.model_config_loader.get_model_type()
        model_config = self.model_config_loader.get_model_config(model_type)
        api_key = self.model_config_loader.get_api_key()

        # 构建脚本内容
        script_content = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
独立的Flet聊天窗口 - 由混合模式主程序启动
"""

import sys
import os
from pathlib import Path

# 获取当前脚本的绝对路径
script_dir = Path(__file__).parent
project_root = script_dir.parent.parent

# 添加项目根目录到Python路径
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(script_dir.parent))  # 添加src目录

# 设置工作目录为项目根目录
os.chdir(str(project_root))

def main():
    try:
        # 重建模型配置
        from src.model.config_loader import model_config_loader
        from src.model.model_factory import create_model

        # 从环境变量或直接配置重建模型
        model_config = {{
            "type": "{model_type}",
            "model": "{model_config.get('model', '')}",
            "api_key": "{api_key}",
            "temperature": {model_config.get('temperature', 0.7)},
            "max_tokens": {model_config.get('max_tokens', 1000)},
            "top_p": {model_config.get('top_p', 0.95)},
            "enable_stream": {model_config.get('enable_stream', True)},
            "enable_thinking": {model_config.get('enable_thinking', True)}
        }}

        # 创建模型
        model = create_model("{model_type}", model_config)

        # 启动Flet聊天窗口
        from src.ui.flet_chat_window import FletChatWindow
        import flet as ft

        chat_app = FletChatWindow(model, title="AI助手 - 聊天窗口")
        ft.app(target=chat_app.build)

    except Exception as e:
        print(f"独立Flet聊天窗口启动失败: {{e}}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
'''

        # 写入脚本文件
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)


def main():
    """主函数 - 混合模式"""
    logger.info("启动常驻桌面AI宠物应用 (混合模式: Tkinter悬浮图标 + Flet聊天窗口)")

    try:
        # 导入核心模块（使用绝对导入）
        from src.config.config_manager import ConfigManager
        from src.ui.floating_icon import FloatingIcon
        from src.model.mock_model import MockModel
        from src.voice.voice_manager import VoiceManager
        from src.screen.screen_manager import ScreenManager
        from src.security.security_manager import SecurityManager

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

        # 初始化模型 - 使用统一的配置加载器
        from src.model.config_loader import model_config_loader

        model_type = model_config_loader.get_model_type()
        model = None

        try:
            from src.model.model_factory import create_model

            # 使用统一的配置接口获取模型配置
            model_config = model_config_loader.get_model_config(model_type)

            logger.info(f"正在初始化模型: {model_type}")
            logger.debug(f"模型配置: {model_config}")

            model = create_model(model_type, model_config)
            logger.info(f"模型初始化成功: {model_type}")

        except Exception as e:
            logger.error(f"初始化 {model_type} 模型失败: {e}")
            # 尝试重新加载配置（热插拔）
            try:
                logger.info("尝试重新加载配置...")
                model_config_loader.reload_config()
                model_config = model_config_loader.get_model_config(model_type)
                model = create_model(model_type, model_config)
                logger.info(f"重新加载配置后模型初始化成功: {model_type}")
            except Exception as retry_e:
                logger.warning(f"重试后仍然失败，使用 MockModel: {retry_e}")
                from src.model.mock_model import MockModel
                model = MockModel()

        # 创建聊天窗口启动器
        chat_launcher = ChatWindowLauncher(model_config_loader)

        # 创建悬浮图标（使用原来的Tkinter实现）
        def on_icon_click():
            """悬浮图标点击回调"""
            logger.info("悬浮图标被点击，正在启动Flet聊天窗口...")
            chat_launcher.open_chat_window()

        floating_icon = FloatingIcon(on_click_callback=on_icon_click)
        floating_icon.show()

        # 初始化语音交互管理器（可选）
        try:
            voice_manager = VoiceManager(config_manager.get_section("voice"))
        except Exception as e:
            logger.warning(f"语音管理器初始化失败: {e}")
            voice_manager = None

        # 初始化屏幕感知管理器（可选）
        try:
            screen_manager = ScreenManager(config_manager.get_section("screen"))
        except Exception as e:
            logger.warning(f"屏幕管理器初始化失败: {e}")
            screen_manager = None

        # 根据配置设置默认模式
        default_mode = config_manager.get("mode.default_mode", "silent")
        if default_mode == "companion":
            from src.modes.companion_mode import CompanionMode
            companion_mode = CompanionMode(model, floating_icon, config_manager.get_section("mode"))
            companion_mode.activate()
        else:
            from src.modes.silent_mode import SilentMode
            # 创建兼容的UI对象
            class HybridUI:
                def __init__(self, icon, launcher):
                    self.icon = icon
                    self.launcher = launcher

                def update_status(self, message):
                    print(f"[状态] {message}")

                def add_message(self, message_type, content):
                    print(f"[{message_type}] {content}")

            hybrid_ui = HybridUI(floating_icon, chat_launcher)
            silent_mode = SilentMode(model, hybrid_ui, config_manager.get_section("mode"))
            silent_mode.activate()

        # 启动Tkinter主循环
        floating_icon.root.mainloop()

    except Exception as e:
        logger.error(f"应用启动失败: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()