#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug script for settings window issue
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def debug_settings_window():
    """Debug settings window creation"""
    import tkinter as tk

    # Create root window
    root = tk.Tk()
    root.withdraw()  # Hide main window

    try:
        print("Attempting to create SettingsWindow...")
        from src.ui.settings import SettingsWindow

        # Try to create settings window
        settings_window = SettingsWindow(root)
        print("SettingsWindow created successfully!")

        # Try to show it
        settings_window.show()
        print("SettingsWindow shown!")

        # Keep the window open for testing
        print("Keeping window open for 5 seconds...")
        root.after(5000, root.quit)
        root.mainloop()

    except Exception as e:
        print(f"Error creating SettingsWindow: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            root.destroy()
        except:
            pass

if __name__ == "__main__":
    debug_settings_window()