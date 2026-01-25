# Claude Code Hooks 最佳实践指南

## 📋 Hook 事件类型

### 1. **PreToolUse** - 工具调用前触发
**最佳用途**：
- 用户确认提示（AskUserQuestion）
- 危险操作前的警告（如删除文件、执行shell命令）
- 敏感数据过滤提醒

**示例配置**：
```json
{
  "PreToolUse": [
    {
      "matcher": "AskUserQuestion",
      "hooks": [{
        "type": "command",
        "command": "python .scripts/notify.py confirmation"
      }]
    },
    {
      "matcher": "Bash(rm | del | shutdown)",
      "hooks": [{
        "type": "command",
        "command": "python .scripts/warn_danger.py"
      }]
    }
  ]
}
```

### 2. **PostToolUse** - 工具调用后触发
**最佳用途**：
- 工具使用日志记录
- 性能监控
- 自动保存工作成果

**示例配置**：
```json
{
  "PostToolUse": [
    {
      "matcher": "Read|Write",
      "hooks": [{
        "type": "command",
        "command": "python .scripts/log_file_ops.py"
      }]
    }
  ]
}
```

### 3. **Stop** - 会话结束时触发
**最佳用途**：
- 自动提交代码（已实现 ✅）
- 生成工作总结
- 播放完成通知（已实现 ✅）
- 清理临时文件

**示例配置**：
```json
{
  "Stop": [
    {
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "python .scripts/auto_commit_hook.py"
      }]
    }
  ]
}
```

### 4. **SessionStart** - 会话开始时触发
**最佳用途**：
- 加载项目上下文
- 检查环境依赖
- 显示欢迎信息
- 启动必要的服务

**示例配置**：
```json
{
  "SessionStart": [
    {
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "python .scripts/session_init.py"
      }]
    }
  ]
}
```

### 5. **UserPromptSubmit** - 用户提交提示时触发
**最佳用途**：
- 提示词增强
- 敏感信息检查
- 意图分析

## 🎯 实用 Hook 场景

### 场景1: 自动化测试和代码质量

```python
# .scripts/quality_check.py
import subprocess
import sys

def check_file_changes():
    """检查修改的Python文件质量"""
    result = subprocess.run(
        ['git', 'diff', '--name-only', 'HEAD'],
        capture_output=True, text=True
    )

    py_files = [f for f in result.stdout.split('\n') if f.endswith('.py')]

    if py_files:
        print(f"🔍 检查 {len(py_files)} 个Python文件...")
        # 运行flake8
        subprocess.run(['flake8'] + py_files)
        # 运行mypy
        subprocess.run(['mypy'] + py_files)

if __name__ == "__main__":
    check_file_changes()
```

**Hook配置**：
```json
{
  "PostToolUse": [{
    "matcher": "Write.*\\.py$",
    "hooks": [{
      "type": "command",
      "command": "python .scripts/quality_check.py"
    }]
  }]
}
```

### 场景2: 敏感信息泄露检测

```python
# .scripts/secret_scanner.py
import re
import sys

SECRET_PATTERNS = [
    r'password\s*=\s*["\'][^"\']+["\']',
    r'api_key\s*=\s*["\'][^"\']+["\']',
    r'secret\s*=\s*["\'][^"\']+["\']',
    r'AKIA[0-9A-Z]{16}',  # AWS Access Key
    r'sk-[a-zA-Z0-9]{48}',  # OpenAI API Key
]

def scan_for_secrets(content):
    """扫描内容中的敏感信息"""
    issues = []
    for pattern in SECRET_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            issues.append(f"发现可能的敏感信息: {pattern}")
    return issues

if __name__ == "__main__":
    # 在Write操作前检查
    content = sys.stdin.read()
    issues = scan_for_secrets(content)
    if issues:
        print("⚠️ 警告:")
        for issue in issues:
            print(f"  - {issue}")
        print("请确认是否要继续")
```

