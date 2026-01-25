#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
独立的语音识别(ASR)测试脚本

用于测试项目的语音识别功能，不改动主流程代码。
可以测试麦克风设备、识别引擎、参数配置等。

使用方法:
    python test_asr_standalone.py

功能:
    1. 列出所有可用的麦克风设备
    2. 测试基本的语音识别功能
    3. 支持中英文识别
    4. 支持调整能量阈值
    5. 支持选择麦克风设备
"""

import sys
import time
import logging
from typing import Optional

# 添加src目录到路径
sys.path.insert(0, 'src')

from src.voice.asr import ASR
from src.config.defaults import VoiceDefaults

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def list_microphone_devices():
    """列出所有可用的麦克风设备"""
    import speech_recognition as sr

    print("\n" + "="*60)
    print("🎤 可用的音频设备列表")
    print("="*60)

    try:
        # 获取所有设备名称
        device_names = sr.Microphone.list_microphone_names()

        # 尝试识别哪些是真正的麦克风（输入设备）
        mic_devices = []
        print("\n【输入设备 - 推荐】")
        for idx, name in enumerate(device_names):
            name_lower = name.lower()
            # 过滤出真正的麦克风设备
            if any(keyword in name_lower for keyword in ['麦克风', 'microphone', 'mic']):
                print(f"  ✅ [{idx}] {name}")
                mic_devices.append((idx, name))
            elif any(keyword in name_lower for keyword in ['声音映射器', '主声音捕获', '声音捕获驱动程序']):
                # 系统音频路由，通常也是输入
                print(f"  📡 [{idx}] {name}")
                mic_devices.append((idx, name))

        print(f"\n【其他设备】")
        for idx, name in enumerate(device_names):
            name_lower = name.lower()
            # 跳过已显示的输入设备
            if idx in [dev[0] for dev in mic_devices]:
                continue
            # 输出设备
            if any(keyword in name_lower for keyword in ['扬声器', 'speaker', 'headphone', '耳机']):
                print(f"  🔊 [{idx}] {name} (输出设备)")
            else:
                print(f"  ⚪ [{idx}] {name}")

        print(f"\n💡 建议使用标注 ✅ 或 📡 的输入设备")
        print(f"   共找到 {len(mic_devices)} 个麦克风设备")
        print("="*60 + "\n")

        return device_names
    except Exception as e:
        logger.error(f"获取麦克风列表失败: {e}")
        return []


def test_microphone_calibration(device_index: Optional[int] = None):
    """测试麦克风环境校准"""
    import speech_recognition as sr

    print("\n" + "="*60)
    print("🔧 麦克风环境校准")
    print("="*60)
    print("正在校准麦克风，请保持安静...")

    try:
        r = sr.Recognizer()
        if device_index is not None:
            mic = sr.Microphone(device_index=device_index)
        else:
            mic = sr.Microphone()

        with mic as source:
            r.adjust_for_ambient_noise(source, duration=1)
            energy_threshold = r.energy_threshold

        print(f"✅ 校准完成！")
        print(f"   推荐能量阈值: {energy_threshold}")
        print(f"   当前能量阈值: {VoiceDefaults.DEFAULT_ENERGY_THRESHOLD}")
        print("="*60 + "\n")

        return energy_threshold

    except Exception as e:
        logger.error(f"麦克风校准失败: {e}")
        return None


def test_asr_basic(device_index: Optional[int] = None,
                  language: str = "zh-CN",
                  energy_threshold: int = None):
    """
    测试基本语音识别功能

    Args:
        device_index: 麦克风设备索引，None表示使用默认设备
        language: 识别语言 (zh-CN, en-US)
        energy_threshold: 能量阈值
    """
    print("\n" + "="*60)
    print("🎯 开始测试语音识别功能")
    print("="*60)
    print(f"配置参数:")
    print(f"  - 麦克风设备: {device_index if device_index is not None else '默认'}")
    print(f"  - 识别语言: {language}")
    print(f"  - 能量阈值: {energy_threshold or VoiceDefaults.DEFAULT_ENERGY_THRESHOLD}")
    print(f"  - 超时时间: {VoiceDefaults.LISTEN_TIMEOUT}秒")
    print(f"  - 短语时限: {VoiceDefaults.PHRASE_TIME_LIMIT}秒")
    print("\n提示: 请开始说话...")
    print("按 Ctrl+C 停止测试")
    print("="*60 + "\n")

    try:
        # 创建ASR实例
        asr = ASR(
            language=language,
            energy_threshold=energy_threshold or VoiceDefaults.DEFAULT_ENERGY_THRESHOLD,
            device_index=device_index
        )

        # 识别回调函数
        def on_text_recognized(text: str):
            print(f"\n✨ 识别结果: {text}")
            print("-" * 60)
            print("继续说话，或按 Ctrl+C 停止测试...")

        # 启动监听
        asr.start_listening(callback=on_text_recognized)

        # 保持运行
        try:
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\n⏹️  停止语音识别...")
            asr.stop_listening()
            print("✅ 测试结束")

    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)


def test_asr_with_queue(device_index: Optional[int] = None,
                        language: str = "zh-CN",
                        energy_threshold: int = None):
    """
    测试使用队列获取识别结果

    Args:
        device_index: 麦克风设备索引
        language: 识别语言
        energy_threshold: 能量阈值
    """
    print("\n" + "="*60)
    print("🎯 开始测试语音识别功能（队列模式）")
    print("="*60)
    print(f"配置参数:")
    print(f"  - 麦克风设备: {device_index if device_index is not None else '默认'}")
    print(f"  - 识别语言: {language}")
    print(f"  - 能量阈值: {energy_threshold or VoiceDefaults.DEFAULT_ENERGY_THRESHOLD}")
    print("\n提示: 请开始说话...")
    print("按 Ctrl+C 停止测试")
    print("="*60 + "\n")

    try:
        # 创建ASR实例（不使用回调）
        asr = ASR(
            language=language,
            energy_threshold=energy_threshold or VoiceDefaults.DEFAULT_ENERGY_THRESHOLD,
            device_index=device_index
        )

        # 启动监听（不指定回调）
        asr.start_listening()

        # 从队列获取结果
        try:
            while True:
                text = asr.get_next_text(timeout=1.0)
                if text:
                    print(f"\n✨ 识别结果: {text}")
                    print("-" * 60)
                    print("继续说话，或按 Ctrl+C 停止测试...")

        except KeyboardInterrupt:
            print("\n\n⏹️  停止语音识别...")
            asr.stop_listening()
            print("✅ 测试结束")

    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)


def interactive_test():
    """交互式测试模式"""
    print("\n" + "="*60)
    print("🎤 语音识别交互式测试工具")
    print("="*60 + "\n")

    # 1. 列出麦克风设备
    mic_list = list_microphone_devices()

    # 2. 获取用户选择
    print("请选择麦克风设备（直接回车使用默认设备）:")
    device_input = input("设备编号 > ").strip()

    device_index = None
    if device_input.isdigit():
        device_index = int(device_input)
        if device_index < 0 or device_index >= len(mic_list):
            print(f"⚠️  无效的设备编号，使用默认设备")
            device_index = None

    # 3. 选择语言
    print("\n请选择识别语言:")
    print("  [1] 中文 (zh-CN)")
    print("  [2] 英文 (en-US)")
    lang_input = input("语言选择 > ").strip()

    language = "zh-CN"
    if lang_input == "2":
        language = "en-US"

    # 4. 是否校准麦克风
    print("\n是否进行麦克风环境校准？(y/n)")
    calibrate_input = input("校准 > ").strip().lower()

    energy_threshold = 45
    if calibrate_input == 'y':
        energy_threshold = test_microphone_calibration(device_index)

    # 5. 选择测试模式
    print("\n请选择测试模式:")
    print("  [1] 回调模式（推荐）")
    print("  [2] 队列模式")
    mode_input = input("模式选择 > ").strip()

    print("\n开始测试...")

    if mode_input == "2":
        test_asr_with_queue(device_index, language, energy_threshold)
    else:
        test_asr_basic(device_index, language, energy_threshold)


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(
        description="语音识别(ASR)独立测试工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 交互式测试
  python test_asr_standalone.py

  # 快速测试（使用默认设备）
  python test_asr_standalone.py --quick

  # 列出麦克风设备
  python test_asr_standalone.py --list-devices

  # 麦克风校准
  python test_asr_standalone.py --calibrate

  # 使用指定设备测试
  python test_asr_standalone.py --device 1 --language zh-CN

  # 使用指定能量阈值测试
  python test_asr_standalone.py --energy-threshold 500
        """
    )

    parser.add_argument("--list-devices", action="store_true",
                       help="列出所有可用的麦克风设备")
    parser.add_argument("--calibrate", action="store_true",
                       help="麦克风环境校准")
    parser.add_argument("--quick", action="store_true",
                       help="快速测试模式（使用默认配置）")
    parser.add_argument("--device", type=int, metavar="INDEX",
                       help="指定麦克风设备索引")
    parser.add_argument("--language", type=str, default="zh-CN",
                       choices=["zh-CN", "en-US"],
                       help="识别语言 (默认: zh-CN)")
    parser.add_argument("--energy-threshold", type=int, metavar="THRESHOLD",
                       help="能量阈值 (默认: 300)")
    parser.add_argument("--queue-mode", action="store_true",
                       help="使用队列模式而非回调模式")

    args = parser.parse_args()

    try:
        if args.list_devices:
            list_microphone_devices()

        elif args.calibrate:
            test_microphone_calibration(args.device)

        elif args.quick:
            print("快速测试模式（使用默认配置）\n")
            if args.queue_mode:
                test_asr_with_queue(args.device, args.language, args.energy_threshold)
            else:
                test_asr_basic(args.device, args.language, args.energy_threshold)

        else:
            # 交互式模式
            if len(sys.argv) == 1:
                interactive_test()
            else:
                parser.print_help()

    except KeyboardInterrupt:
        print("\n\n⏹️  测试已中断")
        sys.exit(0)
    except Exception as e:
        logger.error(f"发生错误: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
