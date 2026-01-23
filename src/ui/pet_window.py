#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI宠物窗口 - 悬浮图标 + 聊天框窗口
"""

import tkinter as tk
from tkinter import ttk
import threading
from .floating_icon import FloatingIcon
from .chat_window import ChatWindow
from .tray_icon import TrayIcon
from ..config.defaults import (
    WindowDefaults,
    AppInfo,
    LogDefaults
)


class AIPetWindow:
    """AI宠物主窗口类 - 集成悬浮图标和聊天框"""

    def __init__(self, model=None):
        # 隐藏的主窗口（仅用于Tkinter初始化）
        self.root = tk.Tk()
        self.root.withdraw()  # 隐藏主窗口

        self.model = model
        self.tray_icon = None
        self.qt_app = None  # PyQt6 QApplication 实例

        # 创建悬浮图标
        self.floating_icon = FloatingIcon(on_click_callback=self.open_chat)

        # 聊天框窗口（初始为None，点击时创建）
        self.chat_window = None

        # 设置托盘图标
        self.setup_tray_icon()

    def open_chat(self):
        """打开聊天框"""
        from .pyqt_chat_window import PyQtChatWindow
        from PyQt6.QtWidgets import QApplication

        # 确保 QApplication 已创建（PyQt6 要求）
        if not QApplication.instance():
            # 创建 QApplication 实例（仅第一次需要）
            self.qt_app = QApplication([])
            # 启动 PyQt6 事件处理定时器
            self.root.after(100, self._process_qt_events)
        else:
            # 使用已存在的 QApplication
            self.qt_app = QApplication.instance()

        if self.chat_window is None or not self.chat_window.isVisible():
            # 使用 PyQt6 聊天窗口
            self.chat_window = PyQtChatWindow(model=self.model)

        # 显示窗口
        self.chat_window.show()
        self.chat_window.raise_()
        self.chat_window.activateWindow()

    def _process_qt_events(self):
        """处理 PyQt6 事件（在 Tkinter 事件循环中调用）"""
        if self.qt_app:
            self.qt_app.processEvents()
        # 继续定时器
        self.root.after(100, self._process_qt_events)

    def toggle_chat(self):
        """切换聊天框显示/隐藏"""
        if self.chat_window is None or not self.chat_window.isVisible():
            self.open_chat()
        elif self.chat_window.isVisible():
            self.chat_window.hide()
        else:
            self.chat_window.show()

    def show_icon(self):
        """显示悬浮图标"""
        self.floating_icon.show()

    def hide_icon(self):
        """隐藏悬浮图标"""
        self.floating_icon.hide()

    def setup_tray_icon(self):
        """设置系统托盘图标"""
        try:
            self.tray_icon = TrayIcon(self)
            # 在后台线程中运行托盘图标
            tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
            tray_thread.start()
        except Exception as e:
            print(f"创建托盘图标失败: {e}")
            self.tray_icon = None

    def update_status(self, message: str):
        """更新状态信息（线程安全）"""
        # 对于悬浮图标模式，状态信息显示在聊天框中
        # 使用 after() 方法在主线程中执行UI更新，避免 "main thread is not in main loop" 错误
        if self.chat_window and self.chat_window.window.winfo_exists():
            try:
                self.root.after(0, lambda: self._safe_add_message(message))
            except Exception:
                pass  # UI可能已关闭，忽略错误

    def _safe_add_message(self, message: str):
        """安全地添加消息（在主线程中调用）"""
        try:
            if hasattr(self.chat_window, '_add_message'):
                self.chat_window._add_message("system", message)
        except Exception:
            pass  # 忽略UI更新错误

    def quit_app(self):
        """退出应用"""
        self.root.quit()

    def get_icon_position(self):
        """获取悬浮图标位置"""
        return self.floating_icon.get_position()

    def set_icon_position(self, x, y):
        """设置悬浮图标位置"""
        self.floating_icon.set_position(x, y)

    def run(self):
        """运行应用"""
        try:
            # 显示悬浮图标
            self.show_icon()

            # 切换到悬浮图标窗口的事件循环
            # 注意：由于使用overrideredirect，需要特殊处理
            self.floating_icon.root.mainloop()

        except KeyboardInterrupt:
            self.quit_app()
        except tk.TclError as e:
            # 窗口已被关闭
            if "application has been destroyed" not in str(e):
                raise
