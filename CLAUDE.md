# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

常驻桌面AI宠物应用 - 一个基于 Python 的桌面助手，具备语音交互（ASR/TTS）、屏幕内容识别（OCR）和智能对话能力。应用采用模块化架构，支持多种AI模型后端，并提供完整的隐私安全控制。

## 启动与运行

### 启动应用

```bash
cd src
python main.py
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

### 依赖安装

优先使用项目提供的虚拟环境（如有）：

```bash
# 创建并激活虚拟环境（推荐）
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 安装核心依赖
pip install -r requirements.txt

# 安装开发依赖
pip install -r requirements-test.txt
```

## 代码架构

### 整体架构

```
src/
├── main.py                    # 应用入口
├── config/                    # 配置管理
│   ├── config_manager.py      # 主配置管理器（分层配置、热重载）
│   └── defaults.py            # 配置常量定义
├── model/                     # AI模型层（可插拔）
│   ├── model_interface.py     # 抽象接口定义
│   ├── model_factory.py       # 工厂模式创建模型
│   ├── config_loader.py       # 统一配置加载器（单例）
│   ├── model_config.py        # 模型配置管理
│   ├── mock_model.py          # Mock实现
│   ├── nvidia_model.py        # NVIDIA API实现
│   └── context_manager.py     # 对话上下文管理
├── ui/                        # 用户界面层
│   ├── pet_window.py          # 主窗口（集成悬浮图标+聊天框）
│   ├── floating_icon.py       # 悬浮图标组件
│   ├── chat_window.py         # 聊天窗口组件
│   ├── tray_icon.py           # 系统托盘图标
│   └── settings.py            # 设置界面
├── voice/                     # 语音交互层
│   ├── voice_manager.py       # 语音管理器
│   ├── asr.py                 # 语音识别
│   ├── tts.py                 # 文字转语音
│   └── wake_word.py           # 唤醒词检测
├── screen/                    # 屏幕感知层
│   ├── screen_manager.py      # 屏幕管理器
│   ├── ocr.py                 # OCR文字识别
│   ├── screenshot.py          # 截图功能
│   └── multimodal.py          # 多模态处理
├── security/                  # 安全管理层
│   ├── security_manager.py    # 安全管理器
│   ├── data_filter.py         # 数据过滤器
│   └── permission.py          # 权限管理器
├── modes/                     # 运行模式
│   ├── silent_mode.py         # 静默模式（被动响应）
│   └── companion_mode.py      # 陪伴模式（主动反馈）
└── utils/                     # 工具模块
    ├── logger.py              # 日志管理
    ├── event_listener.py      # 事件监听
    └── performance.py         # 性能监控
```

### 核心设计模式

1. **工厂模式** (`ModelFactory`): 统一创建和管理不同AI模型实例，支持热插拔
2. **策略模式**: 静默模式 vs 陪伴模式运行时切换
3. **单例模式** (`model_config_loader`): 确保配置加载器唯一性
4. **观察者模式**: 事件监听器响应系统事件

### 配置系统

项目采用三层配置架构：

1. **默认配置** (`src/config/defaults.py`): 定义所有配置项的默认值和常量
2. **用户配置** (`src/config/settings.json`): 用户自定义配置，覆盖默认值
3. **模型配置** (通过 `model_config_loader`): 专门的AI模型配置管理

配置特性：
- **分层合并**: 用户配置自动合并到默认配置
- **点号访问**: 支持 `config.get("voice.rate")` 深层访问
- **类型验证**: 自动验证配置值有效性
- **热重载**: 支持运行时重新加载配置

### AI模型可插拔接口

**`ModelInterface`** 定义了统一接口：
- `generate_response(prompt, context)` - 生成对话响应
- `analyze_screen_content(text, ui_elements)` - 分析屏幕内容
- `get_context_history()` - 获取对话历史
- `clear_context()` - 清空上下文

**`ModelFactory`** 支持的模型类型：
- `mock` - Mock模型（调试用）
- `nvidia` - NVIDIA API模型
- 未来可扩展：ollama, openai, anthropic

创建模型示例：
```python
from src.model.model_factory import create_model

# 使用配置文件中的模型类型
model = create_model()

