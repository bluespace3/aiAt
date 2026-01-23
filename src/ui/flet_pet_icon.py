#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flet 悬浮图标 - AI助手桌面入口
"""

import flet as ft
import threading
from typing import Optional, Callable
from .flet_chat_window import FletChatWindow


class FletPetIcon:
    """Flet 悬浮图标类"""

    def __init__(self, model=None, on_chat_open: Callable = None):
        """
        初始化悬浮图标

        Args:
            model: AI模型实例
            on_chat_open: 聊天窗口打开回调
        """
        self.model = model
        self.on_chat_open = on_chat_open
        self.chat_window: Optional[FletChatWindow] = None
        self.is_chat_open = False
        self.page: Optional[ft.Page] = None

    def build(self, page: ft.Page):
        """
        构建悬浮图标页面

        Args:
            page: Flet页面对象
        """
        self.page = page

        # 页面设置（悬浮窗口）
        page.title = "AI助手"
        page.window_width = 60
        page.window_height = 60
        page.window_min_width = 60
        page.window_min_height = 60
        page.window_max_width = 60
        page.window_max_height = 60
        page.padding = 0
        page.bgcolor = ft.Colors.TRANSPARENT
        page.window_bgcolor = ft.Colors.TRANSPARENT
        page.window_always_on_top = True
        page.window_skip_task_bar = True
        page.window_frameless = True

        # 创建悬浮图标
        pet_icon = ft.Container(
            content=ft.Icon(
                ft.icons.Icons.CHAT,
                size=32,
                color=ft.Colors.BLUE
            ),
            width=60,
            height=60,
            bgcolor=ft.Colors.WHITE,
            border_radius=30,
            alignment=ft.alignment.Alignment.CENTER,
            tooltip="AI助手 - 点击打开聊天窗口",
            on_click=self._on_icon_click
        )

        page.add(pet_icon)

    def _on_icon_click(self, e):
        """悬浮图标点击事件"""
        if not self.is_chat_open:
            self._open_chat_window()
        else:
            self._close_chat_window()

    def _open_chat_window(self):
        """打开聊天窗口"""
        if self.is_chat_open:
            return

        self.is_chat_open = True

        # 在新线程中启动聊天窗口
        def start_chat():
            chat_app = FletChatWindow(self.model, title="AI助手 - 聊天窗口")

            def on_chat_close():
                self.is_chat_open = False

            # 设置聊天窗口关闭回调
            chat_app.on_close_callback = on_chat_close

            # 启动聊天窗口
            ft.app(target=chat_app.build)

        chat_thread = threading.Thread(target=start_chat, daemon=True)
        chat_thread.start()

        # 触发回调
        if self.on_chat_open:
            self.on_chat_open()

    def _close_chat_window(self):
        """关闭聊天窗口"""
        # 目前无法直接关闭另一个Flet应用
        # 只能通过标志位控制
        pass

    def update_status(self, message: str):
        """更新状态（兼容方法）"""
        print(f"[状态] {message}")

    def add_message(self, message_type: str, content: str):
        """添加消息（兼容方法）"""
        print(f"[{message_type}] {content}")


def main():
    """主函数 - 用于测试"""
    import sys
    from pathlib import Path

    # 添加项目路径
    project_root = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(project_root))

    # 创建模型
    from src.model.model_factory import create_model
    from src.model.config_loader import model_config_loader

    model_type = model_config_loader.get_model_type()
    model_config = model_config_loader.get_model_config(model_type)
    model = create_model(model_type, model_config)

    # 启动悬浮图标
    pet_icon = FletPetIcon(model)
    ft.app(target=pet_icon.build)


if __name__ == "__main__":
    main()