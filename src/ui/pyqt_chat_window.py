#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt6 现代化聊天窗口
"""

from PyQt6.QtCore import QEvent, Qt, QThread, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QBrush, QColor, QFont, QKeyEvent, QPainter
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class InputTextEdit(QTextEdit):
    """自定义输入框，处理Enter键发送"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.send_callback = None  # 发送消息的回调函数

    def set_send_callback(self, callback):
        """设置发送消息的回调函数"""
        self.send_callback = callback

    def keyPressEvent(self, event: QKeyEvent):
        """处理键盘事件"""
        # Enter 键发送消息
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            if event.modifiers() == Qt.KeyboardModifier.ShiftModifier:
                # Shift+Enter: 插入换行
                cursor = self.textCursor()
                cursor.insertText("\n")
            else:
                # Enter: 发送消息
                if self.send_callback:
                    self.send_callback()
                return  # 阻止默认行为
        else:
            # 其他键交给父类处理
            super().keyPressEvent(event)


class PyQtChatWindow(QMainWindow):
    """PyQt6 聊天窗口"""

    # 信号定义
    message_sent = pyqtSignal(str)  # 消息发送信号

    def __init__(self, model=None, parent=None):
        super().__init__(parent)

        self.model = model
        self.chat_history = []

        # 流式输出状态
        self._current_message_widget = None  # 当前正在更新的消息widget
        self._current_message_text = ""  # 当前消息的累积文本

        # 窗口设置
        self.setWindowTitle("AI桌面助手")
        self.resize(800, 600)
        self.setMinimumSize(600, 500)

        # 初始化UI
        self.setup_ui()
        self.setup_style()

        # 连接信号
        self.message_sent.connect(self.on_message_sent)

        # 添加欢迎消息
        self.add_message("system", "🤖 AI助手已就绪，您可以开始对话了！")

        # 工作线程（保持引用防止被GC）
        self.worker = None

    def setup_ui(self):
        """设置UI组件"""
        # 中心窗口
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # 标题栏
        title_bar = self.create_title_bar()
        main_layout.addWidget(title_bar)

        # 聊天显示区域
        self.chat_display = self.create_chat_display()
        main_layout.addWidget(self.chat_display, 1)  # stretch=1

        # 输入区域
        self.input_area = self.create_input_area()
        main_layout.addWidget(self.input_area)

        # 应用全局样式
        self.apply_stylesheet()

    def create_title_bar(self):
        """创建标题栏"""
        title_bar = QFrame()
        title_bar.setFixedHeight(50)
        title_bar.setStyleSheet("background-color: #0078d4; border-radius: 8px;")

        layout = QHBoxLayout(title_bar)

        # 标题
        title = QLabel("🤖 AI桌面助手")
        title.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        layout.addStretch()

        # 主题切换按钮
        theme_btn = QPushButton("🌓")
        theme_btn.setFixedSize(40, 40)
        theme_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,0.2);
                border: none;
                border-radius: 20px;
                color: white;
                font-size: 18px;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.3);
            }
        """)
        layout.addWidget(theme_btn)

        return title_bar

    def create_chat_display(self):
        """创建聊天显示区域"""
        # 导入MessageBubble
        from .message_bubble import MessageBubble

        self.MessageBubble = MessageBubble  # 保存引用

        # 使用 QScrollArea + QVBoxLayout 实现消息列表（支持动态高度）
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        # 创建容器 widget
        container_widget = QWidget()
        container_layout = QVBoxLayout(container_widget)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # 设置大小策略
        size_policy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        container_widget.setSizePolicy(size_policy)

        # 设置样式
        container_widget.setStyleSheet("""
            QWidget {
                background-color: #f5f5f5;
                border: none;
                border-radius: 8px;
            }
        """)

        # 保存引用
        self.message_list_layout = container_layout
        self.message_container = container_widget
        self.message_list = scroll_area  # 为了兼容，将scroll_area作为message_list

        scroll_area.setWidget(container_widget)

        # 设置大小策略
        scroll_size_policy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        scroll_area.setSizePolicy(scroll_size_policy)
        scroll_area.setMinimumHeight(200)  # 只有最小高度

        return scroll_area

    def create_input_area(self):
        """创建输入区域"""
        input_frame = QFrame()
        input_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 10px;
            }
        """)

        layout = QVBoxLayout(input_frame)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # 工具栏
        toolbar = QHBoxLayout()

        # 清空按钮
        clear_btn = QPushButton("🗑️ 清空")
        clear_btn.setStyleSheet(self.get_button_style("#6c757d"))
        clear_btn.clicked.connect(self.clear_chat)
        toolbar.addWidget(clear_btn)

        toolbar.addStretch()

        # 字符计数
        self.char_count = QLabel("0 / 2000")
        self.char_count.setStyleSheet("color: #6c757d; font-size: 12px;")
        toolbar.addWidget(self.char_count)

        layout.addLayout(toolbar)

        # 输入框（使用自定义类处理Enter键）
        self.input_text = InputTextEdit()
        self.input_text.setPlaceholderText("输入消息... (Enter发送, Shift+Enter换行)")
        self.input_text.setMaximumHeight(120)
        self.input_text.setStyleSheet("""
            QTextEdit {
                border: none;
                background-color: transparent;
                font-size: 14px;
                font-family: 'Microsoft YaHei UI';
            }
        """)
        # 设置Enter键发送的回调
        self.input_text.set_send_callback(self.send_message)
        # 快捷键：Ctrl+Enter 发送
        self.input_text.textChanged.connect(self.on_input_changed)
        layout.addWidget(self.input_text)

        # 发送按钮
        button_bar = QHBoxLayout()
        button_bar.addStretch()

        self.send_button = QPushButton("发送  ➤")
        self.send_button.setFixedSize(120, 40)
        self.send_button.setStyleSheet(self.get_send_button_style())
        self.send_button.clicked.connect(self.send_message)
        self.send_button.setEnabled(False)  # 初始禁用
        button_bar.addWidget(self.send_button)

        layout.addLayout(button_bar)

        return input_frame

    def get_button_style(self, color):
        """获取按钮样式"""
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.adjust_color(color, -20)};
            }}
            QPushButton:pressed {{
                background-color: {self.adjust_color(color, -30)};
            }}
            QPushButton:disabled {{
                background-color: #cccccc;
                color: #666666;
            }}
        """

    def get_send_button_style(self):
        """获取发送按钮样式（渐变）"""
        return """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0078d4, stop:1 #005a9e);
                color: white;
                border: none;
                border-radius: 20px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #106ebe, stop:1 #0078d4);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #005a9e, stop:1 #004275);
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """

    @staticmethod
    def adjust_color(hex_color, amount):
        """调整颜色亮度"""
        color = QColor(hex_color)
        h, s, v, a = color.getHsv()
        v = max(0, min(255, v + amount))
        color.setHsv(h, s, v, a)
        return color.name()

    def setup_style(self):
        """设置样式"""
        # 应用样式表
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
        """)

    def apply_stylesheet(self):
        """应用全局样式表"""
        # 完整的样式表
        stylesheet = """
        /* 主窗口 */
        QMainWindow {
            background-color: #f5f5f5;
        }

        /* 滚动条 */
        QScrollBar:vertical {
            border: none;
            background-color: #f0f0f0;
            width: 10px;
            margin: 0px;
        }
        QScrollBar::handle:vertical {
            background-color: #c0c0c0;
            border-radius: 5px;
            min-height: 30px;
        }
        QScrollBar::handle:vertical:hover {
            background-color: #a0a0a0;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
        """
        self.setStyleSheet(stylesheet)

    def add_message(self, message_type, content):
        """添加消息到聊天区域"""
        # 创建消息气泡组件
        message_widget = self.MessageBubble(message_type, content, self)

        # 添加到布局
        self.message_list_layout.addWidget(message_widget)

        # 滚动到底部
        self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        """滚动到消息区域底部"""
        scrollbar = self.message_list.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def add_streaming_message(self):
        """开始添加流式消息（显示"正在思考..."）"""
        # 创建带有"正在思考..."提示的消息气泡
        message_widget = self.MessageBubble("assistant", "💭 正在思考...", self)

        # 添加到布局
        self.message_list_layout.addWidget(message_widget)

        # 保存引用以便后续更新
        self._current_message_widget = message_widget
        self._current_message_text = "💭 正在思考..."

        # 滚动到底部
        self._scroll_to_bottom()

        return message_widget

    def append_message(self, content_chunk: str):
        """追加内容到流式消息"""
        if not self._current_message_widget:
            return

        # 如果还是"正在思考..."状态，用实际内容替换
        if self._current_message_text == "💭 正在思考...":
            self._current_message_text = content_chunk
        else:
            # 累积内容
            self._current_message_text += content_chunk

        # 使用MessageBubble的update_content方法
        self._current_message_widget.update_content(self._current_message_text)

        # 滚动到底部保持可见
        self._scroll_to_bottom()

    def send_message(self):
        """发送消息"""
        content = self.input_text.toPlainText().strip()
        if not content:
            return

        # 清空输入框
        self.input_text.clear()

        # 添加用户消息
        self.add_message("user", content)
        self.chat_history.append({"role": "user", "content": content})

        # 禁用发送按钮
        self.send_button.setEnabled(False)
        self.send_button.setText("思考中...")

        # 发射信号（在后台线程处理）
        self.message_sent.emit(content)

    @pyqtSlot(str)
    def on_message_sent(self, content):
        """处理消息发送（异步，流式输出）"""
        if self.model:
            # 停止之前的worker（如果存在）
            if self.worker and self.worker.isRunning():
                self.worker.quit()
                self.worker.wait()

            # 开始流式消息（创建空消息气泡）
            self.add_streaming_message()

            # 在后台线程调用模型
            self.worker = ModelWorker(self.model, content, self.chat_history)
            self.worker.finished.connect(self.on_model_response)
            self.worker.chunk.connect(self.on_chunk_received)  # 连接流式信号
            self.worker.finished.connect(self._cleanup_worker)
            self.worker.start()
        else:
            # 模拟回复（用于测试）
            import random

            responses = [
                "我明白了，这是一个很好的问题！",
                "让我思考一下...",
                "这个话题很有趣。",
                "您好！我是AI桌面助手，很高兴为您服务。",
            ]
            response = random.choice(responses)
            self.add_message("assistant", response)
            self.chat_history.append({"role": "assistant", "content": response})
            self.send_button.setEnabled(True)
            self.send_button.setText("发送  ➤")

    @pyqtSlot(str)
    def on_chunk_received(self, chunk: str):
        """处理流式内容块"""
        # 追加内容到当前消息
        self.append_message(chunk)

    def _cleanup_worker(self):
        """清理worker资源"""
        if self.worker:
            # 停止worker但不立即删除，让Qt事件循环处理
            self.worker = None

    @pyqtSlot(str)
    def on_model_response(self, response):
        """处理模型响应完成"""
        # 清除流式状态
        self._current_message_widget = None
        self._current_message_text = ""

        # 保存到历史
        self.chat_history.append({"role": "assistant", "content": response})

        # 恢复发送按钮
        self.send_button.setEnabled(True)
        self.send_button.setText("发送  ➤")

    def on_input_changed(self):
        """输入变化时更新UI"""
        text = self.input_text.toPlainText()
        length = len(text)

        # 更新字符计数（增加到10000字符）
        self.char_count.setText(f"{length} / 10000")

        # 更新发送按钮状态
        self.send_button.setEnabled(length > 0)

        # 限制长度（增加到10000）
        if length > 10000:
            cursor = self.input_text.textCursor()
            cursor.setPosition(10000)
            self.input_text.setTextCursor(cursor)

    def clear_chat(self):
        """清空对话"""
        # 清空布局中的所有widget
        while self.message_list_layout.count():
            child = self.message_list_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.chat_history.clear()

        # 添加欢迎消息
        self.add_message("system", "🤖 AI助手已就绪，您可以开始对话了！")

    def closeEvent(self, event):
        """窗口关闭事件"""
        # 清理worker线程
        if self.worker and self.worker.isRunning():
            self.worker.quit()
            self.worker.wait()

        # 接受关闭事件
        super().closeEvent(event)

    def showEvent(self, event):
        """窗口显示事件"""
        super().showEvent(event)
        # 自动聚焦输入框
        self.input_text.setFocus()


