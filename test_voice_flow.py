#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音流程测试 - 模拟完整的语音交互流程
"""

import sys
import json
import time

print("=" * 60)
print("语音交互流程测试")
print("=" * 60)

# 导入必要模块
print("\n[1/6] 导入模块...")
try:
    from src.voice.voice_orchestrator import VoiceOrchestrator
    from src.model.mock_model import MockModel
    from src.config.config_manager import ConfigManager
    print("✅ 模块导入成功")
except Exception as e:
    print(f"❌ 模块导入失败: {e}")
    sys.exit(1)

# 加载配置
print("\n[2/6] 加载配置...")
try:
    config_manager = ConfigManager()
    config = config_manager.config
    voice_config = config.get('voice', {})
    print(f"✅ 配置加载成功")
    print(f"   - 语音启用: {voice_config.get('enabled', False)}")
    print(f"   - 模式: {voice_config.get('mode', 'silent')}")
    print(f"   - 自动播报: {voice_config.get('auto_tts_enabled', False)}")
    print(f"   - 唤醒确认: {voice_config.get('wake_confirmation_enabled', False)}")
except Exception as e:
    print(f"❌ 配置加载失败: {e}")
    sys.exit(1)

# 创建 AI 模型
print("\n[3/6] 创建 AI 模型...")
try:
    model = MockModel()
    print("✅ Mock 模型创建成功")
except Exception as e:
    print(f"❌ 模型创建失败: {e}")
    sys.exit(1)

# 创建 UI 回调
print("\n[4/6] 创建 UI 回调...")
ui_messages = []
def ui_callback(role, message):
    timestamp = time.strftime("%H:%M:%S")
    print(f"   [{timestamp}] [{role}] {message}")
    ui_messages.append({"role": role, "message": message})

print("✅ UI 回调创建成功")

# 创建语音协调器
print("\n[5/6] 创建语音协调器...")
try:
    orchestrator = VoiceOrchestrator(
        model=model,
        config=config,
        ui_callback=ui_callback
    )
    print("✅ 语音协调器创建成功")
except Exception as e:
    print(f"❌ 语音协调器创建失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试 TTS 直接播报
print("\n[6/6] 测试 TTS 直接播报...")
print("-" * 40)
print("正在播放测试语音...")
print("（请仔细聆听...）")

try:
    # 直接调用 TTS 播报
    orchestrator.speak("语音合成测试开始", blocking=True)
    time.sleep(0.5)
    orchestrator.speak("这是第二句测试", blocking=True)
    time.sleep(0.5)
    orchestrator.speak("如果听到这三句话，说明语音播报功能正常", blocking=True)

    print("✅ TTS 播报完成")
except Exception as e:
    print(f"❌ TTS 播报失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试总结")
print("=" * 60)

if ui_messages:
    print(f"\nUI 消息数量: {len(ui_messages)}")
    for msg in ui_messages:
        print(f"  - [{msg['role']}] {msg['message']}")
else:
    print("\n没有 UI 消息（这是正常的，因为我们只测试了 TTS）")

print("\n下一步建议:")
print("1. 如果听到测试语音，说明 TTS 功能正常")
print("2. 在应用中，需要先说唤醒词'小助手'才会触发语音播报")
print("3. 或者使用 companion 模式进行持续监听")
print("\n要修改为 companion 模式，编辑 src/config/settings.json:")
print('  "voice": { "mode": "companion" }')
print("=" * 60)

# 清理
print("\n清理资源...")
orchestrator.cleanup()
print("完成")
