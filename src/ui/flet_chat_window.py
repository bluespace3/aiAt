#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flet 聊天窗口 - 现代化AI聊天界面
"""

import threading
from typing import Any, Optional

import flet as ft

from ..config.config_manager import ConfigManager
from ..voice.tts import TTS
from .chat_controller import ChatController


class FletChatWindow:
    """Flet 聊天窗口类"""

    def __init__(self, model=None, title: str = "AI桌面助手", enable_global_hotkey: bool = True):
        """
        初始化Flet聊天窗口

        Args:
            model: AI模型实例
            title: 窗口标题
            enable_global_hotkey: 是否启用全局快捷键（默认True，设为False可避免与主程序冲突）
        """
        self.model = model
        self.title = title
        self.enable_global_hotkey = enable_global_hotkey
        self.page: Optional[ft.Page] = None

        # 创建聊天控制器
        self.controller = ChatController(model)

        # 设置回调
        self.controller.set_callbacks(
            on_message=self._on_message_received,
            on_stream_chunk=self._on_stream_chunk,
            on_error=self._on_error,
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
        self.upload_button: Optional[ft.IconButton] = None

        # 视觉模型和图片分析控制器
        self.vision_model = None
        self.image_controller = None

        # 全局快捷键管理器和屏幕选择器
        self.hotkey_manager = None
        self.screen_selector = None

        # 标记：是否已初始化
        self._vision_initialized = False
        self._hotkey_initialized = False

        # F2快捷键截图检查
        self._screenshot_check_running = False
        self._last_screenshot_time = 0  # 上次截图的修改时间
        self._is_page_active = False  # page是否仍然活跃（未销毁）

        # F3 OCR检查
        self._ocr_check_running = False
        self._ocr_check_thread = None

        # TTS相关属性
        self.tts = None
        self.config_manager = None

    def _init_tts(self):
        """初始化TTS语音合成"""
        try:
            # 初始化配置管理器
            self.config_manager = ConfigManager()

            # 检查是否启用自动TTS
            auto_tts_enabled = self.config_manager.get("voice.auto_tts_enabled", True)
            if not auto_tts_enabled:
                print("TTS已禁用")
                return

            # 获取TTS配置
            rate = self.config_manager.get("voice.rate", 250)
            volume = self.config_manager.get("voice.volume", 0.8)
            voice_id = self.config_manager.get("voice.voice_id", 0)

            # 初始化TTS引擎
            self.tts = TTS(rate=rate, volume=volume, voice_id=voice_id)
            print(f"TTS初始化成功: rate={rate}, volume={volume}")

        except Exception as e:
            print(f"TTS初始化失败: {e}")
            import traceback

            traceback.print_exc()

    def _init_vision_model(self):
        """初始化视觉模型和图片分析控制器"""
        try:
            from ..model.config_loader import model_config_loader
            from ..model.vision_model import create_vision_model
            from .image_analysis_controller import ImageAnalysisController

            # 获取视觉模型配置
            vision_model_type = model_config_loader.get_vision_model_type()
            vision_model_config = model_config_loader.get_vision_model_config(vision_model_type)

            # 检查 API key
            api_key = vision_model_config.get("api_key")
            if not api_key:
                print("视觉模型初始化跳过: 未配置 NVIDIA_API_KEY")
                print("提示: 在 .env 文件中设置 NVIDIA_API_KEY 即可启用图片识别功能")
                self.vision_model = None
                self.image_controller = None
                return

            # 创建视觉模型
            self.vision_model = create_vision_model(
                api_key=api_key,
                model=vision_model_config.get("model"),
                temperature=vision_model_config.get("temperature"),
                max_tokens=vision_model_config.get("max_tokens"),
                top_p=vision_model_config.get("top_p"),
            )

            # 创建图片分析控制器
            self.image_controller = ImageAnalysisController(self.vision_model)

            # 设置回调
            self.image_controller.set_callbacks(
                on_result=self._on_image_analysis_result, on_error=self._on_image_analysis_error
            )

            print(f"视觉模型初始化成功: {vision_model_config.get('model')}")

        except FileNotFoundError as e:
            print(f"视觉模型初始化跳过: 配置文件未找到 - {e}")
            self.vision_model = None
            self.image_controller = None
        except PermissionError as e:
            print(f"视觉模型初始化跳过: 权限错误 - {e}")
            self.vision_model = None
            self.image_controller = None
        except OSError as e:
            print(f"视觉模型初始化跳过: 系统错误 - {e}")
            self.vision_model = None
            self.image_controller = None
        except Exception as e:
            print(f"视觉模型初始化失败: {e}")
            self.vision_model = None
            self.image_controller = None

    def _on_image_analysis_result(self, result: str):
        """图片分析结果回调"""
        # 使用安全的方法检查session有效性
        if not self._safe_run_thread(self._add_message_to_ui, "assistant", result):
            # 如果session已销毁，至少记录结果到日志
            import logging

            logging.getLogger(__name__).info(f"图片分析结果（无法显示到UI）: {result[:100]}...")
        else:
            # 触发TTS语音合成
            self._speak_response(result)

    def _speak_response(self, content: str):
        """语音合成响应内容"""
        try:
            # 检查TTS是否已初始化且启用
            if not self.tts:
                return

            # 检查是否启用自动TTS
            if self.config_manager:
                auto_tts_enabled = self.config_manager.get("voice.auto_tts_enabled", True)
                if not auto_tts_enabled:
                    return

            # 过滤空内容
            if not content or not content.strip():
                return

            # 过滤系统消息和错误消息
            if content.startswith(("💭 正在思考", "📷 正在分析", "系统", "错误")):
                return

            # 在后台线程中执行TTS
            def tts_thread():
                try:
                    self.tts.speak(content, blocking=False)
                except Exception as e:
                    print(f"TTS语音合成失败: {e}")
                    import traceback

                    traceback.print_exc()

            threading.Thread(target=tts_thread, daemon=True).start()

        except Exception as e:
            print(f"语音合成异常: {e}")
            import traceback

            traceback.print_exc()

    def _on_image_analysis_error(self, error: str):
        """图片分析错误回调"""
        # 使用安全的方法检查session有效性
        if not self._safe_run_thread(self._add_message_to_ui, "error", error):
            # 如果session已销毁，记录错误到日志
            import logging

            logging.getLogger(__name__).error(f"图片分析错误（无法显示到UI）: {error}")

    def _init_hotkey_and_selector(self):
        """初始化全局快捷键和屏幕选择器"""
        try:
            from .global_hotkey_manager import GlobalHotkeyManager
            from .screen_selector import ScreenSelector

            # 创建屏幕选择器（这个通常不会失败）
            self.screen_selector = ScreenSelector(on_select_callback=self._on_region_selected)

            # 创建全局快捷键管理器，支持F2和F3
            hotkey_callbacks = {"f2": self._on_f2_pressed, "f3": self._on_f3_pressed}
            self.hotkey_manager = GlobalHotkeyManager(hotkey_callbacks)

            # 启动监听（可能失败，但不影响主程序）
            success = self.hotkey_manager.start_listening()
            if success:
                print("全局快捷键监听已启动 (F2/F3触发屏幕选择)")
            else:
                print("全局快捷键监听启动失败，F2/F3功能不可用")
                print("提示: 可能需要以管理员权限运行，或检查 pynput 是否正确安装")

        except ImportError as e:
            print(f"全局快捷键功能初始化失败（需要安装 pynput）: {e}")
            print("安装方法: pip install pynput")
        except OSError as e:
            print(f"全局快捷键功能初始化失败（系统错误）: {e}")
            print("提示: 可能需要以管理员权限运行程序")
        except Exception as e:
            print(f"全局快捷键功能初始化失败: {e}")
            import traceback

            traceback.print_exc()

    def _on_f2_pressed(self):
        """F2快捷键处理"""
        if self.screen_selector:
            self.screen_selector.start_selection()

    def _on_f3_pressed(self):
        """F3快捷键处理 - OCR+翻译"""
        if self.screen_selector:
            # 为OCR设置特殊的回调
            self.screen_selector.on_select_callback = self._on_region_selected_ocr
            self.screen_selector.start_selection()

    def _on_region_selected(self, image_data: bytes, bbox: tuple):
        """区域选择完成"""
        location_info = f"区域 {bbox}"
        self._add_message_to_ui("system", f"📷 正在分析: {location_info}")

        # 在后台线程中分析
        threading.Thread(
            target=self._analyze_screenshot, args=(image_data, bbox), daemon=True
        ).start()

    def _analyze_screenshot(self, image_data: bytes, bbox: tuple):
        """分析截图（后台线程）"""
        try:
            # 检查视觉模型是否已初始化
            if not self.image_controller:
                error_msg = "图片识别功能未启用：请检查 NVIDIA_API_KEY 配置"
                self._add_message_to_ui("error", error_msg)
                return

            # 调用分析控制器
            self.image_controller.analyze_screenshot(image_data, bbox)

        except Exception as ex:
            error_msg = f"分析失败: {str(ex)}"
            self._add_message_to_ui("error", error_msg)
            import traceback

            traceback.print_exc()

    def _on_region_selected_ocr(self, image_data: bytes, bbox: tuple):
        """F3区域选择完成回调 - 使用OCR专用文件名"""
        import os
        import tempfile
        import time

        location_info = f"区域 {bbox}"
        self._add_message_to_ui("system", f"📸 F3 OCR+翻译: {location_info}")

        try:
            # 保存到OCR专用临时文件
            temp_file = os.path.join(tempfile.gettempdir(), "aiat_ocr_screenshot.png")
            with open(temp_file, "wb") as f:
                f.write(image_data)

            print(f"OCR截图已保存到临时文件: {temp_file}")

            # 创建OCR触发文件
            trigger_file = os.path.join(tempfile.gettempdir(), "aiat_ocr_trigger.flag")
            with open(trigger_file, "w") as f:
                f.write(str(bbox))

            print(f"创建OCR触发文件: {trigger_file}")

        except Exception as e:
            print(f"保存OCR截图失败: {e}")
            import traceback

            traceback.print_exc()
            return

        # 等待一小段时间，确保文件写入磁盘
        time.sleep(0.2)  # 等待200ms

        # 恢复屏幕选择器的默认回调
        if self.screen_selector:
            self.screen_selector.on_select_callback = self._on_region_selected

    def cleanup(self):
        """清理资源"""
        # 标记page不再活跃
        self._is_page_active = False

        # 停止定期检查线程
        self._screenshot_check_running = False

        # 停止OCR检查线程
        if hasattr(self, "_ocr_check_running"):
            self._ocr_check_running = False

        # 停止TTS引擎
        if self.tts:
            self.tts.stop()
            self.tts = None

        # 停止全局快捷键监听
        if self.hotkey_manager:
            self.hotkey_manager.stop()
            self.hotkey_manager = None

    def _is_page_session_valid(self):
        """检查page session是否仍然有效"""
        if not self.page:
            return False

        # 检查_is_page_active标志
        if not self._is_page_active:
            return False

        # 尝试访问session属性，如果session已销毁会抛出异常
        try:
            _ = self.page.session
            return True
        except (RuntimeError, AttributeError):
            return False

    def _safe_run_thread(self, func, *args):
        """安全地在page上运行线程（检查session有效性）"""
        if not self.page:
            import logging

            logging.getLogger(__name__).warning("⚠️ page对象为None，无法更新UI")
            return False

        try:
            # 直接尝试调用，如果session已销毁会抛出RuntimeError
            self.page.run_thread(func, *args)
            return True
        except RuntimeError as e:
            if "destroyed session" in str(e) or "closed" in str(e).lower():
                import logging

                logging.getLogger(__name__).warning(f"⚠️ page session已销毁: {e}")
                self._is_page_active = False
            else:
                # 其他RuntimeError仍然抛出
                raise
            return False

    def _check_pending_screenshot(self):
        """检查是否有待处理的截图（F2/F3快捷键触发）"""
        import os
        import tempfile

        # F2相关文件
        temp_file = os.path.join(tempfile.gettempdir(), "aiat_screenshot.png")
        trigger_file = os.path.join(tempfile.gettempdir(), "aiat_trigger.flag")
        force_check_file = os.path.join(tempfile.gettempdir(), "aiat_force_check.flag")

        # F3相关文件
        ocr_temp_file = os.path.join(tempfile.gettempdir(), "aiat_ocr_screenshot.png")
        ocr_trigger_file = os.path.join(tempfile.gettempdir(), "aiat_ocr_trigger.flag")

        # 检查线程是否真的在运行（而不是只依赖标志）
        screenshot_thread_alive = (
            self._screenshot_check_running
            and hasattr(self, "_check_thread")
            and self._check_thread
            and self._check_thread.is_alive()
        )

        # 检查OCR线程是否在运行
        ocr_thread_alive = (
            hasattr(self, "_ocr_check_running")
            and self._ocr_check_running
            and hasattr(self, "_ocr_check_thread")
            and self._ocr_check_thread
            and self._ocr_check_thread.is_alive()
        )

        import logging

        logger = logging.getLogger(__name__)

        # 检查各种触发标记
        trigger_exists = os.path.exists(trigger_file)
        force_check_exists = os.path.exists(force_check_file)
        ocr_trigger_exists = os.path.exists(ocr_trigger_file)

        if trigger_exists or force_check_exists or ocr_trigger_exists:
            logger.info(
                f"⚡ 检测到触发标记: trigger={trigger_exists}, force_check={force_check_exists}, ocr_trigger={ocr_trigger_exists}"
            )

        logger.info(
            f"检查待处理截图: F2文件存在={os.path.exists(temp_file)}, F2触发文件={trigger_exists}, "
            f"强制检查={force_check_exists}, F2线程运行={screenshot_thread_alive}, "
            f"F3文件存在={os.path.exists(ocr_temp_file)}, F3触发文件={ocr_trigger_exists}, F3线程运行={ocr_thread_alive}"
        )

        # 处理F2截图
        if not screenshot_thread_alive and (
            os.path.exists(temp_file) or trigger_exists or force_check_exists
        ):
            self._screenshot_check_running = True
            self._check_thread = threading.Thread(
                target=self._periodic_screenshot_check,
                args=(temp_file,),
                daemon=False,  # 改为非daemon，防止被意外终止
            )
            self._check_thread.start()
            logger.info("启动F2定期检查线程")

        # 处理F3 OCR截图
        if not ocr_thread_alive and (os.path.exists(ocr_temp_file) or ocr_trigger_exists):
            self._ocr_check_running = True
            self._ocr_check_thread = threading.Thread(
                target=self._periodic_ocr_check,
                args=(ocr_temp_file,),
                daemon=False,
            )
            self._ocr_check_thread.start()
            logger.info("启动F3 OCR定期检查线程")

        # 如果有强制检查标记，定期检查线程会在下次循环时处理
        if force_check_exists:
            logger.info("强制检查标记已创建，等待定期检查线程处理")

        # 注意：不在这里直接处理文件，让定期检查线程处理
        return

    def _periodic_screenshot_check(self, temp_file: str):
        """定期检查临时截图文件"""
        import os
        import time

        # 创建专门的日志文件用于调试
        debug_log_path = os.path.join(os.path.dirname(temp_file), "aiat_screenshot_check.log")
        debug_log = open(debug_log_path, "a", encoding="utf-8")

        def log_msg(msg):
            """同时输出到日志文件和标准输出"""
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            full_msg = f"[{timestamp}] {msg}\n"
            debug_log.write(full_msg)
            debug_log.flush()
            print(msg)  # 也会被重定向到flet_chat_error.log

        # 触发文件路径
        trigger_file = os.path.join(os.path.dirname(temp_file), "aiat_trigger.flag")
        force_check_file = os.path.join(os.path.dirname(temp_file), "aiat_force_check.flag")
        heartbeat_file = os.path.join(os.path.dirname(temp_file), "aiat_heartbeat.flag")

        # 线程ID用于日志
        thread_id = threading.get_ident()
        log_msg(f"启动定期检查线程 (TID: {thread_id})，监控文件: {temp_file}")

        # 心跳相关
        loop_count = 0
        last_heartbeat_time = time.time()

        try:
            while self._screenshot_check_running:
                # 关键修复：主动检查page session是否有效
                # 如果page已销毁，session访问会抛出异常
                page_alive = False
                if self.page is not None:
                    try:
                        # 尝试访问session来检测page是否仍然有效
                        _ = self.page.session
                        page_alive = True
                    except (RuntimeError, AttributeError):
                        page_alive = False
                        log_msg(
                            f"⚠️ page session已销毁（检测到session访问异常），定期检查线程立即退出 (TID: {thread_id})"
                        )
                        break

                if not page_alive:
                    log_msg(f"⚠️ page对象为None，定期检查线程立即退出 (TID: {thread_id})")
                    break

                try:
                    time.sleep(2)  # 每2秒检查一次
                    loop_count += 1

                    # sleep后再次检查session（sleep期间page可能被销毁）
                    try:
                        if self.page is not None:
                            _ = self.page.session
                    except (RuntimeError, AttributeError):
                        log_msg(
                            f"⚠️ page session已销毁（sleep后检测），定期检查线程立即退出 (TID: {thread_id})"
                        )
                        break

                    # 心跳：每10秒更新一次
                    current_time = time.time()
                    if current_time - last_heartbeat_time >= 10:
                        try:
                            heartbeat_data = f"{current_time}:{threading.get_ident()}:{loop_count}"
                            with open(heartbeat_file, "w") as f:
                                f.write(heartbeat_data)
                            log_msg(f"💓 心跳: 定期检查线程运行中 (第{loop_count}次循环)")
                        except Exception as e:
                            log_msg(f"⚠️ 写入心跳文件失败: {e}")
                        last_heartbeat_time = current_time

                    # 检查强制检查标记（主进程主动触发）
                    force_check_exists = os.path.exists(force_check_file)
                    if force_check_exists:
                        log_msg("⚡ 检测到强制检查标记，主动检查截图...")
                        try:
                            os.remove(force_check_file)
                        except Exception:
                            pass

                    # 检查触发文件（强制处理截图）
                    trigger_exists = os.path.exists(trigger_file)
                    if trigger_exists:
                        log_msg("⚡ 检测到触发文件，强制检查截图...")

                    if not os.path.exists(temp_file):
                        # 如果触发文件存在但截图文件不存在，记录警告并删除触发文件
                        if trigger_exists:
                            log_msg("⚠️ 触发文件存在但截图文件不存在，删除触发文件")
                            try:
                                os.remove(trigger_file)
                            except Exception:
                                pass
                        # 即使没有文件，也记录心跳日志（每30次循环）
                        if loop_count % 30 == 0:
                            log_msg(f"💓 心跳: 定期检查线程运行中 (第{loop_count}次循环, 无文件)")
                        continue

                    try:
                        # 获取文件修改时间
                        current_mtime = os.path.getmtime(temp_file)
                        log_msg(
                            f"检测到截图文件，修改时间: {current_mtime}, 上次: {self._last_screenshot_time}"
                        )

                        # 检查是否是新文件（第一次检测到或修改时间不同，或者有触发文件/强制检查）
                        should_process = False
                        if self._last_screenshot_time == 0:
                            log_msg("首次检测到截图文件")
                            should_process = True
                        elif current_mtime != self._last_screenshot_time:
                            log_msg("检测到新截图（修改时间不同）")
                            should_process = True
                        elif trigger_exists or force_check_exists:
                            log_msg("强制处理截图（触发文件或强制检查标记）")
                            should_process = True
                        else:
                            log_msg("文件未变化且无触发标记，跳过")

                        if not should_process:
                            continue

                        # 在处理之前再次检查page session是否仍然有效
                        try:
                            if self.page is not None:
                                _ = self.page.session
                        except (RuntimeError, AttributeError):
                            log_msg(
                                f"⚠️ page session已销毁（处理截图前检测），跳过处理此截图（将由新进程处理） (TID: {thread_id})"
                            )
                            break

                        self._last_screenshot_time = current_mtime

                        log_msg("开始处理新截图...")

                        # 读取截图数据到内存
                        with open(temp_file, "rb") as f:
                            image_data = f.read()

                        log_msg(f"截图大小: {len(image_data)} bytes")

                        # 显示提示（使用安全的方法验证page对象有效性）
                        # 这一步必须在删除文件之前执行
                        ui_update_success = self._safe_run_thread(
                            self._add_message_to_ui,
                            "system",
                            "📷 检测到F2快捷键触发的截图，正在分析...",
                        )

                        if not ui_update_success:
                            log_msg(
                                "⚠️ page session已销毁，无法显示消息，定期检查线程立即退出（文件保留给新进程处理）"
                            )
                            # 不删除文件，让新进程处理
                            # 立即退出定期检查线程
                            break

                        # UI更新成功，现在可以安全地删除文件并启动AI分析
                        # 删除临时文件
                        try:
                            log_msg(f"准备删除临时截图文件: {temp_file} (TID: {thread_id})")
                            os.remove(temp_file)
                            log_msg(f"已删除临时截图文件: {temp_file} (TID: {thread_id})")
                        except Exception as e:
                            log_msg(f"删除临时文件失败: {e}")

                        # 删除触发文件
                        if os.path.exists(trigger_file):
                            try:
                                os.remove(trigger_file)
                                log_msg(f"已删除触发文件: {trigger_file}")
                            except Exception as e:
                                log_msg(f"删除触发文件失败: {e}")

                        # 在后台线程中分析
                        log_msg("启动分析线程...")
                        try:
                            threading.Thread(
                                target=self._analyze_screenshot,
                                args=(image_data, None),
                                daemon=True,
                            ).start()
                        except Exception as e:
                            log_msg(f"⚠️ 启动分析线程失败: {e}")
                            import traceback

                            traceback.print_exc(file=debug_log)

                    except Exception as e:
                        log_msg(f"处理截图失败: {e}")
                        import traceback

                        traceback.print_exc(file=debug_log)

                except Exception as e:
                    # 捕获循环中的所有异常，防止线程退出
                    log_msg(f"❌ 检查过程异常（线程将继续运行）: {e}")
                    import traceback

                    traceback.print_exc(file=debug_log)
                    # 继续运行，不退出

        except Exception as e:
            log_msg(f"❌ 定期检查线程异常退出 (TID: {thread_id}): {e}")
            import traceback

            traceback.print_exc(file=debug_log)
        finally:
            self._screenshot_check_running = False
            # 删除心跳文件
            try:
                if os.path.exists(heartbeat_file):
                    os.remove(heartbeat_file)
                    log_msg(f"已删除心跳文件 (TID: {thread_id})")
            except Exception:
                pass
            log_msg(f"定期检查线程已停止 (TID: {thread_id})")
            debug_log.close()

    def _periodic_ocr_check(self, temp_file: str):
        """OCR专用定期检查线程"""
        import os
        import time

        # 创建专门的日志文件用于调试
        debug_log_path = os.path.join(os.path.dirname(temp_file), "aiat_ocr_check.log")
        debug_log = open(debug_log_path, "a", encoding="utf-8")

        def log_msg(msg):
            """同时输出到日志文件和标准输出"""
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            full_msg = f"[{timestamp}] {msg}\n"
            debug_log.write(full_msg)
            debug_log.flush()
            print(msg)  # 也会被重定向到flet_chat_error.log

        # 触发文件路径
        trigger_file = os.path.join(os.path.dirname(temp_file), "aiat_ocr_trigger.flag")
        heartbeat_file = os.path.join(os.path.dirname(temp_file), "aiat_ocr_heartbeat.flag")

        # 线程ID用于日志
        thread_id = threading.get_ident()
        log_msg(f"启动OCR定期检查线程 (TID: {thread_id})，监控文件: {temp_file}")

        # 心跳相关
        loop_count = 0
        last_heartbeat_time = time.time()

        try:
            while getattr(self, "_ocr_check_running", False):
                # 关键修复：主动检查page session是否有效
                # 如果page已销毁，session访问会抛出异常
                page_alive = False
                if self.page is not None:
                    try:
                        # 尝试访问session来检测page是否仍然有效
                        _ = self.page.session
                        page_alive = True
                    except (RuntimeError, AttributeError):
                        page_alive = False
                        log_msg(
                            f"⚠️ page session已销毁（检测到session访问异常），OCR定期检查线程立即退出 (TID: {thread_id})"
                        )
                        break

                if not page_alive:
                    log_msg(f"⚠️ page对象为None，OCR定期检查线程立即退出 (TID: {thread_id})")
                    break

                try:
                    time.sleep(2)  # 每2秒检查一次
                    loop_count += 1

                    # sleep后再次检查session（sleep期间page可能被销毁）
                    try:
                        if self.page is not None:
                            _ = self.page.session
                    except (RuntimeError, AttributeError):
                        log_msg(
                            f"⚠️ page session已销毁（sleep后检测），OCR定期检查线程立即退出 (TID: {thread_id})"
                        )
                        break

                    # 心跳：每10秒更新一次
                    current_time = time.time()
                    if current_time - last_heartbeat_time >= 10:
                        try:
                            heartbeat_data = f"{current_time}:{threading.get_ident()}:{loop_count}"
                            with open(heartbeat_file, "w") as f:
                                f.write(heartbeat_data)
                            log_msg(f"💓 OCR心跳: 定期检查线程运行中 (第{loop_count}次循环)")
                        except Exception as e:
                            log_msg(f"⚠️ 写入OCR心跳文件失败: {e}")
                        last_heartbeat_time = current_time

                    if not os.path.exists(temp_file):
                        # 即使没有文件，也记录心跳日志（每30次循环）
                        if loop_count % 30 == 0:
                            log_msg(
                                f"💓 OCR心跳: 定期检查线程运行中 (第{loop_count}次循环, 无文件)"
                            )
                        continue

                    try:
                        # 获取文件修改时间
                        current_mtime = os.path.getmtime(temp_file)
                        log_msg(f"检测到OCR截图文件，修改时间: {current_mtime}")

                        # 在处理之前再次检查page session是否仍然有效
                        try:
                            if self.page is not None:
                                _ = self.page.session
                        except (RuntimeError, AttributeError):
                            log_msg(
                                f"⚠️ page session已销毁（处理OCR截图前检测），跳过处理此截图（将由新进程处理） (TID: {thread_id})"
                            )
                            break

                        log_msg("开始处理新OCR截图...")

                        # 读取截图数据到内存
                        with open(temp_file, "rb") as f:
                            image_data = f.read()

                        log_msg(f"OCR截图大小: {len(image_data)} bytes")

                        # 显示提示（使用安全的方法验证page对象有效性）
                        ui_update_success = self._safe_run_thread(
                            self._add_message_to_ui,
                            "system",
                            "📸 检测到F3快捷键触发的OCR截图，正在识别...",
                        )

                        if not ui_update_success:
                            log_msg(
                                "⚠️ page session已销毁，无法显示消息，OCR定期检查线程立即退出（文件保留给新进程处理）"
                            )
                            # 不删除文件，让新进程处理
                            # 立即退出定期检查线程
                            break

                        # UI更新成功，现在可以安全地删除文件并启动OCR分析
                        # 删除临时文件
                        try:
                            log_msg(f"准备删除临时OCR截图文件: {temp_file} (TID: {thread_id})")
                            os.remove(temp_file)
                            log_msg(f"已删除临时OCR截图文件: {temp_file} (TID: {thread_id})")
                        except Exception as e:
                            log_msg(f"删除临时OCR文件失败: {e}")

                        # 删除触发文件
                        if os.path.exists(trigger_file):
                            try:
                                os.remove(trigger_file)
                                log_msg(f"已删除OCR触发文件: {trigger_file}")
                            except Exception as e:
                                log_msg(f"删除OCR触发文件失败: {e}")

                        # 在后台线程中分析
                        log_msg("启动OCR分析线程...")
                        try:
                            threading.Thread(
                                target=self._process_ocr_screenshot,
                                args=(image_data,),
                                daemon=True,
                            ).start()
                        except Exception as e:
                            log_msg(f"⚠️ 启动OCR分析线程失败: {e}")
                            import traceback

                            traceback.print_exc(file=debug_log)

                    except Exception as e:
                        log_msg(f"处理OCR截图失败: {e}")
                        import traceback

                        traceback.print_exc(file=debug_log)

                except Exception as e:
                    # 捕获循环中的所有异常，防止线程退出
                    log_msg(f"❌ OCR检查过程异常（线程将继续运行）: {e}")
                    import traceback

                    traceback.print_exc(file=debug_log)
                    # 继续运行，不退出

        except Exception as e:
            log_msg(f"❌ OCR定期检查线程异常退出 (TID: {thread_id}): {e}")
            import traceback

            traceback.print_exc(file=debug_log)
        finally:
            if hasattr(self, "_ocr_check_running"):
                self._ocr_check_running = False
            # 删除心跳文件
            try:
                if os.path.exists(heartbeat_file):
                    os.remove(heartbeat_file)
                    log_msg(f"已删除OCR心跳文件 (TID: {thread_id})")
            except Exception:
                pass
            log_msg(f"OCR定期检查线程已停止 (TID: {thread_id})")
            debug_log.close()

    def _process_ocr_screenshot(self, image_data: bytes):
        """处理OCR截图 - 使用VisionModel进行识别+翻译"""
        try:
            # 检查视觉模型是否可用
            if not self.vision_model:
                self._add_message_to_ui("error", "视觉模型未启用，无法进行OCR识别")
                return

            # 1. 使用VisionModel进行OCR识别
            # 构建OCR专用提示词
            ocr_prompt = """请识别图片中的所有文字内容。