**Hook配置**：
```json
{
  "PreToolUse": [{
    "matcher": "Write",
    "hooks": [{
      "type": "command",
      "command": "python .scripts/secret_scanner.py"
    }]
  }]
}
```

### 场景3: 工作统计和报告

```python
# .scripts/session_report.py
import json
import os
from datetime import datetime

REPORT_FILE = ".claude/session_reports.json"

def generate_report():
    """生成会话工作报告"""
    # 统计修改的文件
    result = subprocess.run(['git', 'status', '--porcelain'],
                          capture_output=True, text=True)

    modified = len([l for l in result.stdout.split('\n') if l.strip()])

    # 统计工具调用次数（如果可用）
    report = {
        "timestamp": datetime.now().isoformat(),
        "modified_files": modified,
        "session_duration": "..."  # 需要追踪开始时间
    }

    # 保存报告
    os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
    with open(REPORT_FILE, 'a') as f:
        json.dump(report, f)
        f.write('\n')

    print(f"📊 会话报告: 修改了 {modified} 个文件")

if __name__ == "__main__":
    generate_report()
```

### 场景4: 依赖检查和环境验证

```python
# .scripts/check_dependencies.py
import subprocess
import sys

def check_dependencies():
    """检查项目依赖是否安装"""
    with open('requirements.txt') as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

    missing = []
    for req in requirements:
        package_name = req.split('==')[0].split('>=')[0].split('<=')[0]
        try:
            __import__(package_name.replace('-', '_'))
        except ImportError:
            missing.append(package_name)

    if missing:
        print(f"⚠️ 缺少依赖: {', '.join(missing)}")
        print("运行: pip install -r requirements.txt")
        return False

    print("✅ 所有依赖已安装")
    return True

if __name__ == "__main__":
    if not check_dependencies():
        sys.exit(1)
```

**Hook配置**：
```json
{
  "SessionStart": [{
    "matcher": "",
    "hooks": [{
      "type": "command",
      "command": "python .scripts/check_dependencies.py"
    }]
  }]
}
```

### 场景5: 自动生成变更日志

```python
# .scripts/generate_changelog.py
import subprocess
from datetime import datetime

def generate_changelog():
    """生成Git变更日志"""
    result = subprocess.run([
        'git', 'log', '-1', '--pretty=format:%h %s'
    ], capture_output=True, text=True)

    if result.returncode == 0:
        commit_info = result.stdout.strip()
        changelog_entry = f"{datetime.now().strftime('%Y-%m-%d %H:%M')} - {commit_info}\n"

        with open('CHANGELOG.md', 'a') as f:
            f.write(changelog_entry + '\n')

        print(f"📝 已更新 CHANGELOG.md: {commit_info}")

if __name__ == "__main__":
    generate_changelog()
```

## ⚠️ Hook 开发注意事项

### 1. 性能考虑
- **避免阻塞**: Hooks应该快速执行，不要阻塞Claude的正常工作
- **使用超时**: 对可能卡住的操作设置超时
- **后台执行**: 长时间运行的任务应该放到后台

```python
# 不好的做法
def long_running_task():
    time.sleep(60)  # 阻塞60秒！

# 好的做法
import subprocess
def long_running_task():
    subprocess.run(['python', '.scripts/task.py'],
                  timeout=5)  # 5秒超时
```

### 2. 错误处理
- **非阻塞错误**: Hook失败不应该阻止Claude继续工作
- **记录日志**: 记录错误到日志文件，而不是直接打印
- **优雅降级**: 提供备用方案

```python
def safe_operation():
    try:
        risky_operation()
    except Exception as e:
        # 记录到日志而不是让Hook失败
        with open('.claude/hook_errors.log', 'a') as f:
            f.write(f"{datetime.now()}: {e}\n")
        sys.exit(0)  # 仍然返回成功
```

### 3. 路径处理
- **使用相对路径**: 项目级别的Hook使用相对路径
- **跨平台兼容**: 使用 `os.path` 处理路径
- **避免硬编码**: 使用环境变量或配置文件

