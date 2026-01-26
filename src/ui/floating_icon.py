#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
悬浮图标窗口 - 桌面透明悬浮AI图标
"""

import logging
import os
import platform
import tkinter as tk

logger = logging.getLogger(__name__)


class FloatingIcon:
    """悬浮图标窗口类"""

    def __init__(self, on_click_callback=None):
        """
        初始化悬浮图标

        Args:
            on_click_callback: 点击图标时的回调函数
        """
        self.on_click_callback = on_click_callback

        # 创建主窗口
        self.root = tk.Tk()

        # 窗口状态
        self.drag_data = {"x": 0, "y": 0}
        self.dragging = False
        self.click_start = None  # 用于区分点击和拖拽

        # 全局快捷键和屏幕选择器
        self.hotkey_manager = None
        self.screen_selector = None
        self.pending_screenshot = None  # 待处理的截图

        # 设置窗口
        self.setup_window()

        # 创建图标
        self.create_icon()

        # 绑定事件
        self.bind_events()

        # 初始化全局快捷键（后台线程）
        self._init_hotkey_and_selector()

    def setup_window(self):
        """设置窗口属性"""
        # 窗口标题
        self.root.title("AI助手")

        # 小窗口尺寸
        icon_size = 64
        self.root.geometry(f"{icon_size}x{icon_size}")

        # 移除窗口边框
        self.root.overrideredirect(True)

        # 设置窗口置顶
        self.root.attributes("-topmost", True)

        # 设置窗口背景透明
        self.root.configure(bg="white")

        # Windows平台特定设置
        if platform.system() == "Windows":
            # 启用透明色
            self.root.wm_attributes("-transparentcolor", "white")

        # 设置初始位置（屏幕右下角）
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = screen_width - icon_size - 20
        y = screen_height - icon_size - 60
        self.root.geometry(f"{icon_size}x{icon_size}+{x}+{y}")

        # 隐藏窗口（默认不显示主窗口本身）
        self.root.withdraw()

    def create_icon(self):
        """创建图标标签"""
        # 使用大号emoji标签
        from ..config.defaults import WindowDefaults

        self.icon_label = tk.Label(
            self.root,
            text=WindowDefaults.DEFAULT_PET_EMOJI,
            font=(WindowDefaults.PET_FONT_NAME, WindowDefaults.PET_FONT_SIZE),
            bg="white",
            cursor="hand2",
        )
        self.icon_label.pack(fill=tk.BOTH, expand=True)

    def bind_events(self):
        """绑定事件"""
        # 左键按下 - 开始拖拽
        self.icon_label.bind("<Button-1>", self.on_press)
        # 左键释放 - 结束拖拽或执行点击
        self.icon_label.bind("<ButtonRelease-1>", self.on_release)
        # 鼠标移动 - 拖拽中
        self.icon_label.bind("<B1-Motion>", self.on_motion)

        # 右键菜单
        self.icon_label.bind("<Button-3>", self.show_context_menu)

        # 鼠标悬停效果
        self.icon_label.bind("<Enter>", self.on_hover)
        self.icon_label.bind("<Leave>", self.on_leave)

    def on_press(self, event):
        """鼠标按下事件"""
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
        self.click_start = (event.x_root, event.y_root)
        self.dragging = False

    def on_motion(self, event):
        """鼠标拖动事件"""
        if self.click_start:
            # 计算移动距离，判断是否是拖拽
            dx = event.x_root - self.click_start[0]
            dy = event.y_root - self.click_start[1]
            if abs(dx) > 5 or abs(dy) > 5:
                self.dragging = True

        # 计算新的窗口位置
        x = self.root.winfo_x() + event.x - self.drag_data["x"]
        y = self.root.winfo_y() + event.y - self.drag_data["y"]

        # 设置新位置
        self.root.geometry(f"+{x}+{y}")

    def on_release(self, event):
        """鼠标释放事件"""
        # 如果不是拖拽，则执行点击回调
        if not self.dragging and self.on_click_callback:
            self.on_click_callback()

        # 重置状态
        self.click_start = None
        self.dragging = False

    def on_hover(self, event):
        """鼠标悬停效果"""
        # 放大图标
        from ..config.defaults import WindowDefaults

        self.icon_label.config(
            font=(WindowDefaults.PET_FONT_NAME, int(WindowDefaults.PET_FONT_SIZE * 1.1))
        )

    def on_leave(self, event):
        """鼠标离开效果"""
        # 恢复图标大小
        from ..config.defaults import WindowDefaults

        self.icon_label.config(font=(WindowDefaults.PET_FONT_NAME, WindowDefaults.PET_FONT_SIZE))

    def show_context_menu(self, event):
        """显示右键菜单"""
        from ..config.defaults import AppInfo

        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(
            label=AppInfo.MENU_SETTINGS, command=lambda: self.on_context_menu_action("settings")
        )
        context_menu.add_separator()
        context_menu.add_command(
            label=AppInfo.MENU_EXIT, command=lambda: self.on_context_menu_action("exit")
        )
        context_menu.tk_popup(event.x_root, event.y_root)

    def on_context_menu_action(self, action):
        """处理右键菜单操作"""
        if action == "exit":
            self.root.quit()
        elif action == "settings":
            # 打开设置窗口
            try:
                logger.info("尝试打开设置窗口...")
                from .settings import SettingsWindow

                settings_window = SettingsWindow(self.root)
                logger.info("设置窗口创建成功")
                settings_window.show()
                logger.info("设置窗口显示成功")
            except Exception as e:
                logger.error(f"打开设置窗口失败: {e}", exc_info=True)
                # 显示错误消息框
                try:
                    import tkinter.messagebox as messagebox

                    messagebox.showerror("错误", f"无法打开设置窗口: {str(e)}")
                except Exception as msg_error:
                    logger.error(f"显示错误消息框也失败了: {msg_error}")
        # 其他操作由主窗口处理

    def show(self):
        """显示图标"""
        self.root.deiconify()

    def hide(self):
        """隐藏图标"""
        self.root.withdraw()

    def get_position(self):
        """获取图标位置"""
        return (self.root.winfo_x(), self.root.winfo_y())

    def set_position(self, x, y):
        """设置图标位置"""
        icon_size = 64
        self.root.geometry(f"{icon_size}x{icon_size}+{x}+{y}")

    def _init_hotkey_and_selector(self):
        """初始化全局快捷键和屏幕选择器"""
        try:
            from .global_hotkey_manager import GlobalHotkeyManager
            from .screen_selector import ScreenSelector

            # 创建屏幕选择器
            self.screen_selector = ScreenSelector(on_select_callback=self._on_region_selected)

            # 创建全局快捷键管理器，支持F2和F3
            hotkey_callbacks = {
                "f2": self._on_f2_pressed,
                "f3": self._on_f3_pressed
            }
            self.hotkey_manager = GlobalHotkeyManager(hotkey_callbacks)

            # 启动监听
            success = self.hotkey_manager.start_listening()
            if success:
                logger.info("全局快捷键监听已启动 (F2/F3触发屏幕选择)")
            else:
                logger.warning("全局快捷键监听启动失败，F2/F3功能不可用")

        except ImportError as e:
            logger.warning(f"全局快捷键功能初始化失败（需要安装 pynput）: {e}")
        except OSError as e:
            logger.warning(f"全局快捷键功能初始化失败（系统错误）: {e}")
        except Exception as e:
            logger.error(f"全局快捷键功能初始化失败: {e}", exc_info=True)

    def _on_f2_pressed(self):
        """F2快捷键处理"""
        logger.info("F2 快捷键触发，启动屏幕选择")
        if self.screen_selector:
            self.screen_selector.start_selection()

    def _on_f3_pressed(self):
        """F3快捷键处理 - OCR+翻译"""
        logger.info("F3 快捷键触发，启动屏幕选择")
        if self.screen_selector:
            # 为F3设置OCR专用回调
            self.screen_selector.on_select_callback = self._on_region_selected_ocr
            self.screen_selector.start_selection()

    def _on_region_selected(self, image_data: bytes, bbox: tuple):
        """区域选择完成回调"""
        logger.info(f"屏幕区域选择完成: {bbox}")

        try:
            # 保存截图到临时文件
            import tempfile
            import time

            # 创建临时文件
            temp_dir = tempfile.gettempdir()
            temp_file = os.path.join(temp_dir, "aiat_screenshot.png")

            # 保存图片
            with open(temp_file, "wb") as f:
                f.write(image_data)
            logger.info(f"截图已保存到临时文件: {temp_file}")

            # 创建触发文件，通知聊天窗口检查
            trigger_file = os.path.join(temp_dir, "aiat_trigger.flag")
            with open(trigger_file, "w") as f:
                f.write(str(bbox))
            logger.info(f"创建触发文件: {trigger_file}")

        except Exception as e:
            logger.error(f"保存截图失败: {e}", exc_info=True)
            return

        # 检查心跳（如果回调函数有check_heartbeat方法）
        heartbeat_ok = True
        if self.on_click_callback and hasattr(self.on_click_callback, "__self__"):
            try:
                launcher = self.on_click_callback.__self__
                if hasattr(launcher, "check_heartbeat"):
                    heartbeat_ok = launcher.check_heartbeat()
                    if not heartbeat_ok:
                        logger.warning("⚠️ 子进程无心跳，将在通知时触发重启")
            except Exception as e:
                logger.debug(f"检查心跳失败: {e}")

        # 不管聊天窗口是否打开，都通知它检查临时文件
        logger.info("截图已保存，等待聊天窗口处理...")

        # 等待一小段时间，确保文件写入磁盘
        time.sleep(0.2)  # 等待200ms

        # 总是通知聊天窗口检查临时文件
        # 这会触发build()中的_check_pending_screenshot()
        # 或者通过open_chat_window()创建强制检查标记
        if self.on_click_callback:
            logger.info("通知聊天窗口检查临时文件...")
            # 使用 after 避免阻塞
            self.root.after(100, self.on_click_callback)

        # 额外：在2秒后检查临时文件是否被处理
        def check_file_processed():
            import os
            import tempfile

            temp_file = os.path.join(tempfile.gettempdir(), "aiat_screenshot.png")
            if os.path.exists(temp_file):
                # 检查心跳
                if not heartbeat_ok:
                    logger.warning(f"⚠️ 截图文件未被处理，子进程心跳异常！文件: {temp_file}")
                else:
                    logger.warning(
                        f"⚠️ 截图文件未被处理！请检查聊天窗口的定期检查线程是否运行。文件: {temp_file}"
                    )
            else:
                logger.info("✓ 截图文件已被处理")

        self.root.after(2000, check_file_processed)

    def _on_region_selected_ocr(self, image_data: bytes, bbox: tuple):
        """F3区域选择完成回调 - 使用OCR专用文件名"""
        import tempfile
        import os
        import time

        logger.info(f"F3屏幕区域选择完成: {bbox}")

        try:
            # 保存到OCR专用临时文件
            temp_file = os.path.join(tempfile.gettempdir(), "aiat_ocr_screenshot.png")
            with open(temp_file, "wb") as f:
                f.write(image_data)

            logger.info(f"OCR截图已保存到临时文件: {temp_file}")

            # 创建OCR触发文件
            trigger_file = os.path.join(tempfile.gettempdir(), "aiat_ocr_trigger.flag")
            with open(trigger_file, "w") as f:
                f.write(str(bbox))

            logger.info(f"创建OCR触发文件: {trigger_file}")

        except Exception as e:
            logger.error(f"保存OCR截图失败: {e}", exc_info=True)
            return

        # 检查心跳（如果回调函数有check_heartbeat方法）
        heartbeat_ok = True
        if self.on_click_callback and hasattr(self.on_click_callback, "__self__"):
            try:
                launcher = self.on_click_callback.__self__
                if hasattr(launcher, "check_heartbeat"):
                    heartbeat_ok = launcher.check_heartbeat()
                    if not heartbeat_ok:
                        logger.warning("⚠️ 子进程无心跳，将在通知时触发重启")
            except Exception as e:
                logger.debug(f"检查心跳失败: {e}")

        # 通知子进程
        logger.info("OCR截图已保存，等待聊天窗口处理...")
        time.sleep(0.2)  # 等待200ms

        if self.on_click_callback:
            logger.info("通知聊天窗口检查OCR临时文件...")
            self.root.after(100, self.on_click_callback)

        # 恢复屏幕选择器的默认回调
        self.screen_selector.on_select_callback = self._on_region_selected