要求：
1. 只输出文字内容，不要添加任何解释或分析
2. 保持原有的文字布局和格式
3. 如果图片中没有文字，请输出"未识别到任何文字"

请直接输出识别到的文字："""

            # 调用VisionModel进行OCR识别
            # 注意：image_data是bytes类型，可以直接传递
            result = self.vision_model.analyze_screen_content(
                image=image_data,  # 直接传递bytes
                text=None,
                ui_elements=[],
                additional_context=ocr_prompt,
            )

            # 从结果中提取识别的文字
            # analyze_screen_content返回的Dict包含ai_analysis字段
            response_text = result.get("ai_analysis", "")

            # 提取文字内容（移除可能的格式标记）
            original_text = self._extract_text_from_ocr_response(response_text)

            if not original_text or "未识别到任何文字" in original_text:
                self._add_message_to_ui("error", "OCR未识别到任何文本")
                return

            # 2. 翻译
            translated_text = self._translate_text(original_text)

            # 3. 格式化结果
            formatted_result = self._format_ocr_translation_result(original_text, translated_text)

            # 4. 显示到UI
            self._add_message_to_ui("assistant", formatted_result)

        except Exception as e:
            error_msg = f"OCR+翻译处理失败: {str(e)}"
            self._add_message_to_ui("error", error_msg)
            import traceback

            traceback.print_exc()

    def _extract_text_from_ocr_response(self, response: str) -> str:
        """从VisionModel的OCR响应中提取文字"""
        import re

        # 移除可能的markdown代码块标记
        text = re.sub(r"^```.*?\n", "", response, flags=re.DOTALL)
        text = re.sub(r"\n```.*?$", "", text, flags=re.DOTALL)

        # 移除开头的"未识别到任何文字"提示（如果有）
        if text.startswith("未识别到任何文字"):
            return ""

        # 移除多余的空白字符
        text = text.strip()

        return text

    def _translate_text(self, text: str) -> str:
        """使用VisionModel进行翻译"""
        # 检查视觉模型是否可用
        if not self.vision_model:
            # 如果视觉模型不可用，返回原文
            print("视觉模型不可用，返回原文")
            return text

        try:
            # 获取翻译配置
            from ..model.config_loader import model_config_loader

            target_lang = model_config_loader.get_translation_target_lang()
            source_lang = model_config_loader.get_translation_source_lang()

            # 构建翻译提示词
            lang_map = {"zh": "中文", "en": "English", "ja": "日本語", "ko": "한국어"}

            target_lang_name = lang_map.get(target_lang, target_lang)

            prompt = f"""请将以下文本翻译为{target_lang_name}：

