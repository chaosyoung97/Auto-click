#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本 - 验证 cliclick 命令执行
直接执行点击并显示完整的命令输出
"""

from click_executor import ClickExecutor
import logging

# 配置日志显示到控制台
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_click():
    """测试单击"""
    print("\n" + "="*70)
    print("测试 1: 单击")
    print("="*70)
    
    executor = ClickExecutor()
    
    # 测试坐标（屏幕中央附近）
    x, y = 500, 500
    
    print(f"\n准备在坐标 ({x}, {y}) 执行单击...")
    print("请确保该位置是安全的（不会造成误操作）")
    input("按 Enter 键继续...")
    
    success = executor.click(x, y)
    
    if success:
        print("\n✅ 测试成功！")
    else:
        print("\n❌ 测试失败！")
    
    return success

def test_double_click():
    """测试双击"""
    print("\n" + "="*70)
    print("测试 2: 双击")
    print("="*70)
    
    executor = ClickExecutor()
    
    # 测试坐标
    x, y = 500, 500
    
    print(f"\n准备在坐标 ({x}, {y}) 执行双击...")
    print("请确保该位置是安全的（不会造成误操作）")
    input("按 Enter 键继续...")
    
    success = executor.double_click(x, y)
    
    if success:
        print("\n✅ 测试成功！")
    else:
        print("\n❌ 测试失败！")
    
    return success

def test_execute_click():
    """测试 execute_click 方法"""
    print("\n" + "="*70)
    print("测试 3: execute_click 方法（单击）")
    print("="*70)
    
    executor = ClickExecutor()
    
    x, y = 500, 500
    
    print(f"\n准备在坐标 ({x}, {y}) 执行单击（通过 execute_click）...")
    input("按 Enter 键继续...")
    
    success = executor.execute_click(x, y, "single")
    
    if success:
        print("\n✅ 测试成功！")
    else:
        print("\n❌ 测试失败！")
    
    print("\n" + "="*70)
    print("测试 4: execute_click 方法（双击）")
    print("="*70)
    
    print(f"\n准备在坐标 ({x}, {y}) 执行双击（通过 execute_click）...")
    input("按 Enter 键继续...")
    
    success = executor.execute_click(x, y, "double")
    
    if success:
        print("\n✅ 测试成功！")
    else:
        print("\n❌ 测试失败！")
    
    return success

def main():
    """主测试函数"""
    print("\n" + "="*70)
    print("cliclick 命令执行测试")
    print("="*70)
    print("\n此脚本将测试 cliclick 命令的执行")
    print("每次测试前会显示将要执行的命令")
    print("你可以看到完整的命令行和执行结果")
    print("\n⚠️  警告：测试会在屏幕上实际执行点击！")
    print("请确保点击位置不会造成误操作")
    
    input("\n按 Enter 键开始测试...")
    
    # 运行测试
    test_click()
    test_double_click()
    test_execute_click()
    
    print("\n" + "="*70)
    print("所有测试完成！")
    print("="*70)
    print("\n如果你看到了上面的命令输出，说明日志功能正常")
    print("如果点击没有实际执行，可能是权限问题")
    print("\n请检查：")
    print("1. 系统偏好设置 > 安全性与隐私 > 辅助功能")
    print("2. 确保终端或 Python 有辅助功能权限")

if __name__ == "__main__":
    main()
