#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for TTS configuration updates
"""

import sys
from pathlib import Path
import json

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_tts_config_updates():
    """Test TTS configuration updates"""
    from src.config.config_manager import ConfigManager
    from src.ui.flet_chat_window import FletChatWindow

    # Create config manager
    config_manager = ConfigManager()

    # Test current config
    original_rate = config_manager.get("voice.rate", 250)
    original_volume = config_manager.get("voice.volume", 0.8)
    original_auto_tts = config_manager.get("voice.auto_tts_enabled", True)

    print(f"Original config: rate={original_rate}, volume={original_volume}, auto_tts={original_auto_tts}")

    # Update config
    config_manager.set("voice.rate", 150)
    config_manager.set("voice.volume", 0.5)
    config_manager.set("voice.auto_tts_enabled", False)

    # Verify updates
    new_rate = config_manager.get("voice.rate")
    new_volume = config_manager.get("voice.volume")
    new_auto_tts = config_manager.get("voice.auto_tts_enabled")

    print(f"Updated config: rate={new_rate}, volume={new_volume}, auto_tts={new_auto_tts}")

    assert new_rate == 150, f"Expected rate 150, got {new_rate}"
    assert new_volume == 0.5, f"Expected volume 0.5, got {new_volume}"
    assert new_auto_tts == False, f"Expected auto_tts False, got {new_auto_tts}"

    # Test FletChatWindow with updated config
    chat_window = FletChatWindow()
    chat_window._init_tts()

    # Should not initialize TTS since auto_tts_enabled is False
    assert chat_window.tts is None, "TTS should not be initialized when auto_tts_enabled is False"

    print("✓ TTS configuration updates test passed")

    # Restore original config
    config_manager.set("voice.rate", original_rate)
    config_manager.set("voice.volume", original_volume)
    config_manager.set("voice.auto_tts_enabled", original_auto_tts)

if __name__ == "__main__":
    print("Testing TTS Configuration Updates...")
    print("=" * 50)

    try:
        test_tts_config_updates()

        print("=" * 50)
        print("Configuration updates test passed! ✅")

    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)