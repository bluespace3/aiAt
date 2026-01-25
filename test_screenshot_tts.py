#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test TTS for screenshot analysis results
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_screenshot_tts():
    """Test TTS for screenshot analysis results"""
    from src.ui.flet_chat_window import FletChatWindow

    # Create chat window instance
    chat_window = FletChatWindow()

    # Initialize TTS
    chat_window._init_tts()

    # Test that _on_image_analysis_result calls _speak_response
    test_result = "图片中包含一只猫和一个红色的球"

    # Mock _add_message_to_ui
    messages_added = []
    def mock_add_message(message_type, content):
        messages_added.append((message_type, content))
    chat_window._add_message_to_ui = mock_add_message

    # Mock _speak_response
    tts_called = []
    def mock_speak_response(content):
        tts_called.append(content)
    chat_window._speak_response = mock_speak_response

    # Mock _safe_run_thread to call the function directly and return True
    def mock_safe_run_thread(func, *args):
        func(*args)
        return True
    original_safe_run_thread = chat_window._safe_run_thread
    chat_window._safe_run_thread = mock_safe_run_thread

    # Call the method
    chat_window._on_image_analysis_result(test_result)

    # Verify results
    assert len(messages_added) == 1, f"Expected 1 message, got {len(messages_added)}"
    assert messages_added[0][0] == "assistant", f"Expected assistant message, got {messages_added[0][0]}"
    assert messages_added[0][1] == test_result, f"Expected test result, got {messages_added[0][1]}"

    assert len(tts_called) == 1, f"Expected 1 TTS call, got {len(tts_called)}"
    assert tts_called[0] == test_result, f"Expected test result in TTS, got {tts_called[0]}"

    print("✓ Screenshot TTS test passed!")

    # Restore original methods
    chat_window._safe_run_thread = original_safe_run_thread

if __name__ == "__main__":
    print("Testing Screenshot TTS...")
    print("=" * 40)

    try:
        test_screenshot_tts()
        print("=" * 40)
        print("Screenshot TTS test completed! ✅")
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)