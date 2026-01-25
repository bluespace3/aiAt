#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for TTS message handling in FletChatWindow
"""

import sys
from pathlib import Path
import threading
import time

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_message_tts_handling():
    """Test TTS handling for different message types"""
    from src.ui.flet_chat_window import FletChatWindow

    # Create window instance
    chat_window = FletChatWindow()

    # Initialize TTS (this would normally happen in build())
    chat_window._init_tts()

    # Test cases
    test_cases = [
        ("assistant", "Hello, how can I help you today?", True),
        ("user", "I need help with something", False),
        ("system", "System message", False),
        ("error", "An error occurred", False),
        ("stream_end", "This is the final response after streaming", True),
    ]

    print("Testing TTS message handling...")

    for msg_type, content, should_speak in test_cases:
        print(f"Testing {msg_type}: '{content[:30]}...' -> should_speak: {should_speak}")

        # Call the message handler
        chat_window._on_message_received(msg_type, content)

        # Small delay to allow TTS thread to start
        time.sleep(0.1)

    # Clean up
    if chat_window.tts:
        chat_window.tts.stop()

    print("✓ Message TTS handling test completed")

if __name__ == "__main__":
    print("Testing TTS Message Handling...")
    print("=" * 50)

    try:
        test_message_tts_handling()

        print("=" * 50)
        print("Message handling test completed! ✅")

    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)