#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
设置窗口 - AI宠物设置界面
"""

import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


class SettingsWindow:
    """设置窗口类"""

    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("AI宠物设置")
        self.window.geometry("400x500")
        self.window.transient(parent)
        # 移除 grab_set() 以避免潜在的显示问题
        # self.window.grab_set()

        # 配置文件路径
        self.config_file = Path(__file__).parent.parent / "config" / "settings.json"
        self.load_settings()

        self.create_widgets()

    def load_settings(self):
        """加载设置"""
        default_settings = {
            "voice": {
                "enabled": True,
                "rate": 150,
                "volume": 0.8,
                "voice_id": 0,
                "auto_tts_enabled": True,
            },
            "screen": {"ocr_enabled": True, "auto_analyze": True, "analysis_interval": 2.0},
            "mode": {"default_mode": "silent", "companion_sensitivity": "medium"},
            "appearance": {"transparency": 0.9, "always_on_top": True, "show_tray_icon": True},
        }

        try:
            if self.config_file.exists():
                with open(self.config_file, "r", encoding="utf-8") as f:
                    self.settings = json.load(f)
            else:
                self.settings = default_settings
                self.save_settings()
        except Exception as e:
            print(f"加载设置失败: {e}")
            self.settings = default_settings

    def save_settings(self):
        """保存设置"""
        try:
            # 确保配置目录存在
            self.config_file.parent.mkdir(parents=True, exist_ok=True)

            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("错误", f"保存设置失败: {e}")

    def create_widgets(self):
        """创建设置部件"""
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 语音设置
        voice_frame = ttk.Frame(notebook)
        self.create_voice_settings(voice_frame)
        notebook.add(voice_frame, text="语音")

        # 屏幕设置
        screen_frame = ttk.Frame(notebook)
        self.create_screen_settings(screen_frame)
        notebook.add(screen_frame, text="屏幕")

        # 模式设置
        mode_frame = ttk.Frame(notebook)
        self.create_mode_settings(mode_frame)
        notebook.add(mode_frame, text="模式")

        # 外观设置
        appearance_frame = ttk.Frame(notebook)
        self.create_appearance_settings(appearance_frame)
        notebook.add(appearance_frame, text="外观")

        # 按钮区域
        button_frame = ttk.Frame(self.window)
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(button_frame, text="保存", command=self.save_and_close).pack(
            side=tk.RIGHT, padx=5
        )
        ttk.Button(button_frame, text="取消", command=self.window.destroy).pack(
            side=tk.RIGHT, padx=5
        )

    def create_voice_settings(self, parent):
        """创建语音设置"""
        voice_settings = self.settings.get("voice", {})

        # 语音启用
        ttk.Checkbutton(
            parent,
            text="启用语音交互",
            variable=tk.BooleanVar(value=voice_settings.get("enabled", True)),
            command=lambda: self.update_setting(
                "voice", "enabled", not voice_settings.get("enabled", True)
            ),
        ).pack(anchor=tk.W, pady=5)

        # 自动TTS启用
        ttk.Checkbutton(
            parent,
            text="启用自动语音回复",
            variable=tk.BooleanVar(value=voice_settings.get("auto_tts_enabled", True)),
            command=lambda: self.update_setting(
                "voice", "auto_tts_enabled", not voice_settings.get("auto_tts_enabled", True)
            ),
        ).pack(anchor=tk.W, pady=5)

        # 语速
        ttk.Label(parent, text="语速:").pack(anchor=tk.W, pady=(10, 0))
        rate_var = tk.IntVar(value=voice_settings.get("rate", 150))
        rate_scale = ttk.Scale(
            parent,
            from_=50,
            to=300,
            variable=rate_var,
            orient=tk.HORIZONTAL,
            command=lambda v: self.update_setting("voice", "rate", int(float(v))),
        )
        rate_scale.pack(fill=tk.X, pady=5)

        # 音量
        ttk.Label(parent, text="音量:").pack(anchor=tk.W, pady=(10, 0))
        volume_var = tk.DoubleVar(value=voice_settings.get("volume", 0.8))
        volume_scale = ttk.Scale(
            parent,
            from_=0.0,
            to=1.0,
            variable=volume_var,
            orient=tk.HORIZONTAL,
            command=lambda v: self.update_setting("voice", "volume", float(v)),
        )
        volume_scale.pack(fill=tk.X, pady=5)

    def create_screen_settings(self, parent):
        """创建屏幕设置"""
        screen_settings = self.settings.get("screen", {})

        ttk.Checkbutton(
            parent,
            text="启用OCR文本识别",
            variable=tk.BooleanVar(value=screen_settings.get("ocr_enabled", True)),
            command=lambda: self.update_setting(
                "screen", "ocr_enabled", not screen_settings.get("ocr_enabled", True)
            ),
        ).pack(anchor=tk.W, pady=5)

        ttk.Checkbutton(
            parent,
            text="自动分析屏幕内容",
            variable=tk.BooleanVar(value=screen_settings.get("auto_analyze", True)),
            command=lambda: self.update_setting(
                "screen", "auto_analyze", not screen_settings.get("auto_analyze", True)
            ),
        ).pack(anchor=tk.W, pady=5)

        ttk.Label(parent, text="分析间隔(秒):").pack(anchor=tk.W, pady=(10, 0))
        interval_var = tk.DoubleVar(value=screen_settings.get("analysis_interval", 2.0))
        interval_spinbox = ttk.Spinbox(
            parent,
            from_=0.5,
            to=10.0,
            increment=0.5,
            textvariable=interval_var,
            width=10,
            command=lambda: self.update_setting("screen", "analysis_interval", interval_var.get()),
        )
        interval_spinbox.pack(anchor=tk.W, pady=5)

    def create_mode_settings(self, parent):
        """创建模式设置"""
        mode_settings = self.settings.get("mode", {})

        ttk.Label(parent, text="默认启动模式:").pack(anchor=tk.W, pady=(10, 0))
        default_mode_var = tk.StringVar(value=mode_settings.get("default_mode", "silent"))
        mode_combo = ttk.Combobox(
            parent,
            textvariable=default_mode_var,
            values=["静音模式", "陪伴模式"],
            state="readonly",
            width=15,
        )
        mode_combo.pack(anchor=tk.W, pady=5)
        mode_combo.bind(
            "<<ComboboxSelected>>",
            lambda e: self.update_setting(
                "mode",
                "default_mode",
                "silent" if default_mode_var.get() == "静音模式" else "companion",
            ),
        )

        ttk.Label(parent, text="陪伴模式敏感度:").pack(anchor=tk.W, pady=(10, 0))
        sensitivity_var = tk.StringVar(value=mode_settings.get("companion_sensitivity", "medium"))
        sensitivity_combo = ttk.Combobox(
            parent,
            textvariable=sensitivity_var,
            values=["低", "中", "高"],
            state="readonly",
            width=15,
        )
        sensitivity_combo.pack(anchor=tk.W, pady=5)
        sensitivity_combo.bind(
            "<<ComboboxSelected>>",
            lambda e: self.update_setting(
                "mode",
                "companion_sensitivity",
                {"低": "low", "中": "medium", "高": "high"}[sensitivity_var.get()],
            ),
        )

    def create_appearance_settings(self, parent):
        """创建外观设置"""
        appearance_settings = self.settings.get("appearance", {})

        ttk.Checkbutton(
            parent,
            text="窗口置顶",
            variable=tk.BooleanVar(value=appearance_settings.get("always_on_top", True)),
            command=lambda: self.update_setting(
                "appearance", "always_on_top", not appearance_settings.get("always_on_top", True)
            ),
        ).pack(anchor=tk.W, pady=5)

        ttk.Checkbutton(
            parent,
            text="显示系统托盘图标",
            variable=tk.BooleanVar(value=appearance_settings.get("show_tray_icon", True)),
            command=lambda: self.update_setting(
                "appearance", "show_tray_icon", not appearance_settings.get("show_tray_icon", True)
            ),
        ).pack(anchor=tk.W, pady=5)

        ttk.Label(parent, text="窗口透明度:").pack(anchor=tk.W, pady=(10, 0))
        transparency_var = tk.DoubleVar(value=appearance_settings.get("transparency", 0.9))
        transparency_scale = ttk.Scale(
            parent,
            from_=0.1,
            to=1.0,
            variable=transparency_var,
            orient=tk.HORIZONTAL,
            command=lambda v: self.update_setting("appearance", "transparency", float(v)),
        )
        transparency_scale.pack(fill=tk.X, pady=5)

    def update_setting(self, section, key, value):
        """更新设置值"""
        if section not in self.settings:
            self.settings[section] = {}
        self.settings[section][key] = value

    def save_and_close(self):
        """保存设置并关闭窗口"""
        self.save_settings()
        self.window.destroy()

    def show(self):
        """显示设置窗口"""
        self.window.focus_set()
