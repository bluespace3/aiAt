# 桌面AI宠物应用

一个基于 Python 的桌面 AI 助手，具备悬浮图标和现代化 Flet 聊天窗口，支持流式输出和 Markdown 表格渲染。

## 🚀 快速启动

### 方式1：直接运行（推荐新手）

#### Windows
双击运行 `start.bat`

#### Linux/macOS
```bash
chmod +x start.sh
./start.sh
```

#### 手动启动
```bash
cd src
python main.py
```

### 方式2：pip 安装（推荐开发者）

```bash
# 开发模式安装
pip install -e .

# 安装开发依赖
pip install -e ".[dev]"

# 运行
ai-pet

# 卸载
pip uninstall desktop-ai-pet
```

**优点：**
- ✅ 全局命令 `ai-pet`
- ✅ 自动处理依赖
- ✅ 方便卸载和更新

## ✨ 主要特性

### 🎯 核心功能
- **🤖 AI 对话**：支持多种 AI 模型（NVIDIA、OpenAI、Ollama 等）
  - ✅ 实时流式输出
  - ✅ 上下文记忆管理
  - ✅ 可插拔模型架构（工厂模式）
  - ✅ 自动重连和错误恢复

### 🖥️ 用户界面
- **悬浮图标**：桌面常驻悬浮图标
  - ✅ 可拖拽移动
  - ✅ 单击打开聊天窗口
  - ✅ 右键菜单（设置、退出）

- **Flet 聊天窗口**：现代化聊天界面
  - ✅ **实时流式输出**：逐字显示 AI 响应
  - ✅ **完美表格支持**：自动渲染 Markdown 表格
    - 蓝色表头 + 白色/灰色交替行
    - 根据列数自动调整宽度
    - 完整边框和圆角样式
  - ✅ 消息气泡样式（用户右侧/AI左侧）
  - ✅ Markdown 完整支持（代码块、列表、引用等）

### 🔧 技术特性
- **模块化架构**：工厂模式 + 策略模式
- **配置管理**：分层配置系统，支持热重载
- **安全隐私**：本地数据处理，敏感信息过滤
- **跨平台**：支持 Windows、Linux、macOS
- **混合模式**：Tkinter 悬浮图标 + Flet 聊天窗口（独立进程）

## 📁 项目结构

```
桌面助手/
├── src/                          # 源代码目录
│   ├── main.py                  # 主入口（混合模式）
│   ├── config/                  # 配置管理
│   ├── model/                   # AI模型层（可插拔）
│   │   ├── model_interface.py   # 模型接口定义
│   │   ├── model_factory.py     # 工厂模式创建模型
│   │   ├── config_loader.py     # 统一配置加载
│   │   └── nvidia_model.py      # NVIDIA API 实现
│   ├── ui/                      # 用户界面层
│   │   ├── floating_icon.py     # 悬浮图标（Tkinter）
│   │   ├── flet_chat_window.py  # Flet 聊天窗口
│   │   ├── chat_controller.py   # 聊天控制器
│   │   └── message_bubble.py    # 消息气泡组件
│   ├── voice/                   # 语音交互层
│   ├── screen/                  # 屏幕感知层
│   ├── security/                # 安全管理层
│   ├── modes/                   # 运行模式
│   └── utils/                   # 工具模块
├── tests/                       # 测试用例
├── config/                      # 配置文件目录
├── CLAUDE.md                    # 开发指南
├── pyproject.toml              # 现代 Python 包配置
├── requirements.txt             # 核心依赖
├── requirements-test.txt        # 测试依赖
├── start.bat                    # Windows 启动脚本
└── start.sh                     # Linux/macOS 启动脚本
```

## ⚙️ 配置说明

### 依赖管理

项目使用**双配置文件**管理依赖：

**requirements.txt**（核心依赖）：
```txt
flet>=0.21.0
requests>=2.31.0
```

**pyproject.toml**（完整包配置）：
- 定义项目元数据
- 核心依赖 + 开发依赖
- 工具配置（black, mypy, pytest等）
- 入口点定义（`ai-pet` 命令）

### AI 模型配置

编辑 `config/settings.json`：

```json
{
  "model": {
    "type": "nvidia",
    "model": "openai/gpt-oss-120b",
    "api_key": "your-api-key",
    "enable_stream": true,
    "temperature": 0.7,
    "max_tokens": 2048
  }
}
```

**支持的模型类型：**
- `nvidia` - NVIDIA API（推荐）
- `openai` - OpenAI API
- `mock` - 本地 Mock 模型（测试用）

## 🎯 使用方法

### 基本操作

1. **启动应用**：双击 `start.bat`（Windows）或运行 `start.sh`（Linux/macOS）
2. **打开聊天**：单击桌面悬浮图标
3. **开始对话**：在输入框输入消息，按 Enter 发送

### 💡 悬浮图标操作

| 操作 | 功能 |
|------|------|
| **单击** | 打开 Flet 聊天窗口 |
| **拖拽** | 按住并移动图标到其他位置 |
| **右键** | 显示菜单（设置、退出） |
| **悬停** | 图标放大效果 |

### ⌨️ 快捷键

- `Enter` - 发送消息
- `Ctrl+L` - 清空对话（需实现）

## 🔧 开发指南

### 环境要求
- Python 3.8+
- 推荐使用虚拟环境

### 安装依赖

