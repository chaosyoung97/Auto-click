# 权限问题排查

## 当前状态

✅ Python.app 已添加到辅助功能权限列表
❌ cliclick 仍然报告权限未启用

## 可能的原因

### 1. 权限需要重启才能生效

macOS 有时需要重启应用或重新登录才能让权限生效。

**解决方案：**
- 注销并重新登录
- 或重启电脑

### 2. 添加的是错误的 Python.app

你添加的路径：
```
/Library/Frameworks/Python.framework/Versions/3.9/Resources/Python.app
```

但可能需要添加的是完整路径：
```
/Library/Frameworks/Python.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python
```

### 3. 需要同时添加 cliclick

有些情况下，需要直接给 cliclick 权限。

**解决方案：**

在辅助功能中添加：
```
/opt/homebrew/bin/cliclick
```

## 🔧 立即尝试的解决方案

### 方案1：添加 cliclick 本身

1. 打开 系统偏好设置 → 安全性与隐私 → 隐私 → 辅助功能
2. 点击 + 按钮
3. 按 Command+Shift+G
4. 输入：`/opt/homebrew/bin/`
5. 选择 `cliclick`
6. 确保勾选 ☑️

### 方案2：使用 tccutil 重置权限

```bash
# 重置辅助功能权限（需要重启）
tccutil reset Accessibility
```

然后重新添加 Python.app

### 方案3：检查是否真的勾选了

1. 打开辅助功能设置
2. 查找 Python.app 或 Python
3. **确保复选框是勾选的**（不是减号 ➖）
4. 如果是减号，取消勾选再重新勾选

### 方案4：重新登录

最简单的方法：
1. 保存所有工作
2. 注销当前用户
3. 重新登录
4. 运行 `python3 check_permission.py` 测试

## 🧪 快速测试

运行这个命令查看当前权限状态：

```bash
# 查看哪些应用有辅助功能权限
sqlite3 /Library/Application\ Support/com.apple.TCC/TCC.db "SELECT client FROM access WHERE service='kTCCServiceAccessibility';" 2>/dev/null
```

如果看到 Python 相关的条目，说明权限已添加。

## 💡 推荐步骤

1. **先尝试添加 cliclick**（方案1）
2. 如果不行，**重新登录**（方案4）
3. 如果还不行，**重启电脑**

重启后运行：
```bash
python3 check_permission.py
```

应该就能看到 ✅ 权限已启用了。
