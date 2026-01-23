# 桌面AI宠物应用

一个基于 Python 的桌面 AI 助手，具备语音交互、屏幕识别和智能对话能力，采用模块化架构支持多种AI模型后端。

## 🚀 快速启动

### Windows
双击运行 `start.bat`

### Linux/macOS
```bash
chmod +x start.sh
./start.sh
```

### 手动启动
```bash
cd src
python main.py
```

## ✨ 主要特性

### 核心功能
- **🤖 AI 对话**：支持多种 AI 模型（NVIDIA、OpenAI、Ollama 等）
  - ✅ 流式响应输出
  - ✅ 上下文记忆管理
  - ✅ 可插拔模型架构
- **🎤 语音交互**：ASR 语音识别 + TTS 文字转语音
- **👁️ 屏幕感知**：OCR 文字识别和屏幕内容分析

### 用户界面
- **悬浮图标**：桌面常驻悬浮图标，支持拖拽移动
- **Flet 聊天窗口**：现代化的聊天界面
  - ✅ 实时流式输出
  - ✅ Markdown 渲染支持（表格、代码块等）
  - ✅ 美观的消息气泡样式
  - ✅ 自适应窗口大小
- **系统托盘**：后台运行，右键菜单快速操作

### 技术特性
- **模块化架构**：工厂模式 + 策略模式，易于扩展
- **配置管理**：分层配置系统，支持热重载
- **安全隐私**：本地数据处理，敏感信息过滤
- **跨平台**：支持 Windows、Linux、macOS

## 📁 项目结构

```
桌面助手/
├── src/                    # 源代码目录
│   ├── main.py            # 应用主入口
│   ├── config/            # 配置管理模块
│   ├── model/             # AI模型层（可插拔）
│   ├── ui/                # 用户界面层
│   │   ├── pet_window.py          # 主窗口（集成悬浮图标+聊天框）
│   │   ├── floating_icon.py       # 悬浮图标组件
│   │   ├── flet_chat_window.py    # Flet聊天窗口
│   │   ├── chat_controller.py     # 聊天控制器
│   │   └── tray_icon.py           # 系统托盘图标
│   ├── voice/             # 语音交互层
│   ├── screen/            # 屏幕感知层
│   ├── security/          # 安全管理层
│   ├── modes/             # 运行模式
│   └── utils/             # 工具模块
├── tests/                  # 测试用例目录
├── config/                 # 配置文件目录
├── CLAUDE.md              # Claude Code 开发指南
├── requirements.txt       # Python依赖列表
├── start.bat              # Windows启动脚本
└── start.sh               # Linux/macOS启动脚本
```

## ⚙️ 配置

编辑 `config/settings.json` 配置 AI 模型和其他设置。

### 示例配置
```json
{
  "model": {
    "type": "nvidia",
    "model": "openai/gpt-oss-120b",
    "api_key": "your-api-key",
    "enable_stream": true
  }
}
```

## 🎯 使用方法

1. **启动应用**：运行 `start.bat` 或 `start.sh`
2. **打开聊天**：双击桌面悬浮图标
3. **开始对话**：在聊天窗口中输入消息

## 🔧 开发

### 环境要求
- Python 3.8+
- Tesseract OCR 引擎（用于屏幕识别）

### 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/macOS

# 安装依赖
pip install -r requirements.txt
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/unit/test_config/test_config_manager.py

# 运行带覆盖率报告的测试
pytest --cov=src --cov-report=html

# 运行特定标记的测试
pytest -m unit          # 仅单元测试
pytest -m integration   # 仅集成测试
pytest -m "not gui"     # 排除GUI测试
```

### 代码检查与格式化

```bash
# 代码格式化 (black, 行长100)
black src/ tests/

# 导入排序 (isort)
isort src/ tests/

# 代码检查 (flake8)
flake8 src/ tests/

# 类型检查 (mypy)
mypy src/
```

## 🤝 贡献指南

欢迎贡献！请遵循以下准则：

1. 代码风格遵循 PEP 8
2. 添加必要的单元测试
3. 更新相关文档
4. 提交前运行测试确保通过

详细的开发指南请查看 [CLAUDE.md](CLAUDE.md)

## 📝 更新日志

### 2025-01-23
- ✅ 修复 Flet Markdown 表格渲染问题
- ✅ 实现自定义表格组件（Column + Row）
- ✅ 恢复流式输出功能
- ✅ 优化表格尺寸（根据列数动态调整）
- ✅ 清理无关测试和调试文件
- ✅ 统一入口文件为 `src/main.py`（混合模式）
- ✅ 添加 CLAUDE.md 开发者指南
- ✅ 优化项目文档结构

### 近期重要更新
- 🔧 统一模型配置管理，采用工厂模式实现可插拔架构
- 🎨 完全重写输入区域布局，确保发送按钮可见
- 🔒 移除硬编码的 API Key，增强安全性
- 🐛 修复配置加载错误和模型初始化问题
- 🧹 移除性能监控模块，优化代码结构

## 🔐 安全与隐私

- **本地处理优先**：所有数据优先在本地处理
- **敏感信息过滤**：自动屏蔽密码、邮箱、手机号等敏感内容
- **权限控制**：用户可完全控制数据访问权限
- **开源透明**：代码完全开源，可自行审计

## 📄 许可证

详见 LICENSE 文件
