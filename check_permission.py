#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
权限测试和触发脚本
运行此脚本会触发 macOS 权限请求对话框
"""

import subprocess
import sys

print("="*70)
print("macOS 辅助功能权限测试")
print("="*70)
print()
print("此脚本将尝试执行鼠标点击，如果没有权限，")
print("macOS 会弹出对话框要求授予权限。")
print()
print("⚠️  警告：将在3秒后点击坐标 (500, 500)")
print()

import time
time.sleep(3)

# 执行点击
result = subprocess.run(
    ['/opt/homebrew/bin/cliclick', 'c:500,500'],
    capture_output=True,
    text=True
)

print("执行结果：")
print(f"  返回码: {result.returncode}")

if result.stderr:
    print(f"  警告信息:")
    for line in result.stderr.split('\n'):
        if line.strip():
            print(f"    {line}")
    
    if "Accessibility privileges not enabled" in result.stderr:
        print()
        print("="*70)
        print("❌ 权限未启用！")
        print("="*70)
        print()
        print("请按照以下步骤设置权限：")
        print()
        print("1. 打开 系统偏好设置")
        print("2. 进入 安全性与隐私 → 隐私 → 辅助功能")
        print("3. 点击左下角的锁图标🔒解锁")
        print("4. 确保以下应用已勾选（如果没有，请点击 + 添加）：")
        print("   - 你的终端应用 (Terminal, iTerm, 或 Visual Studio Code)")
        print(f"   - Python解释器: {sys.executable}")
        print("   - (可选) cliclick: /opt/homebrew/bin/cliclick")
        print()
        print("注意：如果你在 VS Code 中运行，必须确保 VS Code 有辅助功能权限！")
        print()
        print("设置完成后重新运行此脚本测试")
        print()
        
        # 尝试打开系统偏好设置
        print("正在为你打开系统偏好设置...")
        subprocess.run(['open', 'x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility'])
        
else:
    print()
    print("="*70)
    print("✅ 权限已启用！点击应该已经执行")
    print("="*70)
    print()
    print("如果你看到鼠标在 (500, 500) 位置点击了，")
    print("说明权限设置成功！")
    print()
    print("现在可以正常使用自动点击应用了。")
