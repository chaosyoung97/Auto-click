# 应用打包说明

本文档说明如何将自动点击工具打包为独立的 macOS 应用程序（.app 文件）。

## 准备工作

### 1. 安装依赖

确保已安装所有必需的 Python 包：

```bash
pip3 install -r requirements.txt
```

这将安装：
- `schedule` - 任务调度
- `py2app` - macOS 应用打包工具

### 2. 确保 cliclick 已安装

应用依赖 `cliclick` 来执行鼠标点击：

```bash
brew install cliclick
```

验证安装：

```bash
which cliclick
# 应该显示: /opt/homebrew/bin/cliclick 或 /usr/local/bin/cliclick
```

## 打包步骤

### 方法一：使用自动化脚本（推荐）

1. 给脚本添加执行权限：

```bash
chmod +x build.sh
```

2. 运行打包脚本：

```bash
./build.sh
```

脚本会自动：
- 检查依赖
- 清理旧的构建文件
- 运行 py2app 打包
- 显示打包结果

### 方法二：手动打包

1. 清理旧的构建文件：

```bash
rm -rf build dist
```

2. 运行 py2app：

```bash
python3 setup.py py2app
```

3. 打包完成后，应用位于 `dist/AutoClick.app`

## 打包后的应用

### 文件位置

打包成功后，应用程序位于：
```
dist/AutoClick.app
```

### 安装应用

有两种方式使用打包后的应用：

1. **直接运行**：双击 `dist/AutoClick.app`
2. **安装到应用程序文件夹**：
   ```bash
   cp -r dist/AutoClick.app /Applications/
   ```

### 首次运行

⚠️ **重要：辅助功能权限**

首次运行应用时，macOS 会提示需要辅助功能权限。必须授予此权限才能执行屏幕点击。

**授予权限步骤：**

1. 打开"系统偏好设置" > "安全性与隐私" > "隐私"
2. 选择左侧的"辅助功能"
3. 点击锁图标解锁（需要管理员密码）
4. 找到并勾选 "AutoClick" 或 "Python"
5. 重启应用

## 分发应用

### 分发给其他用户

打包后的 `.app` 文件可以直接分发给其他 macOS 用户，他们无需安装 Python 环境即可运行。

**注意事项：**

1. **cliclick 依赖**：用户仍需要安装 `cliclick`
   - 可以提供安装说明
   - 或者考虑将 cliclick 二进制文件打包进应用

2. **macOS 版本兼容性**：
   - 打包的应用在相同或更新的 macOS 版本上运行
   - 建议在目标用户的 macOS 版本上测试

3. **代码签名**（可选）：
   - 未签名的应用在其他 Mac 上首次运行时会显示安全警告
   - 用户需要右键点击 > "打开" 来绕过警告
   - 要消除警告，需要 Apple Developer 账号进行代码签名

### 创建 DMG 安装包（可选）

可以创建 DMG 文件方便分发：

```bash
# 创建 DMG
hdiutil create -volname "AutoClick" -srcfolder dist/AutoClick.app -ov -format UDZO AutoClick.dmg
```

## 故障排除

### 打包失败

**问题：** `ModuleNotFoundError: No module named 'py2app'`

**解决：**
```bash
pip3 install py2app
```

**问题：** 找不到图标文件

**解决：** 确保 `icon.icns` 文件存在于项目根目录

### 运行时问题

**问题：** 应用无法点击屏幕

**解决：**
1. 检查是否已授予辅助功能权限
2. 确保 cliclick 已安装并在 PATH 中

**问题：** 应用闪退

**解决：**
1. 在终端中运行应用查看错误信息：
   ```bash
   ./dist/AutoClick.app/Contents/MacOS/AutoClick
   ```
2. 检查日志文件

## 开发模式

在开发过程中，可以使用 alias 模式快速测试：

```bash
python3 setup.py py2app -A
```

这会创建一个别名应用，修改源代码后无需重新打包。

**注意：** 分发时必须使用正常模式打包（不加 `-A` 参数）。

## 高级配置

### 修改应用信息

编辑 `setup.py` 中的 `plist` 字典来修改应用信息：

- `CFBundleName`: 应用名称
- `CFBundleVersion`: 版本号
- `CFBundleIdentifier`: Bundle ID

### 包含额外文件

如果需要包含配置文件或其他资源：

```python
DATA_FILES = [
    ('', ['config.json']),  # 包含到应用根目录
]
```

### 优化应用大小

使用以下选项减小应用大小：

```python
OPTIONS = {
    'optimize': 2,  # 优化字节码
    'compressed': True,  # 压缩
    # ... 其他选项
}
```

## 参考资源

- [py2app 官方文档](https://py2app.readthedocs.io/)
- [cliclick GitHub](https://github.com/BlueM/cliclick)
- [macOS 代码签名指南](https://developer.apple.com/documentation/security/notarizing_macos_software_before_distribution)
