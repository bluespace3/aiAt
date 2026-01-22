# 常驻桌面AI宠物

一个常驻桌面的AI宠物应用，具备语音交互（听、说）、屏幕内容识别（读）能力，支持陪伴模式和静音模式。

## 功能特性

- **语音交互**: 支持语音指令识别（ASR）和语音反馈（TTS）
- **屏幕感知**: 实时屏幕内容识别与分析（OCR + 规则引擎）
- **双模式控制**:
  - **陪伴模式**: 主动监控用户活动并提供智能反馈
  - **静音模式**: 被动触发，通过唤醒词或鼠标操作激活
- **本地化处理**: 所有数据在本地处理，不上传用户数据
- **隐私安全**: 敏感信息过滤，权限控制
- **可扩展架构**: 模块化设计，易于扩展和维护

## 技术栈

- **主语言**: Python 3.8+
- **语音处理**: SpeechRecognition + Vosk（离线模型）、pyttsx3
- **屏幕识别**: Pytesseract + PIL.ImageGrab
- **桌面交互**: Tkinter（透明窗口、动画效果）
- **事件监听**: pynput（跨平台）
- **系统工具**: psutil（性能监控）

## 安装

### 环境要求

- Python 3.8+
- Windows 10+ / macOS 10.15+ / Linux
- 麦克风（用于语音交互）
- Tesseract OCR引擎

### 安装步骤

1. **克隆项目**
   ```bash
   git clone https://github.com/your-username/desktop-ai-pet.git
   cd desktop-ai-pet
   ```

2. **安装Python依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **安装Tesseract OCR**
   - **Windows**: 下载并安装 [Tesseract for Windows](https://github.com/UB-Mannheim/tesseract/wiki)
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr`

4. **（可选）安装Vosk离线语音模型**
   ```bash
   # 下载中文模型
   mkdir -p models
   wget https://alphacephei.com/vosk/models/vosk-model-small-zh-cn-0.22.zip
   unzip vosk-model-small-zh-cn-0.22.zip -d models/
   mv models/vosk-model-small-zh-cn-0.22 models/vosk-model-small-zh-cn-0.22
   ```

## 使用

### 启动应用

```bash
cd src
python main.py
```

### 模式切换

- **默认模式**: 静音模式（需要唤醒词激活）
- **切换到陪伴模式**: 在设置中更改默认模式，或点击UI中的"切换到陪伴模式"按钮

### 唤醒词

默认唤醒词包括：
- "小助手"
- "你好"
- "hello"

可以在设置中自定义唤醒词。

### 快捷操作

- **双击AI宠物**: 切换模式
- **右键AI宠物**: 显示上下文菜单
- **系统托盘图标**: 右键显示菜单，支持显示/隐藏窗口

## 配置

配置文件位于 `src/config/settings.json`，支持以下配置项：

### 语音配置
```json
"voice": {
  "enabled": true,
  "rate": 150,
  "volume": 0.8,
  "voice_id": 0,
  "language": "zh-CN",
  "energy_threshold": 300
}
```

### 屏幕配置
```json
"screen": {
  "ocr_enabled": true,
  "auto_analyze": true,
  "analysis_interval": 2.0,
  "language": "chi_sim+eng"
}
```

### 模式配置
```json
"mode": {
  "default_mode": "silent",
  "companion_sensitivity": "medium",
  "wake_words": ["小助手", "你好", "hello"]
}
```

### 安全配置
```json
"security": {
  "local_processing_only": true,
  "data_filter": {
    "enabled": true,
    "filter_password": true,
    "filter_email": true,
    "filter_phone": true
  }
}
```

## 目录结构

```
desktop-ai-pet/
├── src/
│   ├── main.py                # 主程序入口
│   ├── voice/                 # 语音交互模块
│   ├── screen/                # 屏幕感知模块
│   ├── modes/                 # 双模式控制模块
│   ├── model/                 # 大模型接口（可插拔）
│   ├── ui/                    # 桌面交互界面
│   ├── security/              # 安全与隐私模块
│   ├── utils/                 # 工具函数
│   └── config/                # 配置文件
├── requirements.txt          # Python依赖
├── README.md                 # 项目文档
└── LICENSE                   # 许可证文件
```

## 调试阶段说明

当前版本为调试阶段，具有以下特点：

1. **大模型接口**: 使用MockModel返回固定响应，不实际调用大模型
2. **可插拔设计**: 预留Ollama等大模型集成接口，后续可无缝切换
3. **本地处理**: 所有功能都在本地运行，无需网络连接（除可选的在线语音识别）

## 后续扩展

- **大模型集成**: 接入Ollama等本地大模型
- **多语言支持**: 扩展到更多语言的语音识别和合成
- **情感识别**: 集成情感分析，提供更智能的交互体验
- **3D宠物形象**: 使用现代3D引擎实现更生动的AI宠物形象
- **插件系统**: 支持第三方开发者创建功能插件

## 性能要求

- **延迟**: ≤500ms
- **CPU占用**: <10%
- **内存占用**: <2GB

## 安全与隐私

- **数据本地化**: 所有语音、屏幕数据均在本地处理
- **敏感信息过滤**: 自动屏蔽密码、账号等敏感内容
- **权限控制**: 仅请求必要权限，用户可随时禁用

## 许可证

本项目采用 [MIT License](LICENSE)。

## 贡献

欢迎提交Issue和Pull Request！请确保遵循以下准则：

1. 代码风格遵循PEP 8
2. 添加必要的单元测试
3. 更新相关文档

## 致谢

- [SpeechRecognition](https://github.com/Uberi/speech_recognition)
- [pyttsx3](https://github.com/nateshmbhat/pyttsx3)
- [Pytesseract](https://github.com/madmaze/pytesseract)
- [Vosk](https://github.com/alphacep/vosk-api)
- [pynput](https://github.com/moses-palmer/pynput)