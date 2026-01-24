#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Windows DPI缩放下精准截图的独立脚本
按F2触发区域选择，截图后会保存并标注位置，方便对比
"""

import tkinter as tk
import ctypes
from PIL import ImageGrab, ImageDraw, ImageFont
import os
import tempfile
from datetime import datetime

class ScreenshotTester:
    """截图精度测试器"""

    def __init__(self):
        # 设置DPI感知
        self._setup_dpi_awareness()

        # 获取屏幕信息
        self.logical_width = tk.Tk().winfo_screenwidth()
        self.logical_height = tk.Tk().winfo_screenheight()
        self.physical_width = ctypes.windll.user32.GetSystemMetrics(0)
        self.physical_height = ctypes.windll.user32.GetSystemMetrics(1)

        # 计算缩放因子
        self.scale_factor = self.physical_width / self.logical_width if self.logical_width > 0 else 1.0

        print(f"\n=== 屏幕信息 ===")
        print(f"逻辑屏幕: {self.logical_width}x{self.logical_height}")
        print(f"物理屏幕: {self.physical_width}x{self.physical_height}")
        print(f"DPI缩放: {self.scale_factor:.2f} ( {(self.scale_factor-1)*100:.0f}% )")
        print(f"\n按F2开始选择区域进行测试...")

        # 创建调试输出目录
        self.debug_dir = os.path.join(tempfile.gettempdir(), "screenshot_test")
        os.makedirs(self.debug_dir, exist_ok=True)
        print(f"调试图片保存位置: {self.debug_dir}\n")

    def _setup_dpi_awareness(self):
        """设置进程DPI感知"""
        try:
            # 方法1: Per-Monitor DPI Aware (推荐)
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
            print("✓ 设置为Per-Monitor DPI感知")
        except Exception as e:
            try:
                # 方法2: DPI Aware V1 (备用)
                ctypes.windll.user32.SetProcessDPIAware()
                print("✓ 设置为DPI感知 (V1)")
            except Exception as e2:
                print(f"✗ 无法设置DPI感知: {e2}")

    def start_test(self):
        """开始测试（按F2触发）"""
        import threading
        threading.Thread(target=self._run_selection, daemon=True).start()

    def _run_selection(self):
        """运行全屏选择器"""
        root = None
        try:
            root = tk.Tk()
            root.attributes('-fullscreen', True)
            root.attributes('-alpha', 0.3)
            root.attributes('-topmost', True)
            root.overrideredirect(True)

            canvas = tk.Canvas(root, bg='black', highlightthickness=0)
            canvas.pack(fill='both', expand=True)

            # 绑定事件
            canvas.bind('<ButtonPress-1>', lambda e: self._on_mouse_down(e))
            canvas.bind('<B1-Motion>', lambda e: self._on_mouse_drag(e, canvas))
            canvas.bind('<ButtonRelease-1>', lambda e: self._on_mouse_up(e, root, canvas))
            root.bind('<Escape>', lambda e: root.destroy())

            # 显示提示
            screen_width = root.winfo_screenwidth()
            screen_height = root.winfo_screenheight()
            canvas.create_text(
                screen_width//2, screen_height//2,
                text="拖拽鼠标选择测试区域 | ESC取消",
                fill='white', font=('Arial', 24, 'bold')
            )

            root.mainloop()

        except Exception as e:
            print(f"错误: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if root:
                try:
                    root.destroy()
                except:
                    pass

    def _on_mouse_down(self, event):
        """鼠标按下"""
        self.start_x = event.x
        self.start_y = event.y

    def _on_mouse_drag(self, event, canvas):
        """鼠标拖拽"""
        canvas.delete("selection_rect")
        canvas.create_rectangle(
            self.start_x, self.start_y, event.x, event.y,
            outline='#00FF00', width=3, tags="selection_rect"
        )

        # 显示坐标
        canvas.delete("coord_text")
        canvas.create_text(
            self.start_x + 10, self.start_y - 20,
            text=f"({self.start_x}, {self.start_y}) → ({event.x}, {event.y})",
            fill='yellow', anchor='w', tags="coord_text", font=('Arial', 12)
        )

    def _on_mouse_up(self, event, root, canvas):
        """鼠标释放：截图并标注"""
        # 获取逻辑坐标
        x1, y1 = min(self.start_x, event.x), min(self.start_y, event.y)
        x2, y2 = max(self.start_x, event.x), max(self.start_y, event.y)

        # 关闭选择窗口
        root.destroy()

        # 检查最小尺寸
        if (x2 - x1) < 10 or (y2 - y1) < 10:
            print("选择区域太小，已取消")
            return

        print(f"\n{'='*60}")
        print(f"逻辑坐标 (Tkinter): ({x1}, {y1}, {x2}, {y2})")
        print(f"选择尺寸: {x2-x1} x {y2-y1}")

        # 测试不同的坐标转换方法
        self._test_screenshot_methods(x1, y1, x2, y2)

    def _test_screenshot_methods(self, x1, y1, x2, y2):
        """测试不同的截图方法"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 方法1: 使用原始逻辑坐标
        print(f"\n--- 方法1: 原始逻辑坐标 ---")
        bbox1 = (x1, y1, x2, y2)
        self._capture_and_save(bbox1, "method1_logical", timestamp, "原始逻辑坐标")

        # 方法2: 使用物理坐标（乘以缩放因子）
        print(f"\n--- 方法2: 物理坐标 (×{self.scale_factor:.2f}) ---")
        x1_p, y1_p = int(x1 * self.scale_factor), int(y1 * self.scale_factor)
        x2_p, y2_p = int(x2 * self.scale_factor), int(y2 * self.scale_factor)
        bbox2 = (x1_p, y1_p, x2_p, y2_p)
        self._capture_and_save(bbox2, "method2_physical", timestamp, f"物理坐标 (×{self.scale_factor:.2f})")

        print(f"\n{'='*60}")
        print(f"\n请对比两个方法的结果：")
        print(f"1. 方法1应该偏小/位置错误")
        print(f"2. 方法2应该是正确的")
        print(f"\n打开图片查看: {self.debug_dir}\n")

    def _capture_and_save(self, bbox, method_name, timestamp, description):
        """截图并保存带标注的图片"""
        try:
            print(f"  bbox={bbox}")

            # 截图
            screenshot = ImageGrab.grab(bbox=bbox, all_screens=False)

            # 在图片上添加边框和文字标注
            draw = ImageDraw.Draw(screenshot)

            # 绘制红色边框（外边框，宽3像素）
            width, height = screenshot.size
            draw.rectangle([0, 0, width-1, height-1], outline='red', width=3)

            # 添加文字信息
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()

            info_text = f"{method_name}\n{description}\nSize: {width}x{height}"
            draw.text((5, 5), info_text, fill='yellow', font=font)

            # 保存
            filename = f"{method_name}_{timestamp}_bbox{bbox}.png"
            filepath = os.path.join(self.debug_dir, filename)
            screenshot.save(filepath)

            print(f"  ✓ 已保存: {filename}")
            print(f"    实际尺寸: {screenshot.size}")

        except Exception as e:
            print(f"  ✗ 错误: {e}")

if __name__ == "__main__":
    print("\n=== Windows精准截图测试工具 ===\n")
    tester = ScreenshotTester()

    # 设置全局快捷键F2
    from pynput import keyboard

    def on_f2():
        tester.start_test()

    listener = keyboard.Listener(
        on_press=None,
        on_release=lambda key: on_f2() if key == keyboard.Key.f2 else None
    )
    listener.start()

    print("等待按F2开始测试...")
    print("按Ctrl+C退出\n")

    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n退出测试")
        listener.stop()
