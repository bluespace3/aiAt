#!/usr/bin/env python3
"""
Test script for auto-saver functionality
"""

import subprocess
from pathlib import Path

PROJECT_DIR = Path(r"D:\code\py\aiAt")

def test_git_available():
    """Test if git is available"""
    result = subprocess.run(["git", "--version"], cwd=PROJECT_DIR, capture_output=True, text=True)
    if result.returncode == 0:
        print("✓ Git is available")
        return True
    else:
        print("✗ Git not available")
        return False

def test_in_git_repo():
    """Test if we're in a git repository"""
    result = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=PROJECT_DIR, capture_output=True, text=True)
    if result.returncode == 0:
        print("✓ In git repository")
        return True
    else:
        print("✗ Not in git repository")
        return False

def test_script_syntax():
    """Test if the main script has valid syntax"""
    try:
        # Just compile the file to check syntax
        with open(PROJECT_DIR / ".scripts" / "auto_saver.py", "r", encoding="utf-8") as f:
            source = f.read()
        compile(source, ".scripts/auto_saver.py", "exec")
        print("✓ Auto-saver script has valid syntax")
        return True
    except SyntaxError as e:
        print(f"✗ Auto-saver script has syntax error: {e}")
        return False
    except Exception as e:
        print(f"✗ Auto-saver script read failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing auto-saver setup...")
    print()

    tests = [
        test_git_available,
        test_in_git_repo,
        test_script_syntax
    ]

    results = []
    for test in tests:
        results.append(test())

    print()
    if all(results):
        print("✅ All tests passed! Auto-saver is ready to use.")
        print("\nTo start the auto-saver:")
        print("1. Run: .scripts\\start_auto_saver.bat")
        print("2. Or set up Task Scheduler as described in TASK_SCHEDULER_SETUP.md")
    else:
        print("❌ Some tests failed. Please check the errors above.")