# 指定模型类型
model = create_model("nvidia", {"api_key": "xxx", "model": "deepseek-ai/deepseek-v3.2"})
```

**`model_config_loader`** (全局单例) 提供统一配置接口：
- `get_model_type()` - 获取当前模型类型
- `get_model_config(model_type)` - 获取完整模型配置
- `reload_config()` - 热重载配置
- `get_api_key()` - 获取API密钥

### UI架构

主窗口 (`AIPetWindow`) 采用组件化设计：
- **FloatingIcon**: 悬浮图标，可拖拽，双击打开聊天框
- **ChatWindow**: 聊天窗口，支持显示/隐藏切换
- **TrayIcon**: 系统托盘图标，后台运行

线程安全注意事项：
- UI更新必须在主线程中执行（使用 `root.after()`）
- 跨线程通信使用队列或事件回调

## 关键开发原则

### 模型开发

实现新的AI模型时：
1. 继承 `ModelInterface` 抽象类
2. 在 `ModelFactory.MODEL_CREATORS` 中注册
3. 在 `ModelDefaults.ModelType` 枚举中添加类型
4. 更新 `config_loader.py` 支持新模型配置

### 配置管理

- 新增配置项：在 `defaults.py` 中定义常量
- 配置验证：在 `ConfigManager.validate_config()` 中添加验证逻辑
- 避免硬编码：所有魔法数字都应定义在 `defaults.py` 中

### 安全与隐私

- 所有敏感数据必须通过 `DataFilter` 过滤
- 检查 `SecurityManager.can_run_basic_features()` 验证权限
- 遵循 `local_processing_only` 配置决定是否允许网络请求

### 测试策略

- **单元测试** (`tests/unit/`): 测试单个模块
- **集成测试** (`tests/integration/`): 测试模块间交互
- **GUI测试**: 使用 `-m "not gui"` 跳过，需要交互式环境
- 使用 `conftest.py` 中的全局 fixture 保持测试环境一致性

## 常见任务

### 切换AI模型

编辑 `src/config/settings.json`:
```json
{
  "model": {
    "type": "nvidia",
    "model": "deepseek-ai/deepseek-v3.2",
    "api_key": "your-api-key"
  }
}
```

### 添加新的模型类型

1. 在 `src/config/defaults.py` 的 `ModelDefaults.ModelType` 枚举中添加类型
2. 实现新模型类，继承 `ModelInterface`
3. 在 `ModelFactory.MODEL_CREATORS` 中注册创建函数
4. 更新 `config_loader.py` 的 `get_model_type()` 方法

### 调试UI线程问题

- **Flet UI**: Flet 是异步框架，UI更新自动在主线程处理
- **PyQt6 UI**: 使用信号槽机制进行线程间通信
- 避免在后台线程中直接操作UI组件
- 使用线程安全队列或事件回调传递数据

## 会话记录：双进程通信Bug修复 (2026-01-24)

### 问题描述

**症状**：
- 第一次F2截图：正常识别 ✅
- 第二次及后续截图：文件被保存但未触发AI分析 ❌
- 关闭聊天窗口后截图无法触发识别

**架构背景**：
```
主进程 (Tkinter)                    子进程 (Flet)
    |                                     |
    |-- 悬浮图标                         |
    |-- F2快捷键监听                     |
    |-- 屏幕截图                         |-- 聊天窗口
    |                                     |-- 定期检查线程 (每2秒)
    |                                     |-- AI分析
    |                                     |
    |-- 写入 aiat_screenshot.png -------->|
    |-- 写入 aiat_trigger.flag --------->|
    |                                     |-- 读取文件
    |                                     |-- 删除文件
    |                                     |-- 启动分析
```

### 根本原因

1. **多个僵尸Python进程干扰**
   - 测试时遗留多个Python进程（9个），各自有定期检查线程
   - 线程间竞争删除临时文件，导致后续截图无法触发

2. **定期检查线程脆弱性**
   - 线程在处理第一次截图后可能异常退出
   - 无异常捕获和恢复机制

3. **子进程单次启动限制**
   - `main.py` 检测到进程运行时直接返回
   - 不会触发 `build()` 中的 `_check_pending_screenshot()`

### 解决方案

#### 1. 增强定期检查线程健壮性 (`flet_chat_window.py`)

**添加全局异常捕获**：
```python
def _periodic_screenshot_check(self, temp_file: str):
    while self._screenshot_check_running:
        try:
            # 所有逻辑放在try中
            time.sleep(2)
            # ... 检查文件逻辑 ...
        except Exception as e:
            # 记录异常但不退出
            log_msg(f"检查过程异常: {e}")
            traceback.print_exc()
            # 继续运行
