# Auto-Save Backup System

This directory contains scripts for automatically backing up your code every 30 minutes.

## Files

- `auto_saver.py` - Main Python script that monitors and commits changes
- `start_auto_saver.bat` - Windows batch file to launch the auto-saver
- `auto_saver.log` - Log file (created automatically when script runs)

## Usage

1. **Start the auto-saver:**
   ```cmd
   cd D:\code\py\aiAt
   .scripts\start_auto_saver.bat
   ```

2. **Monitor progress:**
   Check `.scripts\auto_saver.log` for status updates

3. **Stop the auto-saver:**
   Close the Python process from Task Manager, or restart your computer

## Features

- Automatically detects uncommitted changes
- Creates timestamped git commits every 30 minutes
- Logs all activity to a log file
- Handles errors gracefully and continues running
- Works with your existing git repository

## Requirements

- Git installed and in PATH
- Python 3.x installed and in PATH
- Initialized git repository (your project already has this)

## Safety Notes

- Only commits changes that are already staged or modified files
- Does not push to remote (you can uncomment the push line in the Python script if desired)
- Creates local backup commits that you can reset/undo if needed