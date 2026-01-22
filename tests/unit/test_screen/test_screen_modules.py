#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
屏幕模块单元测试
"""

import pytest
import unittest.mock as mock
from unittest.mock import Mock, patch, MagicMock
from PIL import Image, ImageDraw
from src.screen.screenshot import Screenshot
from src.screen.ocr import OCR
from src.screen.multimodal import MultimodalAnalyzer
from src.screen.screen_manager import ScreenManager


class TestScreenshot:
    """Screenshot类的单元测试"""

    @patch('src.screen.screenshot.ImageGrab')
    def test_capture_full_screen_success(self, mock_imagegrab):
        """测试全屏截图成功"""
        # 创建模拟图像
        mock_image = Mock(spec=Image.Image)
        mock_imagegrab.grab.return_value = mock_image

        screenshot = Screenshot()
        result = screenshot.capture_full_screen()

        assert result == mock_image
        mock_imagegrab.grab.assert_called_once()

    @patch('src.screen.screenshot.ImageGrab')
    def test_capture_full_screen_failure(self, mock_imagegrab):
        """测试全屏截图失败"""
        mock_imagegrab.grab.side_effect = Exception("截图失败")

        screenshot = Screenshot()
        result = screenshot.capture_full_screen()

        assert result is None

    @patch('src.screen.screenshot.ImageGrab')
    def test_capture_region_success(self, mock_imagegrab):
        """测试区域截图成功"""
        mock_image = Mock(spec=Image.Image)
        mock_imagegrab.grab.return_value = mock_image

        screenshot = Screenshot()
        bbox = (100, 100, 200, 200)
        result = screenshot.capture_region(bbox)

        assert result == mock_image
        mock_imagegrab.grab.assert_called_with(bbox=bbox)

    @patch('src.screen.screenshot.ImageGrab')
    def test_get_screen_size(self, mock_imagegrab):
        """测试获取屏幕尺寸"""
        mock_image = Mock(spec=Image.Image)
        mock_image.size = (1920, 1080)
        mock_imagegrab.grab.return_value = mock_image

        screenshot = Screenshot()
        width, height = screenshot.get_screen_size()

        assert width == 1920
        assert height == 1080

    @patch('src.screen.screenshot.ImageGrab')
    def test_get_screen_size_failure(self, mock_imagegrab):
        """测试获取屏幕尺寸失败"""
        mock_imagegrab.grab.side_effect = Exception("获取屏幕尺寸失败")

        screenshot = Screenshot()
        width, height = screenshot.get_screen_size()

        assert width == 1920
        assert height == 1080  # 默认值

    @patch('src.screen.screenshot.ImageGrab')
    def test_save_screenshot_success(self, mock_imagegrab):
        """测试保存截图成功"""
        mock_image = Mock(spec=Image.Image)
        mock_image.save.return_value = None

        screenshot = Screenshot()
        result = screenshot.save_screenshot(mock_image, "test.png")

        assert result is True
        mock_image.save.assert_called_with("test.png")

    @patch('src.screen.screenshot.ImageGrab')
    def test_save_screenshot_failure(self, mock_imagegrab):
        """测试保存截图失败"""
        mock_image = Mock(spec=Image.Image)
        mock_image.save.side_effect = Exception("保存失败")

        screenshot = Screenshot()
        result = screenshot.save_screenshot(mock_image, "test.png")

        assert result is False

    @patch('src.screen.screenshot.ImageGrab')
    @patch('src.screen.screenshot.cv2')
    @patch('src.screen.screenshot.np')
    def test_convert_to_opencv_success(self, mock_np, mock_cv2, mock_imagegrab):
        """测试转换为OpenCV格式成功"""
        mock_image = Mock(spec=Image.Image)
        mock_rgb_image = Mock(spec=Image.Image)
        mock_image.convert.return_value = mock_rgb_image
        mock_np.array.return_value = "numpy_array"
        mock_cv2.cvtColor.return_value = "opencv_image"

        screenshot = Screenshot()
        result = screenshot.convert_to_opencv(mock_image)

        assert result == "opencv_image"
        mock_image.convert.assert_called_with('RGB')
        mock_cv2.cvtColor.assert_called_once()

    @patch('src.screen.screenshot.ImageGrab')
    @patch('src.screen.screenshot.cv2')
    @patch('src.screen.screenshot.np')
    def test_convert_to_opencv_failure(self, mock_np, mock_cv2, mock_imagegrab):
        """测试转换为OpenCV格式失败"""
        mock_image = Mock(spec=Image.Image)
        mock_image.convert.side_effect = Exception("转换失败")

        screenshot = Screenshot()
        result = screenshot.convert_to_opencv(mock_image)

        assert result is None


class TestOCR:
    """OCR类的单元测试"""

    @patch('src.screen.ocr.pytesseract')
    def test_init_with_default_config(self, mock_pytesseract):
        """测试默认配置初始化"""
        ocr = OCR()

        assert ocr.language == "chi_sim+eng"
        assert ocr.psm_mode == 3
        assert ocr.oem_mode == 3

    @patch('src.screen.ocr.pytesseract')
    def test_init_with_custom_config(self, mock_pytesseract):
        """测试自定义配置初始化"""
        config = {
            "language": "eng",
            "psm_mode": 6,
            "oem_mode": 1,
            "tesseract_path": "/custom/path/tesseract"
        }
        ocr = OCR(config)

        assert ocr.language == "eng"
        assert ocr.psm_mode == 6
        assert ocr.oem_mode == 1
        mock_pytesseract.pytesseract.tesseract_cmd = "/custom/path/tesseract"

    @patch('src.screen.ocr.pytesseract')
    def test_recognize_text_success(self, mock_pytesseract):
        """测试文本识别成功"""
        mock_pytesseract.image_to_string.return_value = "识别的文本"
        mock_image = Mock(spec=Image.Image)

        ocr = OCR()
        result = ocr.recognize_text(mock_image)

        assert result == "识别的文本"
        mock_pytesseract.image_to_string.assert_called_once()

    @patch('src.screen.ocr.pytesseract')
    def test_recognize_text_empty(self, mock_pytesseract):
        """测试识别空文本"""
        mock_pytesseract.image_to_string.return_value = ""
        mock_image = Mock(spec=Image.Image)

        ocr = OCR()
        result = ocr.recognize_text(mock_image)

        assert result == ""

    @patch('src.screen.ocr.pytesseract')
    def test_recognize_text_failure(self, mock_pytesseract):
        """测试文本识别失败"""
        mock_pytesseract.image_to_string.side_effect = Exception("OCR失败")
        mock_image = Mock(spec=Image.Image)

        ocr = OCR()
        result = ocr.recognize_text(mock_image)

        assert result is None

    @patch('src.screen.ocr.pytesseract')
    def test_recognize_text_with_boxes_success(self, mock_pytesseract):
        """测试带位置信息的文本识别成功"""
        mock_data = {
            'text': ['text1', 'text2'],
            'conf': [90, 40],  # 第二个置信度低于阈值
            'left': [10, 20],
            'top': [30, 40],
            'width': [50, 60],
            'height': [70, 80]
        }
        mock_pytesseract.image_to_data.return_value = mock_data
        mock_image = Mock(spec=Image.Image)

        ocr = OCR()
        result = ocr.recognize_text_with_boxes(mock_image)

        assert len(result['text']) == 1  # 只有第一个文本通过置信度过滤
        assert result['text'][0] == 'text1'
        assert result['conf'][0] == 90

    @patch('src.screen.ocr.pytesseract')
    def test_detect_language_chinese_english(self, mock_pytesseract):
        """测试中英文语言检测"""
        ocr = OCR()
        text = "Hello 你好 World 世界"

        languages = ocr.detect_language(text)

        assert "chinese" in languages
        assert "english" in languages

    @patch('src.screen.ocr.pytesseract')
    def test_detect_language_only_english(self, mock_pytesseract):
        """测试仅英文语言检测"""
        ocr = OCR()
        text = "Hello World"

        languages = ocr.detect_language(text)

        assert "english" in languages
        assert "chinese" not in languages

    @patch('src.screen.ocr.pytesseract')
    def test_set_language(self, mock_pytesseract):
        """测试设置语言"""
        ocr = OCR()
        ocr.set_language("jpn+eng")

        assert ocr.language == "jpn+eng"


class TestMultimodalAnalyzer:
    """MultimodalAnalyzer类的单元测试"""

    def test_init_with_default_config(self):
        """测试默认配置初始化"""
        analyzer = MultimodalAnalyzer()

        assert "game" in analyzer.scene_keywords
        assert "button" in analyzer.ui_patterns

    def test_init_with_custom_config(self):
        """测试自定义配置初始化"""
        config = {"custom_key": "custom_value"}
        analyzer = MultimodalAnalyzer(config)

        assert analyzer.config["custom_key"] == "custom_value"

    def test_analyze_screen_content_game(self):
        """测试游戏场景分析"""
        analyzer = MultimodalAnalyzer()
        text = "当前血量：100/100，得分：5000"

        result = analyzer.analyze_screen_content(text)

        assert result["scene_type"] == "game"
        assert "血量" in result["detected_text"]
        assert "检测到游戏界面" in result["suggested_action"]

    def test_analyze_screen_content_video(self):
        """测试视频场景分析"""
        analyzer = MultimodalAnalyzer()
        text = "视频播放器 - 音量：80%"

        result = analyzer.analyze_screen_content(text)

        assert result["scene_type"] == "video"
        assert "视频播放器" in result["suggested_action"]

    def test_analyze_screen_content_browser(self):
        """测试浏览器场景分析"""
        analyzer = MultimodalAnalyzer()
        text = "https://www.example.com - Google搜索"

        result = analyzer.analyze_screen_content(text)

        assert result["scene_type"] == "browser"
        assert "浏览器" in result["suggested_action"]

    def test_analyze_screen_content_document(self):
        """测试文档场景分析"""
        analyzer = MultimodalAnalyzer()
        text = "Word文档 - 编辑模式"

        result = analyzer.analyze_screen_content(text)

        assert result["scene_type"] == "document"
        assert "文档编辑" in result["suggested_action"]

    def test_analyze_screen_content_chat(self):
        """测试聊天场景分析"""
        analyzer = MultimodalAnalyzer()
        text = "微信聊天 - 在线状态"

        result = analyzer.analyze_screen_content(text)

        assert result["scene_type"] == "chat"
        assert "聊天界面" in result["suggested_action"]

    def test_analyze_screen_content_code(self):
        """测试代码场景分析"""
        analyzer = MultimodalAnalyzer()
        text = "def hello_world():\n    print('Hello World')"

        result = analyzer.analyze_screen_content(text)

        assert result["scene_type"] == "code"
        assert "代码编辑" in result["suggested_action"]

    def test_analyze_screen_content_unknown(self):
        """测试未知场景分析"""
        analyzer = MultimodalAnalyzer()
        text = "随机文本内容"

        result = analyzer.analyze_screen_content(text)

        assert result["scene_type"] == "unknown"
        assert "分析了当前屏幕内容" in result["suggested_action"]

    def test_detect_scene_type_empty_text(self):
        """测试空文本场景检测"""
        analyzer = MultimodalAnalyzer()
        result = analyzer._detect_scene_type("")

        assert result == "unknown"

    def test_detect_ui_elements(self):
        """测试UI元素检测"""
        analyzer = MultimodalAnalyzer()
        text = "点击按钮进行输入框操作"

        elements = analyzer._detect_ui_elements(text)

        assert "button" in elements
        assert "input" in elements

    def test_extract_key_info_game(self):
        """测试游戏关键信息提取"""
        analyzer = MultimodalAnalyzer()
        text = "血量: 150, 得分: 10000"

        key_info = analyzer._extract_key_info(text, "game")

        assert key_info["hp"] == 150
        assert key_info["score"] == 10000

    def test_extract_key_info_video(self):
        """测试视频关键信息提取"""
        analyzer = MultimodalAnalyzer()
        text = "当前时间: 01:30:45"

        key_info = analyzer._extract_key_info(text, "video")

        assert "current_time" in key_info

    def test_add_scene_keywords(self):
        """测试添加场景关键词"""
        analyzer = MultimodalAnalyzer()
        analyzer.add_scene_keywords("test_scene", ["keyword1", "keyword2"])

        assert "test_scene" in analyzer.scene_keywords
        assert "keyword1" in analyzer.scene_keywords["test_scene"]

    def test_add_ui_pattern(self):
        """测试添加UI模式"""
        analyzer = MultimodalAnalyzer()
        analyzer.add_ui_pattern("test_element", r"test_pattern")

        assert "test_element" in analyzer.ui_patterns
        assert analyzer.ui_patterns["test_element"] == r"test_pattern"

    def test_get_supported_scenes(self):
        """测试获取支持的场景类型"""
        analyzer = MultimodalAnalyzer()
        scenes = analyzer.get_supported_scenes()

        assert "game" in scenes
        assert "video" in scenes

    def test_get_supported_ui_elements(self):
        """测试获取支持的UI元素类型"""
        analyzer = MultimodalAnalyzer()
        elements = analyzer.get_supported_ui_elements()

        assert "button" in elements
        assert "input" in elements


class TestScreenManager:
    """ScreenManager类的单元测试"""

    def test_init_with_default_config(self):
        """测试默认配置初始化"""
        manager = ScreenManager()

        assert isinstance(manager.screenshot, Screenshot)
        assert isinstance(manager.ocr, OCR)
        assert isinstance(manager.analyzer, MultimodalAnalyzer)

    def test_init_with_custom_config(self):
        """测试自定义配置初始化"""
        config = {
            "ocr": {"language": "eng"},
            "analyzer": {"custom_key": "value"},
            "monitoring": {"interval": 5.0}
        }
        manager = ScreenManager(config)

        assert manager.ocr.language == "eng"
        assert manager.monitoring_config["interval"] == 5.0

    @patch('src.screen.screen_manager.Screenshot')
    @patch('src.screen.screen_manager.OCR')
    @patch('src.screen.screen_manager.MultimodalAnalyzer')
    def test_analyze_current_screen_success(self, mock_analyzer, mock_ocr, mock_screenshot):
        """测试分析当前屏幕成功"""
        # 设置mock返回值
        mock_screenshot_instance = Mock()
        mock_screenshot.return_value = mock_screenshot_instance
        mock_screenshot_instance.capture_full_screen.return_value = Mock(spec=Image.Image)

        mock_ocr_instance = Mock()
        mock_ocr.return_value = mock_ocr_instance
        mock_ocr_instance.recognize_text.return_value = "测试文本"

        mock_analyzer_instance = Mock()
        mock_analyzer.return_value = mock_analyzer_instance
        mock_analyzer_instance.analyze_screen_content.return_value = {"scene_type": "test"}

        manager = ScreenManager()
        result = manager.analyze_current_screen()

        assert result["scene_type"] == "test"
        mock_screenshot_instance.capture_full_screen.assert_called_once()
        mock_ocr_instance.recognize_text.assert_called_once()
        mock_analyzer_instance.analyze_screen_content.assert_called_once()

    @patch('src.screen.screen_manager.Screenshot')
    def test_analyze_current_screen_screenshot_failure(self, mock_screenshot):
        """测试截图失败时的分析"""
        mock_screenshot_instance = Mock()
        mock_screenshot.return_value = mock_screenshot_instance
        mock_screenshot_instance.capture_full_screen.return_value = None

        manager = ScreenManager()
        result = manager.analyze_current_screen()

        assert result is None

    @patch('src.screen.screen_manager.Screenshot')
    @patch('src.screen.screen_manager.OCR')
    def test_analyze_current_screen_ocr_failure(self, mock_ocr, mock_screenshot):
        """测试OCR失败时的分析"""
        mock_screenshot_instance = Mock()
        mock_screenshot.return_value = mock_screenshot_instance
        mock_screenshot_instance.capture_full_screen.return_value = Mock(spec=Image.Image)

        mock_ocr_instance = Mock()
        mock_ocr.return_value = mock_ocr_instance
        mock_ocr_instance.recognize_text.return_value = None

        manager = ScreenManager()
        result = manager.analyze_current_screen()

        assert result is None

    @patch('src.screen.screen_manager.Screenshot')
    def test_analyze_selected_region_success(self, mock_screenshot):
        """测试分析指定区域成功"""
        mock_screenshot_instance = Mock()
        mock_screenshot.return_value = mock_screenshot_instance
        mock_screenshot_instance.capture_region.return_value = Mock(spec=Image.Image)

        with patch('src.screen.screen_manager.OCR') as mock_ocr, \
             patch('src.screen.screen_manager.MultimodalAnalyzer') as mock_analyzer:

            mock_ocr_instance = Mock()
            mock_ocr.return_value = mock_ocr_instance
            mock_ocr_instance.recognize_text.return_value = "区域文本"

            mock_analyzer_instance = Mock()
            mock_analyzer.return_value = mock_analyzer_instance
            mock_analyzer_instance.analyze_screen_content.return_value = {"scene_type": "region"}

            manager = ScreenManager()
            bbox = (100, 100, 200, 200)
            result = manager.analyze_selected_region(bbox)

            assert result["scene_type"] == "region"
            mock_screenshot_instance.capture_region.assert_called_with(bbox)

    def test_set_monitoring_config(self):
        """测试设置监控配置"""
        manager = ScreenManager()
        new_config = {"interval": 3.0, "new_key": "new_value"}

        manager.set_monitoring_config(new_config)

        assert manager.monitoring_config["interval"] == 3.0
        assert manager.monitoring_config["new_key"] == "new_value"

    def test_get_monitoring_config(self):
        """测试获取监控配置"""
        manager = ScreenManager()
        config = manager.get_monitoring_config()

        assert isinstance(config, dict)
        assert "interval" in config

    def test_is_monitoring_active(self):
        """测试监控活跃状态"""
        manager = ScreenManager()
        manager.is_monitoring = True

        assert manager.is_monitoring_active() is True

        manager.is_monitoring = False
        assert manager.is_monitoring_active() is False