**方式1：快速安装（核心依赖）**
```bash
pip install -r requirements.txt
```

**方式2：完整安装（开发模式）**
```bash
pip install -e ".[dev]"
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/unit/test_config/

# 带覆盖率报告
pytest --cov=src --cov-report=html

# 运行特定标记的测试
pytest -m unit          # 单元测试
pytest -m "not gui"     # 排除 GUI 测试
```

### 代码质量检查

```bash
# 代码格式化（black，行长100）
black src/ tests/

# 导入排序（isort）
isort src/ tests/

# 代码检查（flake8）
flake8 src/ tests/

# 类型检查（mypy）
mypy src/
```

## 🏗️ 架构说明

### 混合模式架构

```
主进程（Tkinter）
    ↓
显示悬浮图标
    ↓
F2截图 → 保存临时文件 + 创建触发标记
    ↓
心跳监控（每10秒）
    ↓
子进程检查触发文件 + 定期检查线程（每2秒）
    ↓
Flet 聊天窗口（独立进程）
    ↓
AI分析识别 → 删除临时文件
```

**优势：**
- ✅ 进程隔离：悬浮图标和聊天窗口独立运行
- ✅ 稳定性：聊天窗口崩溃不影响悬浮图标
- ✅ 性能：Flet 渲染不影响 Tkinter 响应
- ✅ 可靠通信：心跳机制 + 触发文件 + 定期检查（三重保障）

### 表格渲染机制

**流式输出 + 表格渲染流程：**

1. **流式阶段**：显示原始 Markdown 文本（实时反馈）
2. **结束阶段**：替换为自定义表格组件
   - 解析 Markdown 表格语法
   - 使用 Column + Row 构建表格
   - 蓝色表头 + 交替行背景
   - 动态列宽（根据列数调整）

## 🐛 故障排除

### 常见问题

**Q: 悬浮图标不显示**
- 检查是否安装了 Tkinter：`python -c "import tkinter"`
- 检查日志文件：`ai_pet.log`

**Q: 点击图标无反应**
- 检查是否有 Python 错误弹窗
- 查看日志：`tail -f ai_pet.log`

**Q: F2截图无法触发识别**
- 检查是否有僵尸Python进程残留：`tasklist | findstr python`
- 清理所有Python进程：`taskkill /F /IM python.exe`
- 重启应用

**Q: 表格显示不正常**
- 确保 Flet 版本 >= 0.21.0
- 重启应用并重新测试

**Q: pip 安装失败**
- 更新 pip：`python -m pip install --upgrade pip`
- 使用虚拟环境

### 调试模式

```bash
# 启用详细日志
cd src
python main.py

# 查看日志
tail -f ai_pet.log
```

## 📝 更新日志

### v0.2.1 (2026-01-24)

#### 🐛 Bug 修复
- ✅ **修复截图识别失败问题**：解决第二次及后续截图无法触发AI识别的问题
  - 根本原因：多个僵尸Python进程干扰，定期检查线程意外退出
  - 解决方案：增强线程健壮性 + 心跳监控 + 主动触发机制

#### 🔧 技术改进
- **双进程通信增强**：
  - 心跳机制（每10秒）：子进程定期更新心跳文件
  - 主动触发：主进程创建强制检查标记，子进程立即响应
  - 异常恢复：检测心跳超时自动重启子进程
  - Session验证：检查page对象有效性，避免操作已销毁对象
- **线程健壮性**：
  - 全局异常捕获：防止线程意外退出
  - 详细的调试日志：便于排查问题

### v0.2.0 (2025-01-23)

#### 🎉 重大更新
- ✅ **修复表格渲染**：实现自定义表格组件，完美支持 Markdown 表格
- ✅ **恢复流式输出**：实时显示 AI 响应文本
- ✅ **优化表格样式**：蓝色表头 + 交替行 + 动态列宽
- ✅ **清理项目**：删除 40+ 个测试和调试文件
- ✅ **统一入口**：使用混合模式（悬浮图标 + Flet）

#### 🔧 技术改进
- **双配置文件**：`requirements.txt` + `pyproject.toml`
- **现代打包**：符合 PEP 621 标准
- **文档完善**：添加 CLAUDE.md 开发指南
- **依赖优化**：只保留核心依赖

### 历史版本

**v0.1.0**
- 初始版本
- 基础 AI 对话功能
- Tkinter 界面

## 🔐 安全与隐私

- **本地处理优先**：所有数据优先在本地处理
- **敏感信息过滤**：自动屏蔽密码、邮箱、手机号
- **权限控制**：用户完全控制数据访问
- **开源透明**：代码开源，可自行审计

## 🤝 贡献指南

欢迎贡献！请遵循以下准则：

1. 遵循 PEP 8 代码规范
2. 添加必要的单元测试
3. 更新相关文档
4. 提交前运行测试确保通过

详细的开发指南请查看 [CLAUDE.md](CLAUDE.md)

## 📄 许可证

MIT License - 详见 LICENSE 文件

## 🙏 致谢

- Flet 框架：现代化的 Python UI 框架
- NVIDIA API：强大的 AI 模型服务
- 开源社区：各类优秀的 Python 库

---

**💡 提示**：首次使用建议先运行 `start.bat`（Windows）或 `start.sh`（Linux/macOS）启动应用，单击悬浮图标打开聊天窗口即可开始对话！
