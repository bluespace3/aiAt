# Claude Code Hooks：用户级别 vs 项目级别

## 📊 快速对比

| 特性 | 用户级别 | 项目级别 |
|------|---------|---------|
| **文件位置** | `~/.claude/settings.json` | `.claude/settings.json` 或 `.claude/settings.local.json` |
| **作用范围** | 所有Claude Code项目 | 当前项目 |
| **优先级** | ⭐ 低（默认配置） | ⭐⭐⭐ 高（覆盖用户级别） |
| **路径引用** | 必须使用绝对路径 | 可使用相对路径 |
| **Git跟踪** | ❌ 不应提交 | ✅ 可以提交（除local） |
| **适用场景** | 个人偏好、通用工具 | 项目特定逻辑 |

## 🎯 推荐分工策略

### 用户级别 - 通用功能

**位置**: `C:\Users\Administrator\.claude\settings.json`

**适合放置**:
- ✅ 声音通知（确认、完成）
- ✅ 桌面通知
- ✅ 全局安全检查
- ✅ 个人偏好设置
- ✅ 通用工具快捷方式

**示例配置**:
```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "AskUserQuestion",
      "hooks": [{
        "type": "command",
        "command": "python C:\\Users\\Administrator\\.claude\\scripts\\notify.py confirmation"
      }]
    }]
  }
}
```

### 项目级别 - 项目特定功能

**位置**: `.claude/settings.json` 或 `.claude/settings.local.json`

**适合放置**:
- ✅ 项目特定的构建流程
- ✅ 自动化测试
- ✅ 代码质量检查
- ✅ 文档生成
- ✅ 部署准备
- ✅ 项目特定的权限控制

**示例配置**:
```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Write.*\\.py$",
      "hooks": [{
        "type": "command",
        "command": "python .scripts/check_quality.py"
      }]
    }],
    "Stop": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "python .scripts/cleanup.py"
      }]
    }]
  }
}
```

## 📁 文件说明

### settings.json vs settings.local.json

| 文件 | Git跟踪 | 用途 |
|------|---------|------|
| `settings.json` | ✅ 跟踪 | 项目共享配置 |
| `settings.local.json` | ❌ 忽略 | 个人本地配置 |

**最佳实践**:
- 项目通用hooks → `settings.json`（团队共享）
- 个人开发习惯 → `settings.local.json`（个人使用）
- 敏感信息（API密钥）→ `settings.local.json`（不提交）

## 🔄 配置优先级

当用户级别和项目级别都有hooks时：

```
项目级别 settings.local.json (最高优先级)
         ↓ 覆盖
项目级别 settings.json
         ↓ 覆盖
用户级别 settings.json (最低优先级)
```

**示例**:
```json
// 用户级别: 所有项目都用sound1.wav
{ "Stop": [{ "hooks": [{ "command": "play sound1.wav" }] }] }

// 项目级别: 这个项目用sound2.wav
{ "Stop": [{ "hooks": [{ "command": "play sound2.wav" }] }] }

// 结果: 当前项目使用 sound2.wav
```

## 🎓 实际案例

### 案例1: Web项目

**用户级别**:
```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "AskUserQuestion",
      "hooks": [{
        "type": "command",
        "command": "notify-send 'Claude需要确认'"
      }]
    }]
  }
}
```

**项目级别**:
```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Write.*\\.html?$",
      "hooks": [{
        "type": "command",
        "command": "npm run lint-html"
      }]
    }]
  }
}
```

### 案例2: Python项目

**用户级别**:
```json
{
  "hooks": {
    "Stop": [{
      "hooks": [{
        "type": "command",
        "command": "python -c 'import winsound; winsound.Beep(800, 300)'"
      }]
    }]
  }
}
```

**项目级别**:
```json
{
  "hooks": {
    "SessionStart": [{
      "hooks": [{
        "type": "command",
        "command": "python .scripts/check_venv.py"
      }]
    }],
    "PostToolUse": [{
      "matcher": "Write.*\\.py$",
      "hooks": [{
        "type": "command",
        "command": "python .scripts/run_black.py"
      }]
    }]
  }
}
```

