#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
屏幕区域选择器 - F2快捷键触发

使用 tkinter 实现全屏半透明覆盖层，支持鼠标拖拽选择屏幕区域。
"""

import logging
import tkinter as tk
from typing import Optional, Callable, Tuple
from PIL import ImageGrab

logger = logging.getLogger(__name__)


class ScreenSelector:
    """屏幕区域选择器 - F2快捷键触发"""

    def __init__(
        self,
        on_select_callback: Callable[[bytes, Tuple[int, int, int, int]], None] = None
    ):
        """
        初始化屏幕选择器

        Args:
            on_select_callback: 选择完成回调，接收 (image_data, bbox)
                image_data: 截图的 bytes 数据
                bbox: 边界框 (x1, y1, x2, y2)
        """
        self.on_select_callback = on_select_callback

        # 选择状态
        self._is_selecting = False
        self._start_x = 0
        self._start_y = 0
        self._current_x = 0
        self._current_y = 0

        # 选择器配置
        self.opacity = 0.3
        self.min_size = 10  # 最小选择区域（像素）
        self.border_color = "#00FF00"  # 绿色边框
        self.border_width = 2

        # 设置进程DPI感知（必须在创建任何tk窗口之前）
        self._setup_dpi_awareness()

    def _setup_dpi_awareness(self):
        """设置进程DPI感知（必须在创建任何窗口之前调用）"""
        import ctypes
        try:
            # 方法1: Per-Monitor DPI Aware (Windows 8.1+) - 推荐
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
            logger.info("✓ 已设置进程为Per-Monitor DPI感知")
        except Exception as e:
            try:
                # 方法2: DPI Aware V1 (Windows Vista+) - 备用
                ctypes.windll.user32.SetProcessDPIAware()
                logger.info("✓ 已设置进程为DPI感知 (V1)")
            except Exception as e2:
                logger.warning(f"✗ 无法设置DPI感知: {e2}")

    def start_selection(self):
        """开始区域选择（在独立线程中运行）"""
        import threading
        threading.Thread(target=self._run_selection, daemon=True).start()

    def _run_selection(self):
        """运行全屏选择窗口"""
        root = None
        try:
            # 创建 tkinter 根窗口
            root = tk.Tk()

            # 获取屏幕信息
            screen_width = root.winfo_screenwidth()
            screen_height = root.winfo_screenheight()

            # 获取实际物理屏幕尺寸
            import ctypes
            try:
                physical_width = ctypes.windll.user32.GetSystemMetrics(0)  # SM_CXSCREEN
                physical_height = ctypes.windll.user32.GetSystemMetrics(1)  # SM_CYSCREEN

                # 计算DPI缩放因子
                scale_factor = physical_width / screen_width if screen_width > 0 else 1.0

                logger.info(f"逻辑屏幕: {screen_width}x{screen_height}")
                logger.info(f"物理屏幕: {physical_width}x{physical_height}")
                logger.info(f"DPI缩放因子: {scale_factor:.2f}")

            except Exception as e:
                logger.warning(f"无法获取物理屏幕尺寸: {e}")
                scale_factor = 1.0

            # 保存缩放因子供截图时使用
            self._scale_factor = scale_factor

            root.geometry(f"{screen_width}x{screen_height}")
            root.attributes('-fullscreen', True)
            root.attributes('-alpha', self.opacity)
            root.attributes('-topmost', True)

            # 移除标题栏和边框
            root.overrideredirect(True)

            # 创建画布
            canvas = tk.Canvas(
                root,
                bg='black',
                highlightthickness=0
            )
            canvas.pack(fill='both', expand=True)

            # 绑定鼠标事件
            canvas.bind('<ButtonPress-1>', self._on_mouse_down)
            canvas.bind('<B1-Motion>', self._on_mouse_drag)
            canvas.bind('<ButtonRelease-1>', lambda e: self._on_mouse_up(e, root, canvas))

            # 绑定键盘事件（ESC取消）- 同时绑定到root和canvas
            def on_escape(event):
                logger.info("用户按ESC取消选择")
                root.quit()

            root.bind('<Escape>', on_escape)
            canvas.bind('<Escape>', on_escape)
            canvas.focus_set()  # 确保canvas可以获得键盘焦点

            # 显示提示文字
            self._show_instruction(canvas, screen_width, screen_height)

            # 运行主循环
            root.mainloop()

        except Exception as e:
            logger.error(f"屏幕选择器运行失败: {e}", exc_info=True)
        finally:
            # 确保清理 Tkinter 窗口
            if root:
                try:
                    # 检查窗口是否还存在
                    if root.tk:
                        root.destroy()
                except tk.TclError:
                    # 窗口已经被销毁，忽略错误
                    pass
                except Exception as cleanup_error:
                    logger.warning(f"清理 Tkinter 窗口失败: {cleanup_error}")

    def _show_instruction(self, canvas, width: int, height: int):
        """显示操作提示"""
        instruction_text = "拖拽鼠标选择区域 | ESC取消"

        canvas.create_text(
            width // 2,
            height // 2,
            text=instruction_text,
            fill='white',
            font=('Arial', 24, 'bold')
        )

    def _on_mouse_down(self, event):
        """鼠标按下：开始选择"""
        self._is_selecting = True
        self._start_x = event.x
        self._start_y = event.y
        self._current_x = event.x
        self._current_y = event.y

    def _on_mouse_drag(self, event):
        """鼠标拖拽：更新选择区域"""
        if not self._is_selecting:
            return

        self._current_x = event.x
        self._current_y = event.y

        # 清除之前的矩形（如果有）
        event.widget.delete("selection_rect")

        # 绘制选择矩形
        x1 = min(self._start_x, self._current_x)
        y1 = min(self._start_y, self._current_y)
        x2 = max(self._start_x, self._current_x)
        y2 = max(self._start_y, self._current_y)

        event.widget.create_rectangle(
            x1, y1, x2, y2,
            outline=self.border_color,
            width=self.border_width,
            tags="selection_rect"
        )

        # 显示尺寸信息
        event.widget.delete("size_info")
        size_text = f"{x2 - x1} x {y2 - y1}"
        event.widget.create_text(
            x1 + 10,
            y1 - 20,
            text=size_text,
            fill='white',
            font=('Arial', 12),
            anchor='w',
            tags="size_info"
        )

    def _on_mouse_up(self, event, root, canvas):
        """鼠标释放：截图并回调"""
        if not self._is_selecting:
            return

        self._is_selecting = False

        # 计算矩形区域
        x1 = min(self._start_x, event.x)
        y1 = min(self._start_y, event.y)
        x2 = max(self._start_x, event.x)
        y2 = max(self._start_y, event.y)

        # 检查最小尺寸
        if (x2 - x1) < self.min_size or (y2 - y1) < self.min_size:
            logger.info("选择区域太小，已取消")
            root.quit()  # 使用quit()而不是destroy()
            return

        # 先关闭选择窗口（立即退出主循环）
        root.quit()

        # 在新线程中执行截图（避免阻塞窗口关闭）
        import threading
        threading.Thread(
            target=self._do_screenshot,
            args=(x1, y1, x2, y2),
            daemon=True
        ).start()

    def _do_screenshot(self, x1, y1, x2, y2):
        """执行截图（在后台线程中）"""
        # 截图
        try:
            # 获取保存的DPI缩放因子
            scale_factor = getattr(self, '_scale_factor', 1.0)

            # Tkinter返回的是逻辑坐标，需要转换为物理坐标
            logger.info(f"逻辑坐标 (Tkinter): ({x1}, {y1}, {x2}, {y2})")

            # 转换为物理坐标
            x1_physical = int(x1 * scale_factor)
            y1_physical = int(y1 * scale_factor)
            x2_physical = int(x2 * scale_factor)
            y2_physical = int(y2 * scale_factor)

            bbox = (x1_physical, y1_physical, x2_physical, y2_physical)
            logger.info(f"物理坐标 (ImageGrab): {bbox}")
            logger.info(f"DPI缩放因子: {scale_factor:.2f}")

            # 截取选定区域
            screenshot = ImageGrab.grab(
                bbox=bbox,
                all_screens=False
            )

            # 转换为 bytes
            import io
            img_bytes = io.BytesIO()
            screenshot.save(img_bytes, format='PNG')
            image_data = img_bytes.getvalue()

            # 验证截图尺寸
            actual_size = screenshot.size
            expected_size = (x2_physical - x1_physical, y2_physical - y1_physical)
            logger.info(f"截图成功: 实际尺寸={actual_size}, 期望尺寸={expected_size}")

            # 验证截图尺寸是否正确
            if actual_size != expected_size:
                logger.error(f"截图尺寸不匹配！实际={actual_size}, 期望={expected_size}")

            # 保存截图到调试目录
            import tempfile
            import os
            debug_dir = os.path.join(tempfile.gettempdir(), "aiat_screenshots")
            os.makedirs(debug_dir, exist_ok=True)

            # 生成文件名（带时间戳）
            import time
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            debug_filename = f"screenshot_{timestamp}_bbox{bbox}.png"
            debug_path = os.path.join(debug_dir, debug_filename)

            # 保存图片
            screenshot.save(debug_path, format='PNG')
            logger.info(f"调试图片已保存: {debug_path}")

            # 调用回调
            if self.on_select_callback:
                self.on_select_callback(image_data, bbox)

        except Exception as e:
            logger.error(f"截图失败: {e}", exc_info=True)


# 便捷函数
def create_screen_selector(
    on_select_callback: Callable[[bytes, Tuple[int, int, int, int]], None]
) -> ScreenSelector:
    """
    创建屏幕选择器（便捷函数）

    Args:
        on_select_callback: 选择完成回调

    Returns:
        ScreenSelector 实例
    """
    return ScreenSelector(on_select_callback)
