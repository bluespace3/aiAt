#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聊天框窗口 - 对话和设置集成界面
"""

import tkinter as tk
from tkinter import ttk, scrolledtext


class ChatWindow:
    """聊天框窗口类"""

    def __init__(self, parent, model=None):
        """
        初始化聊天框

        Args:
            parent: 父窗口
            model: AI模型实例
        """
        self.parent = parent
        self.model = model
        self.chat_history = []

        # 创建窗口
        self.window = tk.Toplevel(parent)
        self.setup_window()

        # 创建组件
        self.create_widgets()

        # 窗口关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_window(self):
        """设置窗口属性"""
        from ..config.defaults import WindowDefaults

        window_width = WindowDefaults.CHAT_WIDTH
        window_height = WindowDefaults.CHAT_HEIGHT

        # 计算居中位置
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.window.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.window.title("AI助手")

        # 窗口置顶
        self.window.attributes('-topmost', True)

    def create_widgets(self):
        """创建界面组件"""
        from ..config.defaults import AppInfo, ButtonLabels

        # 设置现代样式
        self._setup_modern_style()

        # 创建标签页（Notebook）
        notebook = ttk.Notebook(self.window, style="Modern.TNotebook")
        notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # 对话标签页
        chat_frame = ttk.Frame(notebook, style="Modern.TFrame")
        self.create_chat_ui(chat_frame)
        notebook.add(chat_frame, text="💬 对话")

        # 设置标签页
        settings_frame = ttk.Frame(notebook, style="Modern.TFrame")
        self.create_settings_ui(settings_frame)
        notebook.add(settings_frame, text="⚙️ 设置")

        self.notebook = notebook

        # 添加欢迎消息（在所有组件创建完成后）
        self._add_welcome_message()

    def _setup_modern_style(self):
        """设置现代UI样式"""
        style = ttk.Style()

        # 配置主题
        try:
            style.theme_use('vista')  # Windows Vista/7/10 主题
        except tk.TclError:
            pass  # 如果主题不可用，使用默认

        # 现代化 Notebook 样式
        style.configure("Modern.TNotebook",
                       background="#f8f9fa",
                       tabmargins=[2, 5, 2, 0])
        style.configure("Modern.TNotebook.Tab",
                       padding=[15, 8],
                       font=("Segoe UI", 10, "bold"),
                       background="#e9ecef",
                       foreground="#495057")
        style.map("Modern.TNotebook.Tab",
                  background=[("selected", "#ffffff")],
                  foreground=[("selected", "#212529")])

        # 现代化 Frame 样式
        style.configure("Modern.TFrame",
                       background="#ffffff")

        # 按钮样式
        style.configure("Modern.TButton",
                       font=("Segoe UI", 9),
                       padding=[10, 5])

        # 复选框样式
        style.configure("Modern.TCheckbutton",
                       font=("Segoe UI", 9))

        # 标签样式
        style.configure("Modern.TLabel",
                       font=("Segoe UI", 9),
                       background="#ffffff")

    def create_chat_ui(self, parent):
        """创建对话界面"""
        # 对话显示区域（可滚动文本框）
        message_frame = ttk.Frame(parent, style="Modern.TFrame")
        message_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 使用 Text 组件而不是 ScrolledText，以便更好地控制样式
        self.chat_display = tk.Text(
            message_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 11),
            state='disabled',
            bg="#ffffff",
            fg="#333333",
            relief="flat",
            padx=15,
            pady=15,
            spacing1=8,  # 段前间距
            spacing2=4,  # 行间距
            spacing3=8   # 段后间距
        )

        # 添加滚动条
        scrollbar = ttk.Scrollbar(message_frame, orient=tk.VERTICAL, command=self.chat_display.yview)
        self.chat_display.configure(yscrollcommand=scrollbar.set)

        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 配置文本标签样式
        self._configure_text_tags()

        # 输入区域
        input_frame = ttk.Frame(parent, style="Modern.TFrame")
        input_frame.pack(fill=tk.X, padx=10, pady=10)

        # 输入框
        self.input_text = tk.Entry(
            input_frame,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1,
            bg="#ffffff",
            fg="#333333"
        )
        self.input_text.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.input_text.bind("<Return>", lambda e: self.send_message())
        self.input_text.bind("<FocusIn>", lambda e: self.input_text.config(bg="#f8f9fa"))
        self.input_text.bind("<FocusOut>", lambda e: self.input_text.config(bg="#ffffff"))

        # 发送按钮
        send_button = ttk.Button(
            input_frame,
            text="🚀 发送",
            command=self.send_message,
            style="Modern.TButton"
        )
        send_button.pack(side=tk.LEFT)

        # 按钮区域
        button_frame = ttk.Frame(parent, style="Modern.TFrame")
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        # 清空对话按钮
        clear_button = ttk.Button(
            button_frame,
            text="🗑️ 清空对话",
            command=self.clear_chat,
            style="Modern.TButton"
        )
        clear_button.pack(side=tk.RIGHT)

    def create_settings_ui(self, parent):
        """创建设置界面 - 复用SettingsWindow的功能"""
        from .settings import SettingsWindow

        # 创建一个临时的SettingsWindow来获取设置界面
        # 注意：SettingsWindow是一个独立的窗口，我们这里复用其组件创建逻辑
        self._create_voice_settings(parent)

    def _create_voice_settings(self, parent):
        """创建完整设置界面（包含模型配置）"""
        # 语音设置
        ttk.Label(parent, text="语音设置", font=("Arial", 12, "bold"))\
            .pack(anchor=tk.W, padx=10, pady=(10, 5))

        ttk.Checkbutton(parent, text="启用语音交互").pack(anchor=tk.W, padx=10, pady=5)

        ttk.Label(parent, text="语速:").pack(anchor=tk.W, padx=10)
        ttk.Scale(parent, from_=50, to=300, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(parent, text="音量:").pack(anchor=tk.W, padx=10)
        ttk.Scale(parent, from_=0.0, to=1.0, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=5)

        # 屏幕设置
        ttk.Label(parent, text="屏幕设置", font=("Arial", 12, "bold"))\
            .pack(anchor=tk.W, padx=10, pady=(20, 5))

        ttk.Checkbutton(parent, text="启用OCR文本识别").pack(anchor=tk.W, padx=10, pady=5)
        ttk.Checkbutton(parent, text="自动分析屏幕内容").pack(anchor=tk.W, padx=10, pady=5)

        # 模型设置
        ttk.Label(parent, text="大模型设置", font=("Arial", 12, "bold"))\
            .pack(anchor=tk.W, padx=10, pady=(20, 5))

        # 聊天模型选择
        ttk.Label(parent, text="聊天模型:").pack(anchor=tk.W, padx=10)
        chat_model_var = tk.StringVar()
        chat_model_combo = ttk.Combobox(
            parent,
            textvariable=chat_model_var,
            values=[
                "z-ai/glm4.7",
                "deepseek-ai/deepseek-v3.2",
                "deepseek-ai/deepseek-r1",
                "meta/llama-3.1-8b-instruct",
                "meta/llama-3.2-90b-vision-instruct"
            ],
            state="readonly",
            width=30
        )
        chat_model_combo.pack(anchor=tk.W, padx=10, pady=5)
        chat_model_combo.set("z-ai/glm4.7")

        # 视觉模型选择
        ttk.Label(parent, text="视觉模型:").pack(anchor=tk.W, padx=10)
        vision_model_var = tk.StringVar()
        vision_model_combo = ttk.Combobox(
            parent,
            textvariable=vision_model_var,
            values=[
                "moonshotai/kimi-k2-instruct",
                "meta/llama-3.2-90b-vision-instruct"
            ],
            state="readonly",
            width=30
        )
        vision_model_combo.pack(anchor=tk.W, padx=10, pady=5)
        vision_model_combo.set("moonshotai/kimi-k2-instruct")

        # 模型参数
        ttk.Label(parent, text="模型参数", font=("Arial", 12, "bold"))\
            .pack(anchor=tk.W, padx=10, pady=(20, 5))

        ttk.Label(parent, text="温度 (Temperature):").pack(anchor=tk.W, padx=10)
        temp_var = tk.DoubleVar(value=0.7)
        ttk.Scale(parent, from_=0.0, to=2.0, variable=temp_var, orient=tk.HORIZONTAL)\
            .pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(parent, text="最大 Token 数:").pack(anchor=tk.W, padx=10)
        max_tokens_var = tk.IntVar(value=2048)
        ttk.Scale(parent, from_=100, to=4096, variable=max_tokens_var, orient=tk.HORIZONTAL)\
            .pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(parent, text="Top-P:").pack(anchor=tk.W, padx=10)
        top_p_var = tk.DoubleVar(value=0.9)
        ttk.Scale(parent, from_=0.0, to=1.0, variable=top_p_var, orient=tk.HORIZONTAL)\
            .pack(fill=tk.X, padx=10, pady=5)

        # 功能开关
        ttk.Checkbutton(parent, text="启用流式输出").pack(anchor=tk.W, padx=10, pady=5)
        ttk.Checkbutton(parent, text="启用思考模式").pack(anchor=tk.W, padx=10, pady=5)

        # 热插拔按钮
        def apply_model_config():
            """应用模型配置"""
            try:
                from src.model.model_factory import reload_nvidia_model

                # 构建配置
                config = {
                    'model': chat_model_var.get(),
                    'temperature': temp_var.get(),
                    'max_tokens': max_tokens_var.get(),
                    'top_p': top_p_var.get()
                }

                # 重新加载模型
                new_model = reload_nvidia_model(**config)
                self.model = new_model
                self._add_message("system", "模型配置已更新并重新加载！")

            except Exception as e:
                self._add_message("error", f"模型重载失败: {str(e)}")

        apply_button = ttk.Button(
            parent,
            text="应用模型配置",
            command=apply_model_config
        )
        apply_button.pack(anchor=tk.CENTER, pady=20)

        # 模式设置
        ttk.Label(parent, text="模式设置", font=("Arial", 12, "bold"))\
            .pack(anchor=tk.W, padx=10, pady=(20, 5))

        ttk.Label(parent, text="默认启动模式:").pack(anchor=tk.W, padx=10)
        ttk.Combobox(
            parent,
            values=["静音模式", "陪伴模式"],
            state="readonly",
            width=15
        ).pack(anchor=tk.W, padx=10, pady=5)

        # 外观设置
        ttk.Label(parent, text="外观设置", font=("Arial", 12, "bold"))\
            .pack(anchor=tk.W, padx=10, pady=(20, 5))

        ttk.Checkbutton(parent, text="窗口置顶").pack(anchor=tk.W, padx=10, pady=5)

        ttk.Label(parent, text="窗口透明度:").pack(anchor=tk.W, padx=10)
        ttk.Scale(parent, from_=0.1, to=1.0, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=5)

    def _configure_text_tags(self):
        """配置文本标签样式 - 现代化设计"""
        # 用户消息样式
        self.chat_display.tag_config("user",
            foreground="#2563eb",  # 蓝色
            font=("Segoe UI", 11, "bold"),
            lmargin1=20,  # 左边距
            lmargin2=20,
            rmargin=20,
            spacing1=4,
            spacing3=8
        )

        # AI助手消息样式
        self.chat_display.tag_config("assistant",
            foreground="#059669",  # 绿色
            font=("Segoe UI", 11, "bold"),
            lmargin1=20,
            lmargin2=20,
            rmargin=20,
            spacing1=4,
            spacing3=8
        )

        # 系统消息样式
        self.chat_display.tag_config("system",
            foreground="#6b7280",  # 灰色
            font=("Segoe UI", 10, "italic"),
            lmargin1=20,
            lmargin2=20,
            rmargin=20,
            spacing1=4,
            spacing3=8
        )

        # 错误消息样式
        self.chat_display.tag_config("error",
            foreground="#dc2626",  # 红色
            font=("Segoe UI", 10, "bold"),
            lmargin1=20,
            lmargin2=20,
            rmargin=20,
            spacing1=4,
            spacing3=8
        )

        # 分隔线样式
        self.chat_display.tag_config("divider",
            foreground="#e5e7eb",
            font=("Segoe UI", 10)
        )

        # 代码块样式
        self.chat_display.tag_config("code",
            background="#f3f4f6",
            foreground="#374151",
            font=("Consolas", 10),
            lmargin1=30,
            lmargin2=30,
            rmargin=30,
            spacing1=8,
            spacing3=8
        )

        # 链接样式
        self.chat_display.tag_config("link",
            foreground="#3b82f6",
            font=("Segoe UI", 10, "underline")
        )

    def _add_welcome_message(self):
        """添加欢迎消息"""
        self._add_message("system", "AI助手已就绪，您可以开始对话了！")

    def _add_message(self, message_type, content):
        """
        添加消息到聊天显示区域

        Args:
            message_type: 消息类型 (user/assistant/system/error)
            content: 消息内容
        """
        self.chat_display.config(state='normal')

        # 切换到对话标签页
        self.notebook.select(0)

        # 添加分隔线（使用更美观的字符）
        self.chat_display.insert(tk.END, "\n" + "─" * 50 + "\n", "divider")

        # 添加消息头（带emoji图标）
        if message_type == "user":
            self.chat_display.insert(tk.END, "👤 您: ", "user")
        elif message_type == "assistant":
            self.chat_display.insert(tk.END, "🤖 AI助手: ", "assistant")
        elif message_type == "system":
            self.chat_display.insert(tk.END, "⚙️ 系统: ", "system")
        elif message_type == "error":
            self.chat_display.insert(tk.END, "❌ 错误: ", "error")

        # 渲染消息内容（处理Markdown）
        self._render_markdown_content(content)

        # 自动滚动到底部
        self.chat_display.see(tk.END)

        self.chat_display.config(state='disabled')

    def _render_markdown_content(self, content):
        """
        渲染Markdown内容到Text组件

        Args:
            content: Markdown格式的文本内容
        """
        if not content:
            return

        # 简单的Markdown解析（支持代码块、粗体、斜体、链接）
        lines = content.split('\n')
        current_line = 0

        while current_line < len(lines):
            line = lines[current_line]

            # 处理代码块
            if line.strip().startswith('```'):
                # 找到代码块结束
                code_lines = []
                current_line += 1
                while current_line < len(lines) and not lines[current_line].strip().startswith('```'):
                    code_lines.append(lines[current_line])
                    current_line += 1

                if code_lines:
                    code_content = '\n'.join(code_lines)
                    self.chat_display.insert(tk.END, f"\n{code_content}\n", "code")

                # 跳过结束标记
                if current_line < len(lines):
                    current_line += 1
                continue

            # 处理普通行
            if line.strip():
                # 这里可以添加更复杂的Markdown解析
                # 目前先直接插入文本
                self.chat_display.insert(tk.END, line + "\n")
            else:
                self.chat_display.insert(tk.END, "\n")

            current_line += 1

    def send_message(self):
        """发送用户消息并获取AI回复"""
        user_input = self.input_text.get().strip()

        if not user_input:
            return

        # 清空输入框
        self.input_text.delete(0, tk.END)

        # 添加用户消息
        self._add_message("user", user_input)
        self.chat_history.append({"role": "user", "content": user_input})

        # 获取AI回复
        if self.model:
            try:
                self._add_message("system", "正在思考...")
                self.window.update()

                response = self.model.generate_response(
                    user_input,
                    context={"history": self.chat_history}
                )

                # 移除"正在思考"消息（简化处理，添加新消息）
                self._add_message("assistant", response)
                self.chat_history.append({"role": "assistant", "content": response})

            except Exception as e:
                error_msg = f"获取回复失败: {str(e)}"
                self._add_message("error", error_msg)
        else:
            # 模拟回复（未配置模型时）
            mock_responses = [
                "我明白了，这是一个很好的问题！",
                "让我思考一下...",
                "这个话题很有趣，我们可以深入讨论。",
                "我需要更多信息来回答这个问题。",
                "谢谢你的提问，我会尽力帮助你。"
            ]
            import random
            response = random.choice(mock_responses)
            self._add_message("assistant", response)
            self.chat_history.append({"role": "assistant", "content": response})

    def clear_chat(self):
        """清空对话历史"""
        self.chat_display.config(state='normal')
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state='disabled')

    def _render_markdown_content(self, content):
        """
        渲染Markdown内容到Text组件

        Args:
            content: Markdown格式的文本内容
        """
        if not content:
            return

        # 简单的Markdown解析（支持代码块、粗体、斜体、链接）
        lines = content.split('\n')
        current_line = 0

        while current_line < len(lines):
            line = lines[current_line]

            # 处理代码块
            if line.strip().startswith('```'):
                # 找到代码块结束
                code_lines = []
                current_line += 1
                while current_line < len(lines) and not lines[current_line].strip().startswith('```'):
                    code_lines.append(lines[current_line])
                    current_line += 1

                if code_lines:
                    code_content = '\n'.join(code_lines)
                    self.chat_display.insert(tk.END, f"\n{code_content}\n", "code")

                # 跳过结束标记
                if current_line < len(lines):
                    current_line += 1
                continue

            # 处理普通行
            if line.strip():
                # 这里可以添加更复杂的Markdown解析
                # 目前先直接插入文本
                self.chat_display.insert(tk.END, line + "\n")
            else:
                self.chat_display.insert(tk.END, "\n")

            current_line += 1
        self.chat_history = []
        self._add_welcome_message()

    def show(self):
        """显示窗口"""
        self.window.deiconify()
        self.window.focus_set()
        self.input_text.focus_set()

    def hide(self):
        """隐藏窗口"""
        self.window.withdraw()

    def on_close(self):
        """窗口关闭事件处理"""
        self.hide()

    def is_visible(self):
        """检查窗口是否可见"""
        return self.window.winfo_ismapped()
