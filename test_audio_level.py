#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检测麦克风音频级别
"""

import pyaudio
import wave
import time
import os

print("=" * 60)
print("麦克风音频级别检测")
print("=" * 60)

# 配置
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
RECORD_SECONDS = 3

# 初始化 PyAudio
p = pyaudio.PyAudio()

# 列出输入设备
print("\n可用的麦克风设备:")
input_devices = []
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    if info['maxInputChannels'] > 0:
        input_devices.append(i)
        print(f"  [{i}] {info['name']}")

if not input_devices:
    print("❌ 没有找到输入设备")
    p.terminate()
    exit(1)

# 使用第一个输入设备
device_index = input_devices[0]
print(f"\n使用设备: [{device_index}]")

# 打开音频流
stream = p.open(format=FORMAT,
                channels=CHANNELS,
                rate=RATE,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=CHUNK)

print("\n正在检测麦克风音频级别...")
print("请对着麦克风说话（3 秒）...")
print("-" * 40)

frames = []
max_amplitude = 0

# 录制音频并检测最大振幅
for i in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
    data = stream.read(CHUNK)
    frames.append(data)

    # 计算当前振幅
    audio_data = wave.struct.unpack('%dh' % (len(data) / 2), data)
    current_max = max(abs(x) for x in audio_data)
    max_amplitude = max(max_amplitude, current_max)

    # 显示实时音量条
    if i % 10 == 0:  # 每10帧显示一次
        bar_length = int(current_max / 100)
        bar = '█' * bar_length
        print(f"[{i//10:2d}] {bar} ({current_max})")

stream.stop_stream()
stream.close()
p.terminate()

print("\n" + "=" * 40)
print(f"最大振幅: {max_amplitude}")
print("=" * 40)

# 分析结果
print("\n分析结果:")
if max_amplitude < 500:
    print("⚠️ 音频级别非常低")
    print("建议:")
    print("  1. 检查麦克风是否已连接")
    print("  2. 提高 Windows 麦克风音量")
    print("  3. 离麦克风更近一些说话")
    print("  4. 检查麦克风是否静音")
    recommended_threshold = 100
elif max_amplitude < 1000:
    print("⚠️ 音频级别较低")
    recommended_threshold = 200
elif max_amplitude < 3000:
    print("✅ 音频级别正常")
    recommended_threshold = 500
elif max_amplitude < 10000:
    print("✅ 音频级别良好")
    recommended_threshold = 1000
else:
    print("⚠️ 音频级别很高")
    recommended_threshold = 2000

print(f"\n建议的能量阈值: {recommended_threshold}")
print("\n请更新 src/config/settings.json:")
print(f'  "energy_threshold": {recommended_threshold}')