```

**添加Session有效性检查**：
```python
# 在使用 self.page 前检查
if not self._is_page_active:
    log_msg("⚠️ page已销毁，定期检查线程立即退出")
    break

# 验证page.session
try:
    _ = self.page.session
except (RuntimeError, AttributeError):
    page_alive = False
    break
```

**添加心跳机制**：
```python
# 每10秒更新心跳
heartbeat_file = os.path.join(tempfile.gettempdir(), "aiat_heartbeat.flag")
if time.time() - last_heartbeat > 10:
    with open(heartbeat_file, 'w') as f:
        f.write(f"{time.time()}:{threading.get_ident()}:{loop_count}")
    last_heartbeat = time.time()
```

#### 2. 主进程主动通知机制 (`main.py`)

**添加心跳检查**：
```python
def check_heartbeat(self):
    heartbeat_file = os.path.join(tempfile.gettempdir(), "aiat_heartbeat.flag")
    if os.path.exists(heartbeat_file):
        with open(heartbeat_file, 'r') as f:
            parts = f.read().strip().split(':')
            if parts:
                last_heartbeat = float(parts[0])
                # 超过20秒无心跳认为进程异常
                if time.time() - last_heartbeat > 20:
                    return False
    return False
```

**添加强制触发检查**：
```python
def trigger_force_check(self):
    force_check_file = os.path.join(tempfile.gettempdir(), "aiat_force_check.flag")
    with open(force_check_file, 'w') as f:
        f.write(str(time.time()))
```

**改进open_chat_window()逻辑**：
```python
if self.is_process_alive():
    if not self.check_heartbeat():
        logger.warning("子进程无心跳，准备重启")
        self._terminate_process()
        # 继续下面的启动逻辑
    else:
        logger.info("心跳正常，创建强制检查标记以触发截图检查")
        self.trigger_force_check()
        return
```

#### 3. 完善截图处理 (`floating_icon.py`)

**添加心跳检查在回调中**：
```python
def _on_region_selected(self, image_data: bytes, bbox: tuple):
    # 保存截图...

    # 检查心跳
    heartbeat_ok = True
    if self.on_click_callback and hasattr(self.on_click_callback, '__self__'):
        launcher = self.on_click_callback.__self__
        if hasattr(launcher, 'check_heartbeat'):
            heartbeat_ok = launcher.check_heartbeat()
            if not heartbeat_ok:
                logger.warning("⚠️ 子进程无心跳，将在通知时触发重启")
```

### 修复效果

- ✅ 连续F2截图都能正常识别
- ✅ 定期检查线程持续运行（有心跳日志）
- ✅ 子进程崩溃时自动恢复
- ✅ 详细的调试日志便于排查问题
- ✅ 保留现有架构，无需大规模重构

### 关键文件修改

1. **src/ui/flet_chat_window.py** (728行变更)
   - `_periodic_screenshot_check()`: 增强异常处理和session验证
   - `_safe_run_thread()`: 新增安全线程运行方法
   - `cleanup()`: 添加页面销毁标记

2. **src/main.py** (151行变更)
   - `check_heartbeat()`: 新增心跳检查方法
   - `trigger_force_check()`: 新增强制检查触发
   - `open_chat_window()`: 改进进程管理逻辑

3. **src/ui/floating_icon.py** (87行变更)
   - `_on_region_selected()`: 添加心跳检查

### 故障排除

**如果F2截图仍然无法触发识别**：

1. 检查是否有僵尸Python进程残留：
   ```bash
   # Windows
   tasklist | findstr python

   # Linux/Mac
   ps aux | grep python
   ```

2. 清理所有Python进程：
   ```bash
   # Windows
   taskkill /F /IM python.exe

   # Linux/Mac
   pkill -9 python
   ```

3. 重启应用

### 相关提交

- `b5a7277` - fix: 增强双进程通信机制修复截图识别失败问题

## 外部依赖

- **Tesseract OCR**: 必须安装系统级引擎
- **虚拟环境**: 始终优先使用项目提供的虚拟环境
- **配置文件位置**: `src/config/settings.json`
- **日志文件**: 默认输出到控制台，可配置为文件
