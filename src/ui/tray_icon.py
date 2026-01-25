#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统托盘图标 - 集成pystray
"""

import threading
from pathlib import Path

import pystray
from PIL import Image, ImageDraw


class TrayIcon:
    """系统托盘图标类"""

    def __init__(self, main_window):
        self.main_window = main_window
        self.icon = None
        self.running = False

    def create_image(self):
        """创建托盘图标"""
        # 创建一个简单的图标
        width = 64
        height = 64
        image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        dc = ImageDraw.Draw(image)

        # 绘制一个简单的机器人图标
        # 身体
        dc.ellipse((16, 16, 48, 48), fill=(70, 130, 180, 255))  # SteelBlue
        # 头部
        dc.ellipse((20, 8, 44, 32), fill=(70, 130, 180, 255))
        # 眼睛
        dc.ellipse((24, 16, 28, 20), fill=(255, 255, 255, 255))
        dc.ellipse((36, 16, 40, 20), fill=(255, 255, 255, 255))

        return image

    def on_show_window(self, icon, item):
        """显示主窗口"""
        self.main_window.root.deiconify()
        self.main_window.root.lift()

    def on_hide_window(self, icon, item):
        """隐藏主窗口"""
        self.main_window.root.withdraw()

    def on_quit(self, icon, item):
        """退出应用"""
        self.running = False
        icon.stop()
        self.main_window.quit_app()

    def setup_menu(self):
        """设置托盘菜单"""
        menu = (
            pystray.MenuItem("显示窗口", self.on_show_window),
            pystray.MenuItem("隐藏窗口", self.on_hide_window),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("退出", self.on_quit),
        )
        return menu

    def run(self):
        """运行托盘图标"""
        if not self.running:
            self.running = True
            image = self.create_image()
            menu = self.setup_menu()
            self.icon = pystray.Icon("AI宠物小助手", image, "AI宠物小助手", menu)
            self.icon.run()

    def stop(self):
        """停止托盘图标"""
        if self.icon:
            self.icon.stop()
        self.running = False

    def is_running(self):
        """检查托盘是否在运行"""
        return self.running
