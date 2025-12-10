# 文件分类

## 核心可执行代码（必需）
- auto_click.py - 主程序
- coordinate_picker.py - 坐标选择器
- click_executor.py - 点击执行器  
- task_manager.py - 任务管理器
- check_permission.py - 权限检查
- requirements.txt - Python依赖
- .gitignore - Git配置

## 文档（可选）
- README.md - 说明文档

## 打包相关（可选）
- PACKAGING.md - 打包说明文档
- setup.py - py2app配置
- build.sh - 打包脚本
- icon.icns - 应用图标

## 配置文件（本地，不提交）
- config.json - 已在 .gitignore 中

## 已忽略
- tests/ - 测试文件
- docs/ - 文档

---

## 建议

**选项1：最小化（只运行代码）**
保留：核心7个文件 + README.md
删除：打包相关4个文件

**选项2：包含打包（完整）**
保留：核心7个文件 + README.md + 打包4个文件
