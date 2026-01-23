#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flet 聊天窗口 - 现代化AI聊天界面
"""

import flet as ft
import threading
from typing import Optional, Any
from .chat_controller import ChatController


class FletChatWindow:
    """Flet 聊天窗口类"""

    def __init__(self, model=None, title: str = "AI桌面助手"):
        """
        初始化Flet聊天窗口

        Args:
            model: AI模型实例
            title: 窗口标题
        """
        self.model = model
        self.title = title
        self.page: Optional[ft.Page] = None

        # 创建聊天控制器
        self.controller = ChatController(model)

        # 设置回调
        self.controller.set_callbacks(
            on_message=self._on_message_received,
            on_stream_chunk=self._on_stream_chunk,
            on_error=self._on_error
        )

        # 流式输出状态
        self._is_streaming = False
        self._current_message_ref = None
        self._stream_buffer = ""

        # UI组件引用
        self.chat_display: Optional[ft.Column] = None
        self.input_field: Optional[ft.TextField] = None
        self.send_button: Optional[ft.IconButton] = None
        self.char_count: Optional[ft.Text] = None

    def build(self, page: ft.Page):
        """
        构建Flet页面

        Args:
            page: Flet页面对象
        """
        self.page = page

        # 页面设置
        page.title = self.title
        page.theme_mode = ft.ThemeMode.LIGHT
        page.window_width = 800
        page.window_height = 700
        page.window_min_width = 600
        page.window_min_height = 500
        page.padding = 0
        page.bgcolor = ft.Colors.with_opacity(1, "#f5f5f5")

        # 主题设置
        page.theme = ft.Theme(
            color_scheme_seed=ft.Colors.BLUE,
            use_material3=True
        )

        # 创建主布局
        main_container = ft.Container(
            content=self._build_main_content(),
            expand=True
        )

        page.add(main_container)

        # 添加欢迎消息
        self._add_message_to_ui("system", "🤖 AI助手已就绪，您可以开始对话了！")

    def _build_main_content(self) -> Any:
        """构建主内容区域"""
        return ft.Column(
            [
                # 标题栏
                self._build_title_bar(),

                # 聊天显示区域
                ft.Container(
                    content=self._build_chat_display(),
                    expand=True,
                    padding=ft.padding.symmetric(horizontal=10, vertical=5)
                ),

                # 输入区域
                ft.Container(
                    content=self._build_input_area(),
                    padding=ft.padding.all(10)
                )
            ],
            expand=True,
            spacing=0
        )

    def _build_title_bar(self) -> Any:
        """构建标题栏"""
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(ft.icons.Icons.SMART_TOY, size=24, color=ft.Colors.WHITE),
                    ft.Text(
                        self.title,
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.WHITE
                    ),
                    ft.VerticalDivider(width=20, color="transparent"),
                    ft.IconButton(
                        icon=ft.icons.Icons.DELETE,
                        icon_color=ft.Colors.WHITE,
                        tooltip="清空对话",
                        on_click=self._on_clear_chat
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            ),
            bgcolor=ft.Colors.BLUE,
            padding=ft.padding.symmetric(horizontal=15, vertical=10)
        )

    def _build_chat_display(self) -> Any:
        """构建聊天显示区域"""
        self.chat_display = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            auto_scroll=True,
            expand=True,
            spacing=10
        )

        # 设置样式
        self.chat_display.bgcolor = ft.Colors.with_opacity(0.5, "#ffffff")
        self.chat_display.border_radius = 10

        return self.chat_display

    def _build_input_area(self) -> Any:
        """构建输入区域"""
        # 字符计数
        self.char_count = ft.Text(
            "0 / 2000",
            size=12,
            color=ft.Colors.GREY_600
        )

        # 输入框
        self.input_field = ft.TextField(
            hint_text="输入消息... (Enter发送)",
            multiline=False,
            border_radius=10,
            bgcolor=ft.Colors.WHITE,
            filled=True,
            expand=True,
            on_change=self._on_input_changed,
            on_submit=self._on_send_message,
            capitalization=ft.TextCapitalization.NONE,
            keyboard_type=ft.KeyboardType.TEXT
        )

        # 发送按钮
        self.send_button = ft.IconButton(
            icon=ft.icons.Icons.SEND,
            icon_color=ft.Colors.WHITE,
            bgcolor=ft.Colors.BLUE,
            tooltip="发送消息",
            on_click=self._on_send_message
        )

        # 工具栏
        toolbar = ft.Row(
            [
                self.char_count,
            ],
            alignment=ft.MainAxisAlignment.END
        )

        # 输入框和按钮
        input_row = ft.Row(
            [
                self.input_field,
                ft.Container(
                    content=self.send_button,
                    width=50,
                    height=50,
                    border_radius=25,
                    bgcolor=ft.Colors.BLUE
                )
            ],
            spacing=10,
            expand=True
        )

        return ft.Container(
            content=ft.Column(
                [toolbar, input_row],
                spacing=5
            ),
            bgcolor=ft.Colors.WHITE,
            border_radius=10,
            padding=ft.padding.all(10),
            border=ft.border.all(2, ft.Colors.with_opacity(0.3, ft.Colors.GREY_300))
        )

    def _on_input_changed(self, e):
        """输入变化时更新UI"""
        text = e.control.value
        length = len(text) if text else 0

        # 更新字符计数
        if self.char_count:
            self.char_count.value = f"{length} / 2000"
            self.char_count.update()

        # 更新发送按钮状态
        if self.send_button:
            self.send_button.disabled = length == 0
            self.send_button.update()

    def _on_send_message(self, e):
        """发送消息"""
        if not self.input_field:
            return

        user_message = self.input_field.value

        if not user_message or not user_message.strip():
            return

        # 清空输入框
        self.input_field.value = ""
        self.input_field.update()

        # 通过控制器发送消息
        self.controller.send_message(user_message)

    def _on_clear_chat(self, e):
        """清空对话"""
        self.controller.clear_history()

        # 清空UI
        if self.chat_display:
            self.chat_display.controls.clear()
            self.chat_display.update()

        # 添加欢迎消息
        self._add_message_to_ui("system", "🤖 AI助手已就绪，您可以开始对话了！")

    def _on_message_received(self, message_type: str, content: str):
        """收到消息时的回调"""
        # 在主线程中更新UI
        if self.page:
            try:
                if message_type == "stream_end":
                    # 流式输出结束，重置状态
                    self.page.run_thread(self._end_streaming_message, content)
                else:
                    # 使用 run_thread 确保线程安全
                    self.page.run_thread(self._add_message_to_ui, message_type, content)
            except Exception:
                # 如果 run_thread 失败，直接调用（Flet会自动处理）
                if message_type == "stream_end":
                    self._end_streaming_message(content)
                else:
                    self._add_message_to_ui(message_type, content)

    def _on_stream_chunk(self, chunk: str):
        """收到流式内容块时的回调"""
        if self.page:
            try:
                self.page.run_thread(self._update_streaming_message, chunk)
            except Exception:
                self._update_streaming_message(chunk)

    def _on_error(self, error_message: str):
        """收到错误时的回调"""
        if self.page:
            try:
                self.page.run_thread(self._add_message_to_ui, "error", error_message)
            except Exception:
                self._add_message_to_ui("error", error_message)

    def _add_message_to_ui(self, message_type: str, content: str):
        """添加消息到聊天界面"""
        if not self.chat_display:
            return

        # 如果是用户消息，确保流式状态已重置
        if message_type == "user":
            self._reset_streaming_state()

        # 所有消息都使用普通Markdown渲染（Markdown组件本身支持表格）
        message_bubble = self._create_message_bubble(message_type, content)

        self.chat_display.controls.append(message_bubble)
        self.chat_display.update()

    def _create_table_message_bubble(self, content: str):
        """创建包含表格的消息气泡"""
        import re

        # 图标和颜色
        icon = ft.icons.Icons.SMART_TOY
        sender = "AI助手"
        bg_color = ft.Colors.with_opacity(0.1, ft.Colors.GREEN)
        text_color = ft.Colors.GREEN
        align = ft.alignment.Alignment.CENTER_LEFT

        # 解析表格
        table_parts = []
        current_pos = 0
        in_table = False

        lines = content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i]

            # 检测表格开始
            if not in_table and '|' in line and line.strip().startswith('|'):
                # 可能是表格开始，检查下一行是否有分隔线
                if i + 1 < len(lines) and re.search(r'^[\|\s\-]+\|', lines[i + 1]):
                    in_table = True
                    table_lines = []

            # 收集表格行
            if in_table:
                if line.strip() == '':
                    # 空行，表格结束
                    in_table = False
                    if table_lines:
                        table_parts.append(self._parse_markdown_table(table_lines))
                elif '|' in line:
                    table_lines.append(line)
                else:
                    # 非表格行，表格结束
                    in_table = False
                    if table_lines:
                        table_parts.append(self._parse_markdown_table(table_lines))
                    # 添加非表格文本
                    if line.strip():
                        table_parts.append(ft.Markdown(
                            line,
                            selectable=True,
                            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
                        ))
            else:
                # 非表格文本
                if line.strip():
                    table_parts.append(ft.Markdown(
                        '\n'.join(lines[i:]),  # 添加到下一个表格或结束
                        selectable=True,
                        extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
                    ))
                    break

            i += 1

        # 消息内容
        message_content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(icon, size=16, color=text_color),
                        ft.Text(
                            sender,
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color=text_color
                        )
                    ],
                    spacing=5
                ),
                ft.Column(table_parts, spacing=5)
            ],
            spacing=5
        )

        # 消息气泡
        bubble = ft.Container(
            content=message_content,
            bgcolor=bg_color,
            border_radius=10,
            padding=ft.padding.all(12),
            alignment=align,
        )

        return ft.Row(
            [bubble, ft.Container(expand=True)],
            alignment=ft.MainAxisAlignment.START
        )

    def _parse_content_with_tables(self, content: str):
        """
        解析内容，检测并转换表格

        Args:
            content: 原始内容（可能包含表格）

        Returns:
            包含表格组件和Markdown组件的列表
        """
        parts = []
        lines = content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i]
            stripped = line.strip()

            # 检测表格开始（包含 |）
            if '|' in line and not stripped.startswith('```'):
                # 收集表格行
                table_lines = []
                while i < len(lines) and '|' in lines[i] and not lines[i].strip().startswith('```'):
                    table_lines.append(lines[i])
                    i += 1

                # 解析表格
                if len(table_lines) >= 2:  # 至少需要表头和分隔行
                    parts.append(self._parse_markdown_table(table_lines))
                else:
                    # 表格不完整，使用 Markdown
                    parts.append(ft.Markdown(
                        '\n'.join(table_lines),
                        selectable=True,
                        extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
                    ))
                continue

            # 收集非表格文本
            text_lines = []
            while i < len(lines) and ('|' not in lines[i] or lines[i].strip().startswith('```')):
                text_lines.append(lines[i])
                i += 1
                # 如果遇到表格行，停止收集
                if i < len(lines) and '|' in lines[i] and not lines[i].strip().startswith('```'):
                    break

            # 添加非表格文本
            if text_lines:
                text_content = '\n'.join(text_lines).strip()
                if text_content:
                    parts.append(ft.Markdown(
                        text_content,
                        selectable=True,
                        extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
                    ))

        return parts if parts else [ft.Markdown(
            content,
            selectable=True,
            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
        )]

    def _parse_markdown_table(self, table_lines):
        """
        解析Markdown表格并创建自定义表格组件

        使用 Column + Row 手动构建表格，确保正确渲染
        参考：test_custom_table.py 的成功实现
        """
        if not table_lines or len(table_lines) < 2:
            return ft.Markdown(
                '\n'.join(table_lines) if table_lines else "",
                selectable=True,
                extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
            )

        # 解析表头
        header_line = table_lines[0]
        headers = [cell.strip() for cell in header_line.split('|') if cell.strip()]

        # 解析数据行（跳过分隔行，即第二行）
        rows = []
        for line in table_lines[2:]:
            if '|' in line:
                cells = [cell.strip() for cell in line.split('|') if cell.strip()]
                if cells:
                    rows.append(cells)

        if not headers or not rows:
            # 如果解析失败，回退到 Markdown
            return ft.Markdown(
                '\n'.join(table_lines),
                selectable=True,
                extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
            )

        # 计算合适的列宽（根据列数动态调整）
        column_count = len(headers)
        if column_count <= 2:
            col_width = 300
        elif column_count == 3:
            col_width = 200
        elif column_count == 4:
            col_width = 150
        else:
            col_width = 120

        # 创建表头（使用固定宽度确保对齐）
        header_cells = []
        for header in headers:
            header_cells.append(
                ft.Container(
                    content=ft.Text(
                        header,
                        size=13,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.WHITE,
                        width=col_width,  # 设置文本宽度
                        no_wrap=False  # 允许换行
                    ),
                    width=col_width,  # 固定宽度，确保与数据行对齐
                    padding=ft.padding.all(10),
                    bgcolor=ft.Colors.BLUE,
                    alignment=ft.alignment.Alignment(0, 0)
                )
            )

        header_row = ft.Row(
            header_cells,
            spacing=1
        )

        # 创建数据行（使用固定宽度确保对齐）
        data_rows = []
        for i, row_data in enumerate(rows):
            row_cells = []
            for cell_data in row_data:
                row_cells.append(
                    ft.Container(
                        content=ft.Text(
                            str(cell_data),
                            size=12,
                            color=ft.Colors.BLACK,
                            width=col_width,  # 设置文本宽度
                            no_wrap=False  # 允许换行
                        ),
                        width=col_width,  # 固定宽度，确保与表头对齐
                        padding=ft.padding.all(10),
                        bgcolor=ft.Colors.WHITE if i % 2 == 0 else ft.Colors.with_opacity(0.05, ft.Colors.GREY_200),
                        alignment=ft.alignment.Alignment(0, 0)
                    )
                )

            data_rows.append(
                ft.Row(
                    row_cells,
                    spacing=1
                )
            )

        # 组装表格
        table = ft.Column(
            [header_row] + data_rows,
            spacing=1
        )

        # 添加边框和样式
        return ft.Container(
            content=table,
            border=ft.border.all(2, ft.Colors.GREY_400),
            border_radius=8,
            padding=ft.padding.all(2),
            width=col_width * column_count + (column_count - 1) * 1 + 4  # 设置容器总宽度
        )

    def _create_message_bubble(self, message_type: str, content: str, parse_tables: bool = True) -> ft.Container:
        """
        创建消息气泡

        Args:
            message_type: 消息类型 (user/assistant/system/error)
            content: 消息内容

        Returns:
            消息气泡容器
        """
        # 图标和颜色
        if message_type == "user":
            icon = ft.icons.Icons.PERSON
            sender = "你"
            bg_color = ft.Colors.with_opacity(0.1, ft.Colors.BLUE)
            text_color = ft.Colors.BLUE
            align = ft.alignment.Alignment.CENTER_RIGHT
        elif message_type == "assistant":
            icon = ft.icons.Icons.SMART_TOY
            sender = "AI助手"
            bg_color = ft.Colors.with_opacity(0.1, ft.Colors.GREEN)
            text_color = ft.Colors.GREEN
            align = ft.alignment.Alignment.CENTER_LEFT
        elif message_type == "system":
            icon = ft.icons.Icons.INFO
            sender = "系统"
            bg_color = ft.Colors.with_opacity(0.1, ft.Colors.GREY)
            text_color = ft.Colors.GREY_600
            align = ft.alignment.Alignment.CENTER
        elif message_type == "error":
            icon = ft.icons.Icons.ERROR
            sender = "错误"
            bg_color = ft.Colors.with_opacity(0.1, ft.Colors.RED)
            text_color = ft.Colors.RED
            align = ft.alignment.Alignment.CENTER_LEFT
        else:
            icon = ft.icons.Icons.CHAT_BUBBLE
            sender = "消息"
            bg_color = ft.Colors.with_opacity(0.1, ft.Colors.GREY)
            text_color = ft.Colors.GREY_600
            align = ft.alignment.Alignment.CENTER_LEFT

        # 消息内容 - 根据参数决定是否解析表格
        if parse_tables:
            content_parts = self._parse_content_with_tables(content)
            content_column = ft.Column(content_parts, spacing=5)
        else:
            # 流式消息：只使用简单的 Markdown，不解析表格
            content_column = ft.Markdown(
                content,
                selectable=True,
                extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
            )

        message_content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(icon, size=16, color=text_color),
                        ft.Text(
                            sender,
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color=text_color
                        )
                    ],
                    spacing=5
                ),
                content_column
            ],
            spacing=5
        )

        # 消息气泡
        bubble = ft.Container(
            content=message_content,
            bgcolor=bg_color,
            border_radius=10,
            padding=ft.padding.all(12),
            alignment=align,
            width=None  # 让Flet自动计算宽度
        )

        # 用户消息右对齐
        if message_type == "user":
            return ft.Row(
                [ft.Container(expand=True), bubble],
                alignment=ft.MainAxisAlignment.END
            )
        else:
            return ft.Row(
                [bubble, ft.Container(expand=True)],
                alignment=ft.MainAxisAlignment.START
            )

    def _update_streaming_message(self, chunk: str):
        """
        更新流式消息（恢复流式显示）

        实时显示AI响应内容，提供更好的用户体验
        使用简单的 Markdown 组件，不解析表格，确保流式更新流畅
        """
        if not self.chat_display:
            return

        # 如果是第一次流式输出
        if not self._is_streaming:
            self._is_streaming = True
            self._stream_buffer = chunk

            # 查找并删除"正在思考..."消息
            thinking_index = -1
            for i, control in enumerate(self.chat_display.controls):
                if isinstance(control, ft.Row):
                    for child in control.controls:
                        if isinstance(child, ft.Container):
                            # 检查是否是系统消息包含"正在思考"
                            if hasattr(child, 'content') and isinstance(child.content, ft.Column):
                                for item in child.content.controls:
                                    if isinstance(item, ft.Markdown):
                                        if "正在思考" in item.value:
                                            thinking_index = i
                                            break
                                if thinking_index != -1:
                                    break
                    if thinking_index != -1:
                        break

            if thinking_index != -1:
                # 删除"正在思考..."消息
                self.chat_display.controls.pop(thinking_index)

            # 创建新的AI消息（不解析表格，使用简单 Markdown）
            message_bubble = self._create_message_bubble("assistant", chunk, parse_tables=False)
            self.chat_display.controls.append(message_bubble)
            self._current_message_ref = message_bubble
            self.chat_display.update()
        else:
            # 累积内容并更新显示
            self._stream_buffer += chunk
            if self._current_message_ref:
                # 更新消息内容（直接更新 Markdown value）
                if isinstance(self._current_message_ref, ft.Row):
                    for child in self._current_message_ref.controls:
                        if isinstance(child, ft.Container):
                            if hasattr(child, 'content') and isinstance(child.content, ft.Column):
                                # 更新Markdown内容（第二个元素是内容）
                                if len(child.content.controls) > 1:
                                    content_item = child.content.controls[1]
                                    if isinstance(content_item, ft.Markdown):
                                        content_item.value = self._stream_buffer
                                        content_item.update()
                                        break
                                break
            self.chat_display.update()

    def _reset_streaming_state(self):
        """重置流式状态"""
        self._is_streaming = False
        self._current_message_ref = None
        self._stream_buffer = ""

    def _end_streaming_message(self, final_content: str):
        """
        结束流式消息，更新最终内容

        策略：移除旧的流式消息，创建包含表格的完整消息
        """
        print(f"[DEBUG] Stream ended. Length: {len(final_content)}")

        if self._current_message_ref:
            # 找到并移除旧的流式消息
            for i, control in enumerate(self.chat_display.controls):
                if id(control) == id(self._current_message_ref):
                    self.chat_display.controls.pop(i)
                    break

        # 创建新的完整消息（支持表格渲染）
        message_bubble = self._create_message_bubble("assistant", final_content, parse_tables=True)
        self.chat_display.controls.append(message_bubble)
        self.chat_display.update()

        print(f"[DEBUG] Streaming message replaced with complete message (with table)")

        # 重置流式状态
        self._reset_streaming_state()

    def _remove_current_streaming_message(self) -> bool:
        """
        移除当前流式消息

        Returns:
            bool: 是否成功移除消息
        """
        if not self.chat_display or not self._current_message_ref:
            return False

        for i, control in enumerate(self.chat_display.controls):
            # 使用 id() 比较，更可靠
            if id(control) == id(self._current_message_ref):
                self.chat_display.controls.pop(i)
                self.chat_display.update()
                self._current_message_ref = None
                return True

        return False

    def _open_link(self, url: str):
        """打开链接"""
        import webbrowser
        webbrowser.open(url)

    # ========== 兼容方法：与现有的模式系统兼容 ==========

    def update_status(self, message: str):
        """
        更新状态信息（兼容方法）

        Args:
            message: 状态消息
        """
        # 在Flet版本中，状态消息作为系统消息显示
        if self.page:
            self.page.run_thread(self._add_message_to_ui, "system", message)
        else:
            # 如果page尚未初始化，打印到控制台
            print(f"[状态] {message}")

    def add_message(self, message_type: str, content: str):
        """
        添加消息（兼容方法）

        Args:
            message_type: 消息类型
            content: 消息内容
        """
        if self.page:
            self._add_message_to_ui(message_type, content)
        else:
            # 如果page尚未初始化，打印到控制台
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

    # 启动Flet应用
    chat_app = FletChatWindow(model)
    ft.app(target=chat_app.build)


if __name__ == "__main__":
    main()
