#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code 完成通知脚本
在 Stop hook 时发出通知声音和桌面通知
"""

import sys
import os
import platform

def play_notification_sound():
    """播放通知声音"""
    system = platform.system()

    if system == "Windows":
        try:
            import winsound
            # 播放系统默认通知声音
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except ImportError:
            # 如果 winsound 不可用，尝试其他方法
            try:
                import subprocess
                subprocess.run(["powershell", "-c", "[System.Media.SystemSounds]::Beep.Play()"],
                             capture_output=True, timeout=2)
            except:
                pass
    elif system == "Darwin":  # macOS
        try:
            import subprocess
            subprocess.run(["afplay", "/System/Library/Sounds/Ping.aiff"],
                         capture_output=True, timeout=2)
        except:
            pass
    else:  # Linux
        try:
            import subprocess
            subprocess.run(["paplay", "/usr/share/sounds/freedesktop/stereo/complete.oga"],
                         capture_output=True, timeout=2)
        except:
            # 备用：终端响铃
            print("\a", end="")

def show_desktop_notification(title, message):
    """显示桌面通知"""
    system = platform.system()

    if system == "Windows":
        try:
            import subprocess
            # 使用 PowerShell 发送 Windows 10/11 通知
            ps_script = f'''
            [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
            [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null

            $toastXml = @"
            <toast>
                <visual>
                    <binding template="ToastGeneric">
                        <text>{title}</text>
                        <text>{message}</text>
                    </binding>
                </visual>
            </toast>
            "@

            $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
            $xml.LoadXml($toastXml)
            $toast = New-Object Windows.UI.Notifications.ToastNotification $xml
            [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("Python").Show($toast)
            '''
            subprocess.run(["powershell", "-Command", ps_script],
                         capture_output=True, timeout=5)
        except:
            pass
    elif system == "Darwin":  # macOS
        try:
            import subprocess
            subprocess.run(["osascript", "-e", f'display notification "{message}" with title "{title}"'],
                         capture_output=True, timeout=2)
        except:
            pass
    else:  # Linux
        try:
            import subprocess
            subprocess.run(["notify-send", title, message],
                         capture_output=True, timeout=2)
        except:
            pass

def main():
    """主函数"""
    title = "Claude Code"
    message = "任务已完成！"

    # 播放通知声音
    play_notification_sound()

    # 显示桌面通知（可选）
    # show_desktop_notification(title, message)

    print(f"{title}: {message}")

if __name__ == "__main__":
    main()