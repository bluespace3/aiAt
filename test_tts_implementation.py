#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for TTS implementation in FletChatWindow
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_tts_config_loading():
    """Test TTS configuration loading"""
    from src.config.config_manager import ConfigManager

    config_manager = ConfigManager()

    # Test TTS settings
    auto_tts_enabled = config_manager.get("voice.auto_tts_enabled", True)
    rate = config_manager.get("voice.rate", 250)
    volume = config_manager.get("voice.volume", 0.8)

    print(f"TTS Config - Enabled: {auto_tts_enabled}, Rate: {rate}, Volume: {volume}")

    assert isinstance(auto_tts_enabled, bool), "auto_tts_enabled should be boolean"
    assert isinstance(rate, int) and 50 <= rate <= 300, f"Rate should be int between 50-300, got {rate}"
    assert isinstance(volume, (int, float)) and 0.0 <= volume <= 1.0, f"Volume should be float between 0-1, got {volume}"

    print("✓ TTS configuration loading test passed")

def test_tts_initialization():
    """Test TTS initialization"""
    try:
        from src.voice.tts import TTS

        # Test with default values
        tts = TTS(rate=250, volume=0.8)
        print("✓ TTS initialization test passed")

        # Clean up
        tts.stop()

    except Exception as e:
        print(f"✗ TTS initialization failed: {e}")
        raise

def test_flet_chat_window_tts_integration():
    """Test FletChatWindow TTS integration"""
    try:
        from src.ui.flet_chat_window import FletChatWindow

        # Create window instance
        chat_window = FletChatWindow()

        # Test TTS attributes exist
        assert hasattr(chat_window, 'tts'), "FletChatWindow should have tts attribute"
        assert hasattr(chat_window, 'config_manager'), "FletChatWindow should have config_manager attribute"

        # Test TTS methods exist
        assert hasattr(chat_window, '_init_tts'), "FletChatWindow should have _init_tts method"
        assert hasattr(chat_window, '_speak_response'), "FletChatWindow should have _speak_response method"

        print("✓ FletChatWindow TTS integration test passed")

    except Exception as e:
        print(f"✗ FletChatWindow TTS integration failed: {e}")
        raise

if __name__ == "__main__":
    print("Testing TTS Implementation...")
    print("=" * 50)

    try:
        test_tts_config_loading()
        test_tts_initialization()
        test_flet_chat_window_tts_integration()

        print("=" * 50)
        print("All tests passed! ✅")

    except Exception as e:
        print(f"Tests failed: {e}")
        sys.exit(1)