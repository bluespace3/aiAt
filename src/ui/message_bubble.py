#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
消息气泡组件
"""

import datetime

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class MessageBubble(QWidget):
    """消息气泡组件"""

    def __init__(self, message_type, content, parent=None):
        super().__init__(parent)

        self.message_type = message_type
        self.content = content
        self.content_text_widget = None  # 保存QTextEdit的引用

        # 获取样式配置
        self.style_config = self.get_style_config()

        # 设置UI
        self.setup_ui()

    def get_style_config(self):
        """获取样式配置"""
        configs = {
            "user": {
                "bubble_bg": "#0078d4",
                "text_color": "#ffffff",  # 白色文字
                "align": "right",
                "max_width": 400,
            },
            "assistant": {
                "bubble_bg": "#ffffff",
                "text_color": "#000000",  # 黑色文字（提高对比度）
                "align": "left",
                "max_width": 400,
            },
            "system": {
                "bubble_bg": "#fff3cd",
                "text_color": "#856404",
                "align": "center",
                "max_width": 500,
            },
            "error": {
                "bubble_bg": "#f8d7da",
                "text_color": "#721c24",
                "align": "left",
                "max_width": 500,
            },
        }
        return configs.get(self.message_type, configs["assistant"])

    def setup_ui(self):
        """设置UI"""
        # 设置大小策略：高度可以随内容扩展
        size_policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        size_policy.setHeightForWidth(True)
        self.setSizePolicy(size_policy)

        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 5, 10, 5)

        # 对齐方式
        align = self.style_config["align"]
        if align == "right":
            main_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        elif align == "center":
            main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 气泡容器
        bubble = QFrame()
        bubble.setObjectName("messageBubble")
        bubble.setStyleSheet(f"""
            QFrame#messageBubble {{
                background-color: {self.style_config['bubble_bg']};
                border-radius: 12px;
                padding: 12px;
            }}
        """)

        bubble_layout = QVBoxLayout(bubble)
        bubble_layout.setContentsMargins(12, 12, 12, 12)
        bubble_layout.setSpacing(4)

        # 顶部工具栏（复制按钮）
        if self.message_type in ["user", "assistant"]:
            toolbar = QHBoxLayout()
            toolbar.setContentsMargins(0, 0, 0, 5)

            # 复制按钮
            copy_btn = QPushButton("📋 复制")
            copy_btn.setObjectName("copyButton")
            copy_btn.setFixedHeight(24)
            copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)

            # 根据消息类型设置按钮样式
            if self.message_type == "user":
                btn_style = """
                    QPushButton#copyButton {
                        background-color: rgba(255,255,255,0.2);
                        color: white;
                        border: none;
                        border-radius: 4px;
                        padding: 2px 8px;
                        font-size: 11px;
                    }
                    QPushButton#copyButton:hover {
                        background-color: rgba(255,255,255,0.3);
                    }
                """
            else:
                btn_style = """
                    QPushButton#copyButton {
                        background-color: #f0f0f0;
                        color: #333;
                        border: 1px solid #ddd;
                        border-radius: 4px;
                        padding: 2px 8px;
                        font-size: 11px;
                    }
                    QPushButton#copyButton:hover {
                        background-color: #e0e0e0;
                    }
                """

            copy_btn.setStyleSheet(btn_style)
            copy_btn.clicked.connect(self.copy_message)
            toolbar.addWidget(copy_btn)
            toolbar.addStretch()

            bubble_layout.addLayout(toolbar)

        # 消息内容（使用QTextEdit以支持长文本、选择和Markdown）
        content_text = QTextEdit()
        content_text.setObjectName("messageContent")
        content_text.setReadOnly(True)  # 只读模式
        content_text.setFrameShape(QFrame.Shape.NoFrame)  # 无边框
        content_text.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)  # 自动换行

        # 设置QTextEdit的大小策略，让其可以随内容扩展
        text_size_policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        content_text.setSizePolicy(text_size_policy)

        # 保存引用以便后续更新
        self.content_text_widget = content_text

        # 设置垂直滚动条策略
        # AI消息：禁用滚动条，让内容自然扩展
        # 用户消息：按需显示滚动条
        if self.message_type == "assistant":
            content_text.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        else:
            content_text.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # AI消息使用Markdown渲染，用户消息使用纯文本
        if self.message_type == "assistant":
            # 使用Qt内置的Markdown支持（Qt 5.14+）
            content_text.setMarkdown(self.content)
        else:
            # 用户消息和系统消息使用纯文本
            content_text.setPlainText(self.content)

        # 样式：用户消息使用更亮的白色
        text_color = self.style_config["text_color"]
        if self.message_type == "user":
            # 使用纯白 + 文字阴影增强可读性
            text_style = f"""
                QTextEdit#messageContent {{
                    color: #ffffff;
                    font-size: 14px;
                    font-weight: bold;
                    font-family: 'Microsoft YaHei UI', 'SimHei', sans-serif;
                    background-color: transparent;
                    border: none;
                }}
                /* Markdown代码块样式 */
                QTextEdit#messageContent h1, QTextEdit#messageContent h2,
                QTextEdit#messageContent h3, QTextEdit#messageContent h4 {{
                    color: #ffffff;
                }}
                QTextEdit#messageContent code {{
                    background-color: rgba(255,255,255,0.2);
                    color: #ffffff;
                }}
                QTextEdit#messageContent pre {{
                    background-color: rgba(255,255,255,0.15);
                }}
            """
        elif self.message_type == "assistant":
            # AI消息使用Markdown样式（黑色文字）
            text_style = f"""
                QTextEdit#messageContent {{
                    color: {text_color};
                    font-size: 14px;
                    font-family: 'Microsoft YaHei UI', 'SimHei', sans-serif;
                    background-color: transparent;
                    border: none;
                }}
                /* Markdown标题样式 */
                QTextEdit#messageContent h1 {{
                    color: #000000;
                    font-size: 20px;
                    font-weight: bold;
                }}
                QTextEdit#messageContent h2 {{
                    color: #000000;
                    font-size: 18px;
                    font-weight: bold;
                }}
                QTextEdit#messageContent h3 {{
                    color: #000000;
                    font-size: 16px;
                    font-weight: bold;
                }}
                /* Markdown代码块样式 */
                QTextEdit#messageContent code {{
                    background-color: #f0f0f0;
                    color: #d63384;
                    padding: 2px 4px;
                    border-radius: 3px;
                }}
                QTextEdit#messageContent pre {{
                    background-color: #f8f9fa;
                    border: 1px solid #dee2e6;
                    border-radius: 4px;
                    padding: 8px;
                }}
                /* Markdown列表样式 */
                QTextEdit#messageContent ul, QTextEdit#messageContent ol {{
                    margin-top: 5px;
                    margin-bottom: 5px;
                }}
                /* Markdown引用样式 */
                QTextEdit#messageContent blockquote {{
                    border-left: 4px solid #0078d4;
                    margin-left: 0;
                    padding-left: 10px;
                    color: #495057;
                }}
            """
        else:
            # 系统消息
            text_style = f"""
            QTextEdit#messageContent {{
                color: {text_color};
                font-size: 14px;
                font-family: 'Microsoft YaHei UI', 'SimHei', sans-serif;
                background-color: transparent;
                border: none;
            }}
            """

        content_text.setStyleSheet(text_style)
        bubble_layout.addWidget(content_text)

        # 时间戳（仅用户和AI消息）
        if self.message_type in ["user", "assistant"]:
            timestamp = datetime.datetime.now().strftime("%H:%M")
            time_label = QLabel(timestamp)
            time_label.setStyleSheet(f"""
                QLabel {{
                    color: {self.style_config['text_color']};
                    font-size: 11px;
                    opacity: 0.7;
                    background-color: transparent;
                }}
            """)
            if align == "right":
                bubble_layout.setAlignment(time_label, Qt.AlignmentFlag.AlignRight)
            bubble_layout.addWidget(time_label)

        # 添加气泡到主布局
        main_layout.addWidget(bubble)

        # 强制更新布局
        self.updateGeometry()

    def copy_message(self):
        """复制消息内容到剪贴板"""
        clipboard = QApplication.clipboard()
        clipboard.setText(self.content)

    def update_content(self, new_content: str):
        """更新消息内容（用于流式输出）"""
        if self.content_text_widget:
            self.content = new_content
            # AI消息使用Markdown渲染
            if self.message_type == "assistant":
                self.content_text_widget.setMarkdown(new_content)
            else:
                self.content_text_widget.setPlainText(new_content)

            # 强制更新文档布局
            self.content_text_widget.document().adjustSize()

            # 强制更新几何尺寸（触发重新计算高度）
            self.updateGeometry()
            self.content_text_widget.updateGeometry()

            # 强制重绘整个widget
            self.update()
            self.content_text_widget.update()

    def sizeHint(self):
        """推荐尺寸（动态计算）"""
        from PyQt6.QtCore import QSize

        bubble_padding = 40  # 气泡内边距（增加）
        timestamp_height = 20  # 时间戳高度
        copy_button_height = 30  # 复制按钮高度

        char_count = len(self.content)

        # AI消息：根据内容动态扩展，使用保守的字符估算
        if self.message_type == "assistant":
            # 使用保守的行数估算（每行约35字符，每行35px）
            chars_per_line = 35
            line_height = 35  # 增加行高确保内容完整显示
            estimated_lines = max(1, (char_count + chars_per_line - 1) // chars_per_line)

            # 对于空内容或思考状态
            if char_count == 0:
                estimated_lines = 2  # 思考状态给更多空间

            content_height = estimated_lines * line_height

            # 总高度（额外增加20%的余量）
            total_height = int(
                (content_height + bubble_padding + copy_button_height + timestamp_height + 30) * 1.2
            )

            # 确保最小高度
            total_height = max(total_height, 150)

            print(
                f"[HEIGHT] AI消息: 字符={char_count}, 行数={estimated_lines}, 高度={total_height}px"
            )

        # 用户消息：根据内容动态调整，最多5行
        elif self.message_type == "user":
            # 估算行数（每行约40字符）
            chars_per_line = 40
            line_height = 80
            estimated_lines = max(1, (char_count + chars_per_line - 1) // chars_per_line)
            content_height = estimated_lines * line_height

            # 用户消息最多显示5行，超出滚动
            max_lines = 5
            if estimated_lines > max_lines:
                content_height = max_lines * line_height

            total_height = int(
                content_height + bubble_padding + copy_button_height + timestamp_height + 10
            )

            print(
                f"[HEIGHT] 用户消息: 字符={char_count}, 行数={estimated_lines}, 高度={total_height}px"
            )
        else:
            # 系统消息：最小高度
            total_height = int(80 + bubble_padding)
            print(f"[HEIGHT] 系统消息: 字符={char_count}, 高度={total_height}px")

        return QSize(450, total_height)