class ModelWorker(QThread):
    """模型调用工作线程（支持流式输出）"""

    finished = pyqtSignal(str)  # 完成时发送完整响应
    chunk = pyqtSignal(str)  # 流式发送内容块

    def __init__(self, model, prompt, history):
        super().__init__()
        self.model = model
        self.prompt = prompt
        self.history = history
        self._is_finished = False
        self._full_response = ""  # 保存完整响应

    def run(self):
        """运行模型调用（流式）"""
        if self._is_finished:
            return

        try:
            # 使用流式回调
            def stream_callback(content: str, reasoning: str = None):
                """流式回调函数"""
                if self._is_finished:
                    return

                # 忽略 reasoning（思考内容），只发送实际输出
                # UI 已经显示 "💭 正在思考..." 提示

                # 发送内容块
                if content:
                    self._full_response += content
                    self.chunk.emit(content)

            # 调用模型（启用流式）
            response = self.model.generate_response(
                self.prompt, context={"history": self.history}, stream_callback=stream_callback
            )

            if not self._is_finished:
                self.finished.emit(response)
        except Exception as e:
            if not self._is_finished:
                self.finished.emit(f"错误: {str(e)}")
        finally:
            self._is_finished = True

    def stop(self):
        """停止线程"""
        self._is_finished = True
        self.quit()
