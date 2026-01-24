#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
常驻桌面AI宠物 - 主程序入口 (混合模式: Tkinter悬浮图标 + Flet聊天窗口)
"""

import os
import subprocess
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


class ChatWindowLauncher:
    """Flet聊天窗口启动器"""

    def __init__(self, model_config_loader):
        self.model_config_loader = model_config_loader
        self.is_chat_open = False
        self.chat_process = None
        self.log_file = None

        # 启动进程监控线程
        self._monitor_thread = None
        self._stop_monitor = False

    def check_heartbeat(self):
        """检查子进程心跳"""
        import os
        import tempfile
        import time

        heartbeat_file = os.path.join(tempfile.gettempdir(), "aiat_heartbeat.flag")

        if os.path.exists(heartbeat_file):
            try:
                with open(heartbeat_file, "r") as f:
                    heartbeat_data = f.read().strip()
                    # 心跳格式: timestamp:thread_id:loop_count
                    parts = heartbeat_data.split(":")
                    if parts:
                        last_heartbeat = float(parts[0])

                        # 如果超过20秒无心跳，认为进程可能已停止
                        if time.time() - last_heartbeat > 20:
                            logger.warning(f"子进程无心跳超过20秒 (上次心跳: {last_heartbeat})")
                            return False
                        else:
                            logger.debug(f"子进程心跳正常 (上次心跳: {last_heartbeat})")
                            return True
            except Exception as e:
                logger.warning(f"检查心跳文件失败: {e}")
                return False
        else:
            logger.debug("心跳文件不存在，子进程可能未启动")
            return False

    def _monitor_process(self):
        """监控子进程状态，检测进程退出"""
        if self.chat_process:
            # 等待进程退出
            exit_code = self.chat_process.wait()
            logger.info(f"Flet进程已退出 (PID: {self.chat_process.pid}, 返回码: {exit_code})")

            # 重置状态
            self.is_chat_open = False
            self.chat_process = None

            # 关闭日志文件
            if self.log_file:
                try:
                    self.log_file.close()
                except Exception:
                    pass
                self.log_file = None

    def is_process_alive(self):
        """检查进程是否仍然存活"""
        if self.chat_process is None:
            return False

        # 使用poll()检查进程状态（非阻塞）
        # 如果返回None，表示进程仍在运行
        # 如果返回退出码，表示进程已退出
        poll_result = self.chat_process.poll()
        return poll_result is None

    def trigger_force_check(self):
        """触发强制检查标记"""
        import os
        import tempfile
        import time

        force_check_file = os.path.join(tempfile.gettempdir(), "aiat_force_check.flag")
        try:
            with open(force_check_file, "w") as f:
                f.write(str(time.time()))
            logger.info(f"已创建强制检查标记: {force_check_file}")
            return True
        except Exception as e:
            logger.error(f"创建强制检查标记失败: {e}")
            return False

    def open_chat_window(self):
        """打开Flet聊天窗口（使用独立进程）"""
        import time

        # 总是尝试打开聊天窗口
        # 这样可以触发build()中的_check_pending_screenshot()，即使窗口已经打开
        # 检查现有进程是否还在运行
        if self.chat_process is not None:
            # 使用is_process_alive()检查
            if self.is_process_alive():
                # 进程仍在运行
                logger.info("聊天窗口进程正在运行 (PID: {})".format(self.chat_process.pid))

                # 检查心跳
                if not self.check_heartbeat():
                    logger.warning("子进程无心跳，可能已停止，准备重启")
                    # 终止旧进程
                    self._terminate_process()
                    # 继续下面的启动逻辑
                else:
                    # 心跳正常，创建强制检查标记
                    logger.info("心跳正常，创建强制检查标记以触发截图检查")
                    if self.trigger_force_check():
                        return
                    else:
                        # 如果创建强制检查标记失败，可能进程有问题，重启
                        logger.warning("创建强制检查标记失败，可能进程已异常")
                        self._terminate_process()
            else:
                # 进程已退出，清理状态
                poll_result = self.chat_process.poll()
                logger.info(f"检测到Flet进程已退出 (返回码: {poll_result})，重新打开")
                self.is_chat_open = False
                self.chat_process = None
                # 清理日志文件
                if self.log_file:
                    try:
                        self.log_file.close()
                    except Exception:
                        pass
                    self.log_file = None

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

            # 使用subprocess启动独立进程，捕获错误输出
            log_path = os.path.join(os.path.dirname(__file__), "..", "flet_chat_error.log")
            self.log_file = open(log_path, "w")

            self.chat_process = subprocess.Popen(
                [python_executable, script_path],
                stdout=self.log_file,
                stderr=subprocess.STDOUT,  # 错误也输出到同一个文件
                text=True,
                bufsize=1,  # 行缓冲
            )
            logger.info(f"Flet进程已启动，PID: {self.chat_process.pid}")

            self.is_chat_open = True
            logger.info("Flet聊天窗口已启动（独立进程）")

            # 启动进程监控线程
            self._monitor_thread = threading.Thread(target=self._monitor_process, daemon=True)
            self._monitor_thread.start()

            # 等待一小段时间，让子进程初始化
            time.sleep(0.5)

        except Exception as e:
            logger.error(f"Flet聊天窗口启动失败: {e}")
            # 清理资源
            if self.log_file:
                try:
                    self.log_file.close()
                except Exception:
                    pass
                self.log_file = None

    def _terminate_process(self):
        """终止当前聊天窗口进程"""
        if self.chat_process:
            logger.info(f"正在终止Flet进程 (PID: {self.chat_process.pid})")
            try:
                self.chat_process.terminate()
                self.chat_process.wait(timeout=3)
                logger.info("Flet进程已终止")
            except Exception as e:
                logger.warning(f"terminate()失败: {e}，尝试kill()")
                try:
                    self.chat_process.kill()
                    self.chat_process.wait(timeout=2)
                    logger.info("Flet进程已强制终止")
                except Exception as e2:
                    logger.error(f"kill()也失败: {e2}")
            finally:
                self.is_chat_open = False
                self.chat_process = None
                if self.log_file:
                    try:
                        self.log_file.close()
                    except Exception:
                        pass
                    self.log_file = None

    def _create_standalone_script(self, script_path):
        """创建独立的Flet聊天窗口脚本"""
        # 获取模型配置
        model_type = self.model_config_loader.get_model_type()
        model_config = self.model_config_loader.get_model_config(model_type)

        # 构建脚本内容
        script_content = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
独立的Flet聊天窗口 - 由混合模式主程序启动
"""

