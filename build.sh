#!/bin/bash
# Auto-Click 应用打包脚本

echo "========================================="
echo "  自动点击工具 - 应用打包脚本"
echo "========================================="
echo ""

# 检查 py2app 是否安装
if ! python3 -c "import py2app" 2>/dev/null; then
    echo "❌ 错误: py2app 未安装"
    echo "请运行: pip3 install py2app"
    exit 1
fi

echo "✓ py2app 已安装"
echo ""

# 清理旧的构建文件
echo "🧹 清理旧的构建文件..."
rm -rf build dist
echo "✓ 清理完成"
echo ""

# 运行打包命令
echo "📦 开始打包应用..."
python3 setup.py py2app

# 检查打包是否成功
if [ $? -eq 0 ]; then
    echo ""
    echo "========================================="
    echo "  ✅ 打包成功！"
    echo "========================================="
    echo ""
    echo "应用位置: dist/AutoClick.app"
    echo ""
    echo "使用方法:"
    echo "  1. 双击 dist/AutoClick.app 运行"
    echo "  2. 或将 AutoClick.app 拖到应用程序文件夹"
    echo ""
    echo "⚠️  重要提示:"
    echo "  首次运行时需要在系统偏好设置中授予"
    echo "  辅助功能权限才能正常点击屏幕"
    echo ""
else
    echo ""
    echo "========================================="
    echo "  ❌ 打包失败"
    echo "========================================="
    echo ""
    echo "请检查错误信息并重试"
    exit 1
fi
