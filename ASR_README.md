# ASR语音识别功能说明

## ✅ 已完成的改进

### 1. 修复Vosk离线识别
- ✅ 修正模型路径：`vosk-model-small-cn-0.22`
- ✅ 实现分块处理音频数据（chunk_size=4000）
- ✅ 使用 `AcceptWaveform` + `FinalResult` 获取完整结果
- ✅ 添加模型可用性检查，避免重复加载失败

### 2. 优化设备列表显示
- ✅ 自动识别输入设备（麦克风）和输出设备（扬声器）
- ✅ 用图标标记设备类型：
  - ✅ 真正的麦克风设备
  - 📡 系统音频路由
  - 🔊 扬声器设备
  - ⚪ 其他设备

### 3. 改进日志输出
- ✅ 清晰显示使用的识别引擎：
  - `[Vosk离线] 识别结果: xxx`
  - `[Google在线] 识别结果: xxx`
- ✅ 添加详细的调试信息

### 4. 提供测试工具
- ✅ `test_asr_standalone.py` - 完整的ASR测试脚本
- ✅ `test_asr_diagnose.py` - 麦克风诊断工具
- ✅ `test_vosk_only.py` - Vosk离线识别专用测试

## 🎤 使用方式

### 在主应用中使用

主应用已自动集成ASR功能，配置文件位置：`src/config/settings.json`

```json
{
  "voice": {
    "enabled": true,
    "mode": "silent",
    "asr": {
      "language": "zh-CN",
      "energy_threshold": 300,
      "device_index": null
    }
  }
}
```

### 独立测试

```bash
# 快速测试（使用默认配置）
python test_asr_standalone.py --quick

# 指定设备测试
python test_asr_standalone.py --device 1

# 调整能量阈值测试
python test_asr_standalone.py --energy-threshold 100

# 交互式测试
python test_asr_standalone.py

# 诊断麦克风问题
python test_asr_diagnose.py

# 测试Vosk离线识别
python test_vosk_only.py
```

## 🔧 配置参数说明

### 能量阈值 (energy_threshold)
控制麦克风灵敏度，值越低越敏感：

| 阈值 | 适用环境 | 说明 |
|------|---------|------|
| 50-100 | 安静环境（图书馆） | 高灵敏度，容易误触发 |
| **300** | **普通环境（推荐）** | **平衡灵敏度与准确性** |
| 500-800 | 嘈杂环境（办公室） | 低灵敏度，需要大声说话 |
| 1000+ | 很吵环境（街道） | 很低灵敏度，避免噪音触发 |

### 识别引擎优先级
- **Vosk离线**：优先使用，无需网络
- **Google在线**：Vosk失败时回退（需要网络）

### 麦克风设备
- 运行 `python test_asr_standalone.py --list-devices` 查看所有设备
- 选择标注 ✅ 的输入设备

## 📊 识别技巧

### ✅ 推荐做法
1. **清晰发音**：一字一顿地说
2. **短句优先**：使用简单短语
3. **安静环境**：减少背景噪音
4. **适中音量**：正常说话音量

### 🎯 测试短语
- "你好"
- "测试"
- "语音识别"
- "今天天气"

### ❌ 避免问题
- 不要说话太快
- 不要含糊不清
- 不要在嘈杂环境使用
- 不要离麦克风太远

## 🛠️ 故障排除

### 问题1：识别不到语音
**解决方案**：
1. 检查麦克风是否开启
2. 调整能量阈值（降低以提高灵敏度）
3. 运行诊断：`python test_asr_diagnose.py`

### 问题2：误触发（识别到不存在的话）
**解决方案**：
1. 提高能量阈值（降低灵敏度）
2. 在更安静的环境使用
3. 运行麦克风校准

### 问题3：识别准确率低
**解决方案**：
1. 清晰缓慢地说话
2. 使用短句而非长句
3. 靠近麦克风
4. 确保使用中文模型（该模型只支持中文）

### 问题4：Vosk模型不可用
**解决方案**：
1. 确认模型文件夹存在：`models/vosk-model-small-cn-0.22`
2. 检查必要的文件：`am/`, `graph/`, `conf/`
3. 如需下载模型：https://alphacephei.com/vosk/models

## 📝 测试结果

根据测试，Vosk离线识别在以下条件下效果最佳：
- ✅ 能量阈值：300
- ✅ 说话方式：清晰缓慢
- ✅ 环境噪音：低到中等
- ✅ 识别内容：简单短句

## 🔗 相关文件

- `src/voice/asr.py` - ASR核心实现
- `src/voice/voice_manager.py` - 语音管理器
- `src/config/defaults.py` - 配置常量
- `test_asr_standalone.py` - 独立测试脚本
- `test_asr_diagnose.py` - 诊断工具
- `test_vosk_only.py` - Vosk专用测试

## 📅 更新日志

**2026-01-25**
- ✅ 修复Vosk模型路径错误
- ✅ 实现分块处理音频数据
- ✅ 优化设备列表显示
- ✅ 改进日志输出
- ✅ 创建测试工具集
