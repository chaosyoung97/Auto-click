# macOS 辅助功能权限设置指南

## 为什么需要辅助功能权限？

cliclick 需要"辅助功能"权限才能模拟鼠标点击。没有这个权限，命令会执行但不会产生实际效果。

## 🔧 设置步骤

### 方法1：通过系统偏好设置手动添加

#### 步骤1：打开系统偏好设置

1. 点击屏幕左上角的  图标
2. 选择"系统偏好设置"（System Preferences）

#### 步骤2：进入安全性与隐私

1. 点击"安全性与隐私"（Security & Privacy）
2. 选择"隐私"（Privacy）标签页
3. 在左侧列表中找到并点击"辅助功能"（Accessibility）

> 💡 如果左下角有锁图标🔒，需要先点击解锁（输入管理员密码）

#### 步骤3：添加 Python 或终端

在右侧的应用列表中，你需要添加：

**选项A：添加 Python 解释器**
- 点击左下角的 `+` 按钮
- 按 `Command + Shift + G` 打开"前往文件夹"
- 输入以下路径之一（取决于你的 Python 安装位置）：

```
/Library/Frameworks/Python.framework/Versions/3.9/bin/python3
```

或者查找你的 Python 路径：
```bash
which python3
```

**选项B：添加终端应用**（推荐，更简单）
- 点击左下角的 `+` 按钮
- 导航到 `/Applications/Utilities/`
- 选择 `Terminal.app`（终端）
- 如果你使用 iTerm，也添加 `iTerm.app`

#### 步骤4：确认权限

确保添加的应用旁边的复选框 ☑️ 已勾选。

---

### 方法2：通过命令行触发权限请求（推荐）

运行以下命令会自动触发权限请求对话框：

```bash
cd /Users/chaos/Documents/WorkSpace/chaos/Auto-click
python3 -c "
from click_executor import ClickExecutor
executor = ClickExecutor()
# 尝试点击屏幕中央
executor.click(500, 500)
"
```

**预期结果：**
- 如果没有权限，macOS 会弹出对话框询问是否允许
- 点击"打开系统偏好设置"
- 在弹出的窗口中勾选相应的应用

---

### 方法3：使用测试脚本触发权限请求

```bash
python3 test_click.py
```

这个脚本会尝试执行点击，如果没有权限会触发系统提示。

---

## 🔍 验证权限是否生效

### 测试1：手动执行 cliclick 命令

```bash
# 这个命令会在1秒后点击当前鼠标位置
/opt/homebrew/bin/cliclick c:.
```

**如果有权限**：你会看到鼠标点击效果
**如果没有权限**：命令执行但没有点击

### 测试2：使用 Python 脚本测试

```bash
cd /Users/chaos/Documents/WorkSpace/chaos/Auto-click
python3 -c "
from click_executor import ClickExecutor
import time

print('将在3秒后点击坐标 (500, 500)')
print('请将鼠标移开，观察是否自动点击')
time.sleep(3)

executor = ClickExecutor()
result = executor.click(500, 500)

if result:
    print('✅ 命令执行成功')
else:
    print('❌ 命令执行失败')
"
```

---

## 📱 不同 macOS 版本的界面差异

### macOS Ventura (13.x) 及更新版本

1. 系统设置（System Settings）
2. 隐私与安全性（Privacy & Security）
3. 辅助功能（Accessibility）

### macOS Monterey (12.x) 及更早版本

1. 系统偏好设置（System Preferences）
2. 安全性与隐私（Security & Privacy）
3. 隐私（Privacy）→ 辅助功能（Accessibility）

---

## ⚠️ 常见问题

### Q1: 找不到 Python 可执行文件

**解决方案：**

```bash
# 查找 Python 路径
which python3

# 输出示例：
# /Library/Frameworks/Python.framework/Versions/3.9/bin/python3
# 或
# /opt/homebrew/bin/python3
```

使用这个路径在"辅助功能"中添加。

### Q2: 添加了权限但还是不工作

**检查清单：**

1. ✅ 确认复选框已勾选
2. ✅ 重启终端或应用
3. ✅ 如果添加的是 Python，确保路径正确
4. ✅ 尝试添加终端应用（更可靠）

### Q3: 权限列表中已经有终端，但还是不工作

**解决方案：**

1. 取消勾选终端
2. 点击 `-` 按钮移除终端
3. 重新添加终端
4. 勾选复选框
5. 重启终端

### Q4: 使用 VS Code 或其他 IDE 运行

如果你在 VS Code 或其他 IDE 中运行脚本，需要添加：
- **VS Code**: `/Applications/Visual Studio Code.app`
- **PyCharm**: `/Applications/PyCharm.app`

---

## 🎯 推荐的最简单方法

**最简单的方法是添加终端应用：**

1. 打开"系统偏好设置" > "安全性与隐私" > "隐私" > "辅助功能"
2. 点击左下角的锁图标🔒解锁（输入密码）
3. 点击 `+` 按钮
4. 导航到 `/Applications/Utilities/`
5. 选择 `Terminal.app`
6. 确保复选框已勾选 ☑️
7. 关闭设置窗口

**然后测试：**

```bash
cd /Users/chaos/Documents/WorkSpace/chaos/Auto-click
python3 auto_click.py
```

添加一个5秒延迟任务，观察是否真的点击了。

---

## 📸 截图参考

如果你需要截图参考，可以搜索：
- "macOS accessibility permission"
- "macOS 辅助功能权限设置"

或者运行以下命令直接打开设置页面：

```bash
# 打开系统偏好设置的辅助功能页面
open "x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility"
```

---

## ✅ 验证成功的标志

权限设置成功后，运行应用时你应该看到：

```
============================================================
执行 cliclick 双击命令:
  命令: /opt/homebrew/bin/cliclick dc:389,435
  坐标: (389, 435)
============================================================
✅ 双击执行成功
```

**并且鼠标会真的在指定位置点击！**

---

## 🆘 还是不工作？

如果按照上述步骤操作后还是不工作，请运行：

```bash
cd /Users/chaos/Documents/WorkSpace/chaos/Auto-click
python3 test_click.py
```

然后告诉我：
1. 看到了什么输出
2. 是否有弹出权限请求对话框
3. 辅助功能列表中有哪些应用