```python
# 不好的做法
config_path = "D:\\code\\py\\aiAt\\config.json"

# 好的做法
import os
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
config_path = os.path.join(project_root, 'config.json')
```

### 4. 避免无限循环
- **检查修改的文件**: 不要在Hook中修改触发Hook的文件
- **使用标志位**: 防止重复触发

```python
import os

def is_running():
    """检查Hook是否已经在运行"""
    lock_file = '.claude/hook.lock'
    if os.path.exists(lock_file):
        return True

    with open(lock_file, 'w') as f:
        f.write(str(os.getpid()))
    return False

def cleanup():
    """清理锁文件"""
    lock_file = '.claude/hook.lock'
    if os.path.exists(lock_file):
        os.remove(lock_file)
```

### 5. Windows兼容性
- **避免Unix命令**: 使用跨平台的Python库而不是shell命令
- **处理编码**: 显式指定UTF-8编码
- **路径分隔符**: 使用 `os.path.sep` 或 `pathlib.Path`

```python
# 不好的做法（Windows上失败）
result = subprocess.run(['ls', '-la'])

# 好的做法
from pathlib import Path
result = subprocess.run(['dir'] if sys.platform == 'win32' else ['ls', '-la'])
```

## 📊 Hook 性能优化

### 使用缓存
```python
import hashlib
import json

def cache_key(command, args):
    """生成缓存键"""
    content = f"{command}:{json.dumps(args, sort_keys=True)}"
    return hashlib.md5(content.encode()).hexdigest()

def get_cached_result(key):
    """获取缓存结果"""
    cache_file = f".claude/cache/{key}"
    if os.path.exists(cache_file):
        with open(cache_file) as f:
            return json.load(f)
    return None

def set_cached_result(key, result):
    """设置缓存结果"""
    os.makedirs(".claude/cache", exist_ok=True)
    cache_file = f".claude/cache/{key}"
    with open(cache_file, 'w') as f:
        json.dump(result, f)
```

### 异步执行
```python
import asyncio

async def async_hook_operation():
    """异步执行Hook操作"""
    # 异步网络请求
    # 异步文件IO
    pass

def run_async():
    """运行异步Hook"""
    asyncio.run(async_hook_operation())
```

## 🔍 调试技巧

### 1. 日志记录
```python
import logging

logging.basicConfig(
    filename='.claude/hooks.log',
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def debug_hook(message):
    """调试Hook"""
    logging.debug(message)
    print(f"DEBUG: {message}")
```

### 2. 环境变量追踪
```python
import os

# 设置调试模式
if os.environ.get('CLAUDE_HOOK_DEBUG'):
    import pdb
    pdb.set_trace()  # 断点调试
```

### 3. 返回详细状态
```python
def hook_main():
    """Hook主函数"""
    try:
        # Hook逻辑
        result = do_something()

        # 返回详细状态
        print(json.dumps({
            "status": "success",
            "result": result,
            "timestamp": datetime.now().isoformat()
        }))
        return 0
    except Exception as e:
        print(json.dumps({
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }))
        return 1
```

## 📚 参考资源

- Claude Code官方文档: https://docs.anthropic.com/claude-code
- Hook Matcher语法: 类似正则表达式
- 环境变量: `CLAUDE_CODE=1` 可以检测是否在Claude Code中运行

## 🎓 总结

### 推荐的Hook分层策略

**用户级别** (`~/.claude/settings.json`):
- 通用通知（声音、桌面通知）
- 全局安全检查
- 个人偏好设置

**项目级别** (`.claude/settings.local.json`):
- 项目特定的构建/测试流程
- 代码质量检查
- 文档生成
- 部署准备

### 最佳实践清单

✅ Hook执行时间 < 5秒
✅ 优雅的错误处理
✅ 跨平台兼容
✅ 详细的日志记录
✅ 避免无限循环
✅ 使用相对路径（项目级别）
✅ 非阻塞设计
✅ 可选的缓存机制
✅ 清晰的文档
✅ 测试覆盖