## ⚠️ 常见错误

### 错误1: 在用户级别使用相对路径
```json
// ❌ 错误 - 用户级别不能用相对路径
{
  "hooks": {
    "Stop": [{
      "hooks": [{
        "command": "python .scripts/hook.py"  // 相对路径！
      }]
    }]
  }
}

// ✅ 正确 - 使用绝对路径
{
  "hooks": {
    "Stop": [{
      "hooks": [{
        "command": "python C:\\Users\\YourName\\.claude\\scripts\\hook.py"
      }]
    }]
  }
}
```

### 错误2: 项目级别硬编码路径
```json
// ❌ 错误 - 硬编码绝对路径
{
  "hooks": [{
    "command": "python D:\\code\\myproject\\scripts\\hook.py"
  }]
}

// ✅ 正确 - 使用相对路径
{
  "hooks": [{
    "command": "python .scripts/hook.py"
  }]
}
```

### 错误3: 混淆配置层级
```json
// ❌ 错误 - 项目的构建脚本不应该在用户级别
// ~/.claude/settings.json
{
  "hooks": {
    "Stop": [{
      "command": "npm run build"  // 不是所有项目都用npm！
    }]
  }
}

// ✅ 正确 - 放在项目级别
// .claude/settings.json
{
  "hooks": {
    "Stop": [{
      "command": "npm run build"  // 只在这个项目运行
    }]
  }
}
```

## 🔧 迁移指南

### 从用户级别迁移到项目级别

**场景**: 你想把某些hooks从全局移到特定项目

1. **识别要迁移的hooks**:
```bash
# 查看用户级别配置
cat ~/.claude/settings.json
```

2. **创建项目级别配置**:
```bash
# 在项目目录创建
mkdir -p .claude
touch .claude/settings.json
```

3. **迁移hooks**:
```json
// 从: C:\Users\Administrator\.claude\settings.json
// 到: D:\code\py\aiAt\.claude\settings.json

{
  "hooks": {
    "Stop": [{
      "command": "python .scripts/project_hook.py"  // 改为相对路径
    }]
  }
}
```

4. **从用户级别删除**:
```json
// C:\Users\Administrator\.claude\settings.json
{
  "hooks": {
    // 移除已迁移的hooks
  }
}
```

## 📊 决策树

```
需要添加Hook?
    │
    ├─ 是所有项目都需要吗？
    │   └─ 是 → 用户级别
    │   └─ 否 ↓
    │
    ├─ 是项目特定的构建/测试流程吗？
    │   └─ 是 → 项目级别
    │   └─ 否 ↓
    │
    ├─ 包含敏感信息吗？
    │   └─ 是 → settings.local.json
    │   └─ 否 ↓
    │
    ├─ 团队成员都需要吗？
    │   └─ 是 → settings.json
    │   └─ 否 ↓
    │
    └─ 只是个人开发习惯？
        └─ 是 → 用户级别 或 settings.local.json
```

## 🎯 总结

### 推荐配置

**小型项目**:
- 用户级别: 通知、备份
- 项目级别: 无需配置

**中型项目**:
- 用户级别: 通知、个人偏好
- 项目级别: 测试、质量检查

**大型/团队项目**:
- 用户级别: 通知
- 项目级别: 完整的CI/CD流程、代码质量检查
- settings.local.json: 开发者个人覆盖配置

### 核心原则

1. **通用 → 用户级别**: 所有项目都用到的功能
2. **特定 → 项目级别**: 只在这个项目需要的功能
3. **共享 → settings.json**: 团队配置
4. **个人 → settings.local.json**: 个人配置
5. **相对路径 → 项目级别**: 使用相对路径便于移植
6. **绝对路径 → 用户级别**: 使用绝对路径确保可访问