原文：
{text}

翻译结果："""

            # 调用现有模型进行翻译
            response = self.vision_model.generate_response(prompt)
            return response.strip()

        except Exception as e:
            # 如果翻译失败，返回原文
            print(f"翻译失败，返回原文: {e}")
            import traceback

            traceback.print_exc()
            return text

    def _format_ocr_translation_result(self, original: str, translated: str) -> str:
        """格式化OCR+翻译结果"""
        lines = [
            "## 📸 OCR识别结果",
            "",
            "### 原文",
            "",
            original,
            "",
            "### 翻译",
            "",
            translated,
            "",
        ]
        return "\n".join(lines)

    def build(self, page: ft.Page):
        """
        构建Flet页面

        Args:
            page: Flet页面对象
        """
        self.page = page
        self._is_page_active = True  # 标记page为活跃状态

        # 添加窗口关闭事件处理
        def on_window_close(e):
            """窗口关闭时的清理"""
            import logging

            logger = logging.getLogger(__name__)
            logger.info("Flet窗口正在关闭，执行清理...")
            self.cleanup()

        page.on_close = on_window_close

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
        page.theme = ft.Theme(color_scheme_seed=ft.Colors.BLUE, use_material3=True)

        # 创建主布局
        main_container = ft.Container(content=self._build_main_content(), expand=True)

        page.add(main_container)

        # 在页面创建后初始化TTS、视觉模型和快捷键
        self._init_tts()

        if not self._vision_initialized:
            self._init_vision_model()
            self._vision_initialized = True

        # 只在启用全局快捷键时初始化（独立进程通常禁用）
        if self.enable_global_hotkey and not self._hotkey_initialized:
            self._init_hotkey_and_selector()
            self._hotkey_initialized = True

        # 添加欢迎消息
        self._add_message_to_ui("system", "🤖 AI助手已就绪，您可以开始对话了！")

        # 检查是否有待处理的截图（F2快捷键触发）
        self._check_pending_screenshot()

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
                    padding=ft.padding.symmetric(horizontal=10, vertical=5),
                ),
                # 输入区域
                ft.Container(content=self._build_input_area(), padding=ft.padding.all(10)),
            ],
            expand=True,
            spacing=0,
        )

    def _build_title_bar(self) -> Any:
        """构建标题栏"""
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(ft.icons.Icons.SMART_TOY, size=24, color=ft.Colors.WHITE),
                    ft.Text(self.title, size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ft.VerticalDivider(width=20, color="transparent"),
                    ft.IconButton(
                        icon=ft.icons.Icons.DELETE,
                        icon_color=ft.Colors.WHITE,
                        tooltip="清空对话",
                        on_click=self._on_clear_chat,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            bgcolor=ft.Colors.BLUE,
            padding=ft.padding.symmetric(horizontal=15, vertical=10),
        )

    def _build_chat_display(self) -> Any:
        """构建聊天显示区域"""
        self.chat_display = ft.Column(
            scroll=ft.ScrollMode.AUTO, auto_scroll=True, expand=True, spacing=10
        )

        # 设置样式
        self.chat_display.bgcolor = ft.Colors.with_opacity(0.5, "#ffffff")
        self.chat_display.border_radius = 10

        return self.chat_display

    def _build_input_area(self) -> Any:
        """构建输入区域"""
        # 图片上传按钮
        self.upload_button = ft.IconButton(
            icon=ft.icons.Icons.ADD_PHOTO_ALTERNATE,
            icon_color=ft.Colors.BLUE,
            tooltip="上传图片识别",
            on_click=self._on_upload_image,
        )

        # 快捷键提示
        shortcut_hint = ft.Text(
            "F2截图AI分析  F3截图OCR翻译",
            size=10,
            color=ft.Colors.GREY_600,
        )

        # 字符计数
        self.char_count = ft.Text("0 / 2000", size=12, color=ft.Colors.GREY_600)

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
            keyboard_type=ft.KeyboardType.TEXT,
        )

        # 发送按钮
        self.send_button = ft.IconButton(
            icon=ft.icons.Icons.SEND,
            icon_color=ft.Colors.WHITE,
            bgcolor=ft.Colors.BLUE,
            tooltip="发送消息",
            on_click=self._on_send_message,
        )

        # 工具栏
        toolbar = ft.Row(
            [
                self.upload_button,
                shortcut_hint,
                ft.VerticalDivider(width=20, color="transparent"),
                self.char_count,
            ],
            alignment=ft.MainAxisAlignment.START,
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
                    bgcolor=ft.Colors.BLUE,
                ),
            ],
            spacing=10,
            expand=True,
        )

        return ft.Container(
            content=ft.Column([toolbar, input_row], spacing=5),
            bgcolor=ft.Colors.WHITE,
            border_radius=10,
            padding=ft.padding.all(10),
            border=ft.border.all(2, ft.Colors.with_opacity(0.3, ft.Colors.GREY_300)),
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

    def _on_upload_image(self, e):
        """处理图片上传 - 使用 tkinter 文件对话框"""
        if self.image_controller is None:
            self._add_message_to_ui("error", "视觉模型未初始化，无法使用图片识别功能")
            return

        # 在后台线程中打开文件选择对话框，避免阻塞 UI
        threading.Thread(target=self._show_file_dialog, daemon=True).start()

    def _show_file_dialog(self):
        """显示文件选择对话框（后台线程）"""
        try:
            import tkinter as tk
            from tkinter import filedialog

            # 创建隐藏的 tkinter 根窗口
            root = tk.Tk()
            root.withdraw()  # 隐藏主窗口
            root.lift()  # 提到最前面
            root.attributes("-topmost", True)

            # 打开文件选择对话框
            file_path = filedialog.askopenfilename(
                title="选择图片文件",
                filetypes=[
                    ("图片文件", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                    ("PNG 文件", "*.png"),
                    ("JPEG 文件", "*.jpg *.jpeg"),
                    ("所有文件", "*.*"),
                ],
            )

            # 销毁窗口
            root.destroy()

            # 如果用户选择了文件
            if file_path:
                self._process_selected_file(file_path)

        except Exception as ex:
            error_msg = f"打开文件对话框失败: {str(ex)}"
            self._add_message_to_ui("error", error_msg)

    def _process_selected_file(self, file_path: str):
        """处理用户选择的文件"""
        try:
            from pathlib import Path

            file_name = Path(file_path).name

            self._add_message_to_ui("system", f"📷 正在分析: {file_name}")

            # 在后台线程中分析
            threading.Thread(
                target=self._analyze_uploaded_image, args=(file_path,), daemon=True
            ).start()

        except Exception as ex:
            error_msg = f"处理文件失败: {str(ex)}"
            self._add_message_to_ui("error", error_msg)

    def _analyze_uploaded_image(self, file_path: str):
        """分析上传的图片（后台线程）"""
        try:
            # 读取图片
            with open(file_path, "rb") as f:
                image_data = f.read()

            # 调用分析控制器
            self.image_controller.analyze_image_file(file_path, image_data)

        except Exception as ex:
            error_msg = f"图片分析失败: {str(ex)}"
            self._add_message_to_ui("error", error_msg)

    def _on_message_received(self, message_type: str, content: str):
        """收到消息时的回调"""
        # 在主线程中更新UI
        if self.page:
            try:
                if message_type == "stream_end":
                    # 流式输出结束，重置状态
                    self.page.run_thread(self._end_streaming_message, content)
                    # 触发TTS语音合成
                    self._speak_response(content)
                elif message_type == "assistant":
                    # 非流式模式的助手消息
                    self.page.run_thread(self._add_message_to_ui, message_type, content)
                    # 触发TTS语音合成
                    self._speak_response(content)
                else:
                    # 使用 run_thread 确保线程安全
                    self.page.run_thread(self._add_message_to_ui, message_type, content)
            except Exception:
                # 如果 run_thread 失败，直接调用（Flet会自动处理）
                if message_type == "stream_end":
                    self._end_streaming_message(content)
                    # 触发TTS语音合成
                    self._speak_response(content)
                elif message_type == "assistant":
                    self._add_message_to_ui(message_type, content)
                    # 触发TTS语音合成
                    self._speak_response(content)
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

        # 只在页面已设置时才调用 update（避免初始化时的错误）
        try:
            if self.page and hasattr(self.chat_display, "page") and self.chat_display.page:
                self.chat_display.update()
        except RuntimeError:
            # 控件还未添加到页面，跳过更新
            pass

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
        in_table = False

        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i]

            # 检测表格开始
            if not in_table and "|" in line and line.strip().startswith("|"):
                # 可能是表格开始，检查下一行是否有分隔线
                if i + 1 < len(lines) and re.search(r"^[\|\s\-]+\|", lines[i + 1]):
                    in_table = True
                    table_lines = []

            # 收集表格行
            if in_table:
                if line.strip() == "":
                    # 空行，表格结束
                    in_table = False
                    if table_lines:
                        table_parts.append(self._parse_markdown_table(table_lines))
                elif "|" in line:
                    table_lines.append(line)
                else:
                    # 非表格行，表格结束
                    in_table = False
                    if table_lines:
                        table_parts.append(self._parse_markdown_table(table_lines))
                    # 添加非表格文本
                    if line.strip():
                        table_parts.append(
                            ft.Markdown(
                                line,
                                selectable=True,
                                extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                            )
                        )
            else:
                # 非表格文本
                if line.strip():
                    table_parts.append(
                        ft.Markdown(
                            "\n".join(lines[i:]),  # 添加到下一个表格或结束
                            selectable=True,
                            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                        )
                    )
                    break

            i += 1

        # 消息内容
        message_content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(icon, size=16, color=text_color),
                        ft.Text(sender, size=12, weight=ft.FontWeight.BOLD, color=text_color),
                    ],
                    spacing=5,
                ),
                ft.Column(table_parts, spacing=5),
            ],
            spacing=5,
        )

        # 消息气泡
        bubble = ft.Container(
            content=message_content,
            bgcolor=bg_color,
            border_radius=10,
            padding=ft.padding.all(12),
            alignment=align,
        )

        return ft.Row([bubble, ft.Container(expand=True)], alignment=ft.MainAxisAlignment.START)

    def _parse_content_with_tables(self, content: str):
        """
        解析内容，检测并转换表格

        Args:
            content: 原始内容（可能包含表格）

        Returns:
            包含表格组件和Markdown组件的列表
        """
        parts = []
        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i]
            stripped = line.strip()

            # 检测表格开始（包含 |）
            if "|" in line and not stripped.startswith("```"):
                # 收集表格行
                table_lines = []
                while i < len(lines) and "|" in lines[i] and not lines[i].strip().startswith("```"):
                    table_lines.append(lines[i])
                    i += 1

                # 解析表格
                if len(table_lines) >= 2:  # 至少需要表头和分隔行
                    parts.append(self._parse_markdown_table(table_lines))
                else:
                    # 表格不完整，使用 Markdown
                    parts.append(
                        ft.Markdown(
                            "\n".join(table_lines),
                            selectable=True,
                            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                        )
                    )
                continue

            # 收集非表格文本
            text_lines = []
            while i < len(lines) and ("|" not in lines[i] or lines[i].strip().startswith("```")):
                text_lines.append(lines[i])
                i += 1
                # 如果遇到表格行，停止收集
                if i < len(lines) and "|" in lines[i] and not lines[i].strip().startswith("```"):
                    break

            # 添加非表格文本
            if text_lines:
                text_content = "\n".join(text_lines).strip()
                if text_content:
                    parts.append(
                        ft.Markdown(
                            text_content,
                            selectable=True,
                            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                        )
                    )

        return (
            parts
            if parts
            else [
                ft.Markdown(
                    content, selectable=True, extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
                )
            ]
        )

    def _parse_markdown_table(self, table_lines):
        """
        解析Markdown表格并创建自定义表格组件

        使用 Column + Row 手动构建表格，确保正确渲染
        参考：test_custom_table.py 的成功实现
        """
        if not table_lines or len(table_lines) < 2:
            return ft.Markdown(
                "\n".join(table_lines) if table_lines else "",
                selectable=True,
                extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
            )

        # 解析表头
        header_line = table_lines[0]
        headers = [cell.strip() for cell in header_line.split("|") if cell.strip()]

        # 解析数据行（跳过分隔行，即第二行）
        rows = []
        for line in table_lines[2:]:
            if "|" in line:
                cells = [cell.strip() for cell in line.split("|") if cell.strip()]
                if cells:
                    rows.append(cells)

        if not headers or not rows:
            # 如果解析失败，回退到 Markdown
            return ft.Markdown(
                "\n".join(table_lines),
                selectable=True,
                extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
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
                        no_wrap=False,  # 允许换行
                    ),
                    width=col_width,  # 固定宽度，确保与数据行对齐
                    padding=ft.padding.all(10),
                    bgcolor=ft.Colors.BLUE,
                    alignment=ft.alignment.Alignment(0, 0),
                )
            )

        header_row = ft.Row(header_cells, spacing=1)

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
                            no_wrap=False,  # 允许换行
                        ),
                        width=col_width,  # 固定宽度，确保与表头对齐
                        padding=ft.padding.all(10),
                        bgcolor=(
                            ft.Colors.WHITE
                            if i % 2 == 0
                            else ft.Colors.with_opacity(0.05, ft.Colors.GREY_200)
                        ),
                        alignment=ft.alignment.Alignment(0, 0),
                    )
                )

            data_rows.append(ft.Row(row_cells, spacing=1))

        # 组装表格
        table = ft.Column([header_row] + data_rows, spacing=1)

        # 添加边框和样式
        return ft.Container(
            content=table,
            border=ft.border.all(2, ft.Colors.GREY_400),
            border_radius=8,
            padding=ft.padding.all(2),
            width=col_width * column_count + (column_count - 1) * 1 + 4,  # 设置容器总宽度
        )

    def _create_message_bubble(
        self, message_type: str, content: str, parse_tables: bool = True
    ) -> ft.Container:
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
                content, selectable=True, extension_set=ft.MarkdownExtensionSet.GITHUB_WEB
            )

        message_content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(icon, size=16, color=text_color),
                        ft.Text(sender, size=12, weight=ft.FontWeight.BOLD, color=text_color),
                    ],
                    spacing=5,
                ),
                content_column,
            ],
            spacing=5,
        )

        # 消息气泡
        bubble = ft.Container(
            content=message_content,
            bgcolor=bg_color,
            border_radius=10,
            padding=ft.padding.all(12),
            alignment=align,
            width=None,  # 让Flet自动计算宽度
        )

        # 用户消息右对齐
        if message_type == "user":
            return ft.Row([ft.Container(expand=True), bubble], alignment=ft.MainAxisAlignment.END)
        else:
            return ft.Row([bubble, ft.Container(expand=True)], alignment=ft.MainAxisAlignment.START)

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
                            if hasattr(child, "content") and isinstance(child.content, ft.Column):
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
                            if hasattr(child, "content") and isinstance(child.content, ft.Column):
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

        print("[DEBUG] Streaming message replaced with complete message (with table)")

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
    from src.model.config_loader import model_config_loader
    from src.model.model_factory import create_model

    model_type = model_config_loader.get_model_type()
    model_config = model_config_loader.get_model_config(model_type)
    model = create_model(model_type, model_config)

    # 启动Flet应用
    chat_app = FletChatWindow(model)
    ft.app(target=chat_app.build)


if __name__ == "__main__":
    main()
