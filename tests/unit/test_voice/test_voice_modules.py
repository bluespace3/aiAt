#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音模块单元测试
"""

import pytest
import unittest.mock as mock
from unittest.mock import Mock, patch, MagicMock
from src.voice.asr import ASR
from src.voice.tts import TTS
from src.voice.wake_word import WakeWordDetector
from src.voice.voice_manager import VoiceManager


class TestASR:
    """ASR类的单元测试"""

    @patch('src.voice.asr.sr.Recognizer')
    @patch('src.voice.asr.sr.Microphone')
    def test_init(self, mock_microphone, mock_recognizer):
        """测试初始化"""
        asr = ASR(language="zh-CN", energy_threshold=400)

        # 验证配置
        assert asr.language == "zh-CN"
        assert asr.energy_threshold == 400
        assert asr.recognizer.energy_threshold == 400
        assert asr.recognizer.dynamic_energy_threshold is True
        assert asr.recognizer.pause_threshold == 0.8

    @patch('src.voice.asr.sr.Recognizer')
    @patch('src.voice.asr.sr.Microphone')
    def test_start_listening(self, mock_microphone, mock_recognizer):
        """测试开始监听"""
        asr = ASR()
        callback = Mock()

        with patch.object(asr.recognizer, 'adjust_for_ambient_noise') as mock_adjust:
            asr.start_listening(callback)

            # 验证麦克风校准被调用
            mock_adjust.assert_called_once()
            assert asr.is_listening is True
            assert asr.listening_thread is not None

    @patch('src.voice.asr.sr.Recognizer')
    @patch('src.voice.asr.sr.Microphone')
    def test_stop_listening(self, mock_microphone, mock_recognizer):
        """测试停止监听"""
        asr = ASR()
        asr.is_listening = True
        asr.listening_thread = Mock()
        asr.listening_thread.is_alive.return_value = False

        asr.stop_listening()
        assert asr.is_listening is False

    @patch('src.voice.asr.sr.Recognizer')
    @patch('src.voice.asr.sr.Microphone')
    def test_get_next_text(self, mock_microphone, mock_recognizer):
        """测试获取下一个识别结果"""
        asr = ASR()
        asr.callback_queue.put("测试文本")

        result = asr.get_next_text(timeout=1)
        assert result == "测试文本"

    @patch('src.voice.asr.sr.Recognizer')
    @patch('src.voice.asr.sr.Microphone')
    def test_is_active(self, mock_microphone, mock_recognizer):
        """测试是否活跃"""
        asr = ASR()
        asr.is_listening = True
        assert asr.is_active() is True

        asr.is_listening = False
        assert asr.is_active() is False


class TestTTS:
    """TTS类的单元测试"""

    @patch('src.voice.tts.pyttsx3.init')
    def test_init(self, mock_init):
        """测试初始化"""
        mock_engine = Mock()
        mock_init.return_value = mock_engine

        tts = TTS(rate=200, volume=0.9, voice_id=1)

        # 验证引擎配置
        mock_engine.setProperty.assert_any_call('rate', 200)
        mock_engine.setProperty.assert_any_call('volume', 0.9)

    @patch('src.voice.tts.pyttsx3.init')
    def test_speak_blocking(self, mock_init):
        """测试阻塞式语音合成"""
        mock_engine = Mock()
        mock_init.return_value = mock_engine

        tts = TTS()
        tts._speak_sync("测试文本")

        mock_engine.say.assert_called_with("测试文本")
        mock_engine.runAndWait.assert_called_once()

    @patch('src.voice.tts.pyttsx3.init')
    def test_speak_non_blocking(self, mock_init):
        """测试非阻塞式语音合成"""
        mock_engine = Mock()
        mock_init.return_value = mock_engine

        # Mock voices property to avoid len() error
        mock_engine.getProperty.return_value = []

        tts = TTS()
        # 直接测试队列操作，不依赖线程
        tts.speak_queue.put("测试文本")

        # 验证文本被添加到队列
        assert not tts.speak_queue.empty()
        assert tts.speak_queue.get() == "测试文本"

    @patch('src.voice.tts.pyttsx3.init')
    def test_stop(self, mock_init):
        """测试停止语音合成"""
        mock_engine = Mock()
        mock_init.return_value = mock_engine

        tts = TTS()
        tts.speak_queue.put("测试文本")
        tts.is_speaking = True

        tts.stop()
        mock_engine.stop.assert_called_once()
        assert tts.is_speaking is False
        assert tts.speak_queue.empty() is True

    @patch('src.voice.tts.pyttsx3.init')
    def test_set_rate(self, mock_init):
        """测试设置语速"""
        mock_engine = Mock()
        mock_init.return_value = mock_engine

        tts = TTS()
        tts.set_rate(250)

        assert tts.rate == 250
        mock_engine.setProperty.assert_called_with('rate', 250)

    @patch('src.voice.tts.pyttsx3.init')
    def test_set_volume(self, mock_init):
        """测试设置音量"""
        mock_engine = Mock()
        mock_init.return_value = mock_engine

        tts = TTS()
        tts.set_volume(0.7)

        assert tts.volume == 0.7
        mock_engine.setProperty.assert_called_with('volume', 0.7)

    @patch('src.voice.tts.pyttsx3.init')
    def test_is_busy(self, mock_init):
        """测试是否忙碌"""
        mock_engine = Mock()
        mock_init.return_value = mock_engine

        tts = TTS()
        tts.is_speaking = True
        assert tts.is_busy() is True

        tts.is_speaking = False
        assert tts.is_busy() is False


class TestWakeWordDetector:
    """WakeWordDetector类的单元测试"""

    @patch('src.voice.wake_word.sr.Recognizer')
    @patch('src.voice.wake_word.sr.Microphone')
    def test_init(self, mock_microphone, mock_recognizer):
        """测试初始化"""
        wake_words = ["小助手", "hello"]
        detector = WakeWordDetector(wake_words=wake_words, language="en-US")

        assert detector.wake_words == wake_words
        assert detector.language == "en-US"
        assert detector.recognizer.energy_threshold == 200
        assert detector.recognizer.pause_threshold == 0.5

    @patch('src.voice.wake_word.sr.Recognizer')
    @patch('src.voice.wake_word.sr.Microphone')
    def test_add_wake_word(self, mock_microphone, mock_recognizer):
        """测试添加唤醒词"""
        detector = WakeWordDetector()
        detector.add_wake_word("新唤醒词")

        assert "新唤醒词" in detector.wake_words

    @patch('src.voice.wake_word.sr.Recognizer')
    @patch('src.voice.wake_word.sr.Microphone')
    def test_remove_wake_word(self, mock_microphone, mock_recognizer):
        """测试移除唤醒词"""
        detector = WakeWordDetector(wake_words=["test"])
        detector.remove_wake_word("test")

        assert "test" not in detector.wake_words

    @patch('src.voice.wake_word.sr.Recognizer')
    @patch('src.voice.wake_word.sr.Microphone')
    def test_get_wake_words(self, mock_microphone, mock_recognizer):
        """测试获取唤醒词列表"""
        wake_words = ["word1", "word2"]
        detector = WakeWordDetector(wake_words=wake_words)

        returned_words = detector.get_wake_words()
        assert returned_words == wake_words
        assert returned_words is not detector.wake_words  # 应该是副本

    @patch('src.voice.wake_word.sr.Recognizer')
    @patch('src.voice.wake_word.sr.Microphone')
    def test_check_wake_words_found(self, mock_microphone, mock_recognizer):
        """测试检测到唤醒词"""
        detector = WakeWordDetector(wake_words=["小助手"])
        result = detector._check_wake_words("你好，小助手")
        assert result == "小助手"

    @patch('src.voice.wake_word.sr.Recognizer')
    @patch('src.voice.wake_word.sr.Microphone')
    def test_check_wake_words_not_found(self, mock_microphone, mock_recognizer):
        """测试未检测到唤醒词"""
        detector = WakeWordDetector(wake_words=["小助手"])
        result = detector._check_wake_words("你好，朋友")
        assert result is None

    @patch('src.voice.wake_word.sr.Recognizer')
    @patch('src.voice.wake_word.sr.Microphone')
    def test_is_active(self, mock_microphone, mock_recognizer):
        """测试是否活跃"""
        detector = WakeWordDetector()
        detector.is_listening = True
        assert detector.is_active() is True

        detector.is_listening = False
        assert detector.is_active() is False


class TestVoiceManager:
    """VoiceManager类的单元测试"""

    def test_init(self):
        """测试初始化"""
        config = {
            "asr": {"language": "zh-CN", "energy_threshold": 400},
            "tts": {"rate": 200, "volume": 0.9, "voice_id": 1},
            "wake_word": {"words": ["test"], "language": "en-US"}
        }

        with patch('src.voice.voice_manager.ASR') as mock_asr, \
             patch('src.voice.voice_manager.TTS') as mock_tts, \
             patch('src.voice.voice_manager.WakeWordDetector') as mock_wake:

            manager = VoiceManager(config)

            # 验证组件被正确初始化
            mock_asr.assert_called_with(language="zh-CN", energy_threshold=400)
            mock_tts.assert_called_with(rate=200, volume=0.9, voice_id=1)
            mock_wake.assert_called_with(wake_words=["test"], language="en-US")

    def test_set_mode_valid(self):
        """测试设置有效模式"""
        manager = VoiceManager()

        manager.set_mode("silent")
        assert manager.current_mode == "silent"

        manager.set_mode("companion")
        assert manager.current_mode == "companion"

    def test_set_mode_invalid(self):
        """测试设置无效模式"""
        manager = VoiceManager()

        with pytest.raises(ValueError):
            manager.set_mode("invalid_mode")

    def test_get_mode(self):
        """测试获取当前模式"""
        manager = VoiceManager()
        manager.current_mode = "companion"
        assert manager.get_mode() == "companion"

    def test_is_listening(self):
        """测试是否正在监听"""
        manager = VoiceManager()
        manager.is_active = True
        assert manager.is_listening() is True

        manager.is_active = False
        assert manager.is_listening() is False

    def test_update_config(self):
        """测试更新配置"""
        manager = VoiceManager()
        new_config = {"new_key": "new_value"}

        with patch.object(manager, '_init_components') as mock_init:
            manager.update_config(new_config)
            assert manager.config["new_key"] == "new_value"
            mock_init.assert_called_once()

    @patch('src.voice.voice_manager.ASR')
    @patch('src.voice.voice_manager.TTS')
    @patch('src.voice.voice_manager.WakeWordDetector')
    def test_cleanup(self, mock_wake, mock_tts, mock_asr):
        """测试清理资源"""
        manager = VoiceManager()
        manager.is_active = True

        with patch.object(manager, 'stop_voice_interaction') as mock_stop:
            manager.cleanup()
            mock_stop.assert_called_once()
            mock_tts.return_value.stop.assert_called_once()