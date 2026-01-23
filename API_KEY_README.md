# ⚠️ 重要：NVIDIA API Key 需要更新

## 问题说明

您当前的 `.env` 文件中的 NVIDIA API Key 已经被撤销，原因如下：

1. 该 Key 曾被泄露到 GitHub 仓库（已在 Nivda.py 文件中）
2. 为安全起见，该 Key 已被 GitGuardian 检测到并应该已被撤销
3. 使用该 Key 会收到 `401 Unauthorized` 错误

## 解决方案

### 步骤 1：生成新的 API Key

1. 访问：https://build.nvidia.com/
2. 登录您的 NVIDIA 账户
3. 进入 API Keys 管理页面
4. **撤销旧的 API Key**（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）
5. **生成新的 API Key**

### 步骤 2：更新 `.env` 文件

```bash
# 编辑 .env 文件
cd E:\code\桌面助手
notepad .env
```

将第 2 行的 `NVIDIA_API_KEY` 更改为新生成的 Key：

```env
# 旧 Key（已撤销）- 不要使用
NVIDIA_API_KEY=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

# 新 Key（替换为您的真实 Key）
NVIDIA_API_KEY=nvapi-YOUR_NEW_API_KEY_HERE
```

### 步骤 3：重启应用

```bash
python src/main.py
```

## 验证配置

应用启动后，检查日志中是否有类似以下成功信息：

```
INFO - 正在初始化模型: nvidia
INFO - 创建模型实例: nvidia
INFO - 模型初始化成功: nvidia
```

如果看到 `401 Unauthorized` 错误，说明 API Key 仍然无效。

## 安全建议

- ✅ `.env` 文件已在 `.gitignore` 中，不会被提交到 Git
- ✅ 不要将 API Key 分享给他人
- ✅ 定期轮换 API Key
- ✅ 如果怀疑 Key 泄露，立即撤销并重新生成

## 联系支持

如果生成新 Key 后仍有问题，请访问：
- NVIDIA API 文档：https://build.nvidia.com/docs
- NVIDIA 开发者支持：https://developer.nvidia.com/
