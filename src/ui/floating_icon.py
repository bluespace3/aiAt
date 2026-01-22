#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
悬浮图标窗口 - 桌面透明悬浮AI图标
"""

import tkinter as tk
import platform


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

        # 设置窗口
        self.setup_window()

        # 创建图标
        self.create_icon()

        # 绑定事件
        self.bind_events()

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
        self.root.attributes('-topmost', True)

        # 设置窗口背景透明
        self.root.configure(bg='white')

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
            font=(WindowDefaults.PET_FONT_NAME,
                  WindowDefaults.PET_FONT_SIZE),
            bg='white',
            cursor='hand2'
        )
        self.icon_label.pack(fill=tk.BOTH, expand=True)

    def bind_events(self):
        """绑定事件"""
        # 左键按下 - 开始拖拽
        self.icon_label.bind('<Button-1>', self.on_press)
        # 左键释放 - 结束拖拽或执行点击
        self.icon_label.bind('<ButtonRelease-1>', self.on_release)
        # 鼠标移动 - 拖拽中
        self.icon_label.bind('<B1-Motion>', self.on_motion)

        # 右键菜单
        self.icon_label.bind('<Button-3>', self.show_context_menu)

        # 鼠标悬停效果
        self.icon_label.bind('<Enter>', self.on_hover)
        self.icon_label.bind('<Leave>', self.on_leave)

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
            font=(WindowDefaults.PET_FONT_NAME,
                  int(WindowDefaults.PET_FONT_SIZE * 1.1))
        )

    def on_leave(self, event):
        """鼠标离开效果"""
        # 恢复图标大小
        from ..config.defaults import WindowDefaults
        self.icon_label.config(
            font=(WindowDefaults.PET_FONT_NAME, WindowDefaults.PET_FONT_SIZE)
        )

    def show_context_menu(self, event):
        """显示右键菜单"""
        from ..config.defaults import AppInfo

        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(label=AppInfo.MENU_SETTINGS,
                                 command=lambda: self.on_context_menu_action("settings"))
        context_menu.add_separator()
        context_menu.add_command(label=AppInfo.MENU_EXIT,
                                 command=lambda: self.on_context_menu_action("exit"))
        context_menu.tk_popup(event.x_root, event.y_root)

    def on_context_menu_action(self, action):
        """处理右键菜单操作"""
        if action == "exit":
            self.root.quit()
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