import sys
import os
import traceback
from pathlib import Path

# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG,
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# 获取当前脚本的绝对路径
script_dir = Path(__file__).parent
project_root = script_dir.parent.parent

# 添加项目根目录到Python路径
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(script_dir.parent))  # 添加src目录

# 设置工作目录为项目根目录
os.chdir(str(project_root))

def main(page):
    """Flet 主函数"""
    try:
        print("[DEBUG] main() 函数开始执行")

        # 重建模型配置
        from src.model.config_loader import model_config_loader
        from src.model.model_factory import create_model
        print("[DEBUG] 模块导入成功")

        # 创建模型
        model = create_model("{model_type}", {model_config})
        print(f"[DEBUG] 模型创建成功")

        # 启动Flet聊天窗口（禁用全局快捷键，避免与主进程冲突）
        from src.ui.flet_chat_window import FletChatWindow
        print("[DEBUG] FletChatWindow 导入成功")

        chat_app = FletChatWindow(model, title="AI助手 - 聊天窗口", enable_global_hotkey=False)
        print("[DEBUG] FletChatWindow 实例创建成功")

        print("[DEBUG] 开始调用 build(page)")
        chat_app.build(page)
        print("[DEBUG] build(page) 执行成功")

    except Exception as e:
        print(f"[ERROR] 独立Flet聊天窗口启动失败: {{e}}")
        traceback.print_exc()
        import flet as ft
        page.error = True

if __name__ == "__main__":
    import flet as ft
    print("[DEBUG] 程序启动，准备调用 ft.run(main)")
    ft.run(main)  # 使用位置参数，不是 target
'''

        # 写入脚本文件
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(script_content)

        logger.info(f"独立Flet脚本已写入: {script_path}")


def main():
    """主函数 - 混合模式：悬浮图标 + Flet聊天窗口"""
    logger.info("启动常驻桌面AI宠物应用 (混合模式)")

    try:
        # 导入核心模块（使用绝对导入）
        from src.config.config_manager import ConfigManager
        from src.model.config_loader import model_config_loader
        from src.model.model_factory import create_model
        from src.ui.floating_icon import FloatingIcon

        # 记录系统信息
        logger_manager.log_system_info()

        # 初始化配置管理器
        config_manager = ConfigManager()

        # 验证配置
        if not config_manager.validate_config():
            logger.warning("配置验证失败，使用默认配置")
            config_manager.reset_to_default()

        # 初始化模型
        model_type = model_config_loader.get_model_type()

        try:
            # 使用统一的配置接口获取模型配置
            model_config = model_config_loader.get_model_config(model_type)

            logger.info(f"正在初始化模型: {model_type}")
            logger.debug(f"模型配置: {model_config}")

            _ = create_model(model_type, model_config)
            logger.info(f"模型初始化成功: {model_type}")

        except Exception as e:
            logger.error(f"初始化 {model_type} 模型失败: {e}")
            # 尝试重新加载配置（热插拔）
            try:
                logger.info("尝试重新加载配置...")
                model_config_loader.reload_config()
                model_config = model_config_loader.get_model_config(model_type)
                _ = create_model(model_type, model_config)
                logger.info(f"重新加载配置后模型初始化成功: {model_type}")
            except Exception as retry_e:
                logger.warning(f"重试后仍然失败，使用 MockModel: {retry_e}")
                from src.model.mock_model import MockModel

                _ = MockModel()

        # 创建Flet聊天窗口启动器
        chat_launcher = ChatWindowLauncher(model_config_loader)

        # 初始化悬浮图标（点击打开Flet聊天窗口）
        floating_icon = FloatingIcon(on_click_callback=chat_launcher.open_chat_window)

        # 显示图标
        floating_icon.show()

        logger.info("混合模式启动成功：悬浮图标已显示，点击打开Flet聊天窗口")

        # 启动 Tkinter 主循环
        floating_icon.root.mainloop()

    except Exception as e:
        logger.error(f"应用启动失败: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
