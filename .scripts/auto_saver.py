#!/usr/bin/env python3
"""
Auto-save script for AI Pet project
Automatically commits code changes every 30 minutes
"""

import time
import subprocess
import os
import sys
from datetime import datetime
from pathlib import Path

# Configuration
PROJECT_DIR = Path(r"D:\code\py\aiAt")
INTERVAL_MINUTES = 30
LOG_FILE = PROJECT_DIR / ".scripts" / "auto_saver.log"

def log_message(message):
    """Log message to file and console"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {message}"
    print(log_entry)

    # Write to log file
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")
    except Exception as e:
        print(f"Failed to write to log file: {e}")

def run_git_command(cmd, cwd=None):
    """Run git command and return result"""
    if cwd is None:
        cwd = PROJECT_DIR

    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        log_message("Git command timed out")
        return "", "timeout", -1
    except Exception as e:
        log_message(f"Git command failed: {e}")
        return "", str(e), -1

def has_changes():
    """Check if there are uncommitted changes"""
    stdout, stderr, returncode = run_git_command("git status --porcelain")
    if returncode != 0:
        log_message(f"Failed to check git status: {stderr}")
        return False
    return bool(stdout.strip())

def auto_save():
    """Main auto-save loop"""
    log_message("Auto-saver started")
    log_message(f"Project directory: {PROJECT_DIR}")
    log_message(f"Backup interval: {INTERVAL_MINUTES} minutes")

    while True:
        try:
            time.sleep(INTERVAL_MINUTES * 60)

            if not PROJECT_DIR.exists():
                log_message("Project directory not found, stopping auto-saver")
                break

            if has_changes():
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                log_message("Changes detected, creating auto-save commit...")

                # Add all changes
                stdout, stderr, returncode = run_git_command("git add -A")
                if returncode != 0:
                    log_message(f"Failed to add changes: {stderr}")
                    continue

                # Create commit
                commit_msg = f"Auto-save: {timestamp}"
                stdout, stderr, returncode = run_git_command(f'git commit -m "{commit_msg}"')
                if returncode != 0:
                    log_message(f"Failed to create commit: {stderr}")
                    continue

                log_message(f"Auto-save completed successfully")
            else:
                log_message("No changes detected, skipping auto-save")

        except KeyboardInterrupt:
            log_message("Auto-saver stopped by user")
            break
        except Exception as e:
            log_message(f"Unexpected error in auto-saver: {e}")
            # Continue running despite errors

if __name__ == "__main__":
    # Check if git is available
    stdout, stderr, returncode = run_git_command("git --version", cwd=Path.cwd())
    if returncode != 0:
        log_message("Git not found. Please install Git and add it to PATH.")
        sys.exit(1)

    # Check if we're in a git repository
    stdout, stderr, returncode = run_git_command("git rev-parse --git-dir")
    if returncode != 0:
        log_message("Not in a git repository. Please initialize git first.")
        sys.exit(1)

    auto_save()