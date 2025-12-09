#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
坐标选择器模块
提供全屏透明窗口，允许用户点击屏幕选择坐标
"""

import tkinter as tk
from typing import Optional, Tuple, Callable
import logging

logger = logging.getLogger(__name__)


class CoordinatePicker:
    """坐标选择器 - 全屏透明窗口"""
    
    def __init__(self, callback: Callable[[int, int], None]):
        """
        初始化坐标选择器
        
        Args:
            callback: 选择坐标后的回调函数，接收 (x, y) 参数
        """
        self.callback = callback
        self.window: Optional[tk.Toplevel] = None
        self.selected_pos: Optional[Tuple[int, int]] = None
    
    def show(self, parent: tk.Tk) -> None:
        """
        显示坐标选择器
        
        Args:
            parent: 父窗口
        """
        # 创建全屏顶层窗口
        self.window = tk.Toplevel(parent)
        self.window.attributes('-fullscreen', True)
        self.window.attributes('-alpha', 0.3)  # 半透明
        self.window.attributes('-topmost', True)  # 置顶
        
        # 设置背景色
        self.window.configure(bg='black')
        
        # 创建画布用于绘制十字准星
        self.canvas = tk.Canvas(
            self.window,
            bg='black',
            highlightthickness=0,
            cursor='crosshair'
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 添加提示文本
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        
        self.canvas.create_text(
            screen_width // 2,
            50,
            text="点击屏幕选择坐标位置\n按 ESC 键取消",
            font=('Arial', 24, 'bold'),
            fill='white',
            tags='hint'
        )
        
        # 绑定事件
        self.canvas.bind('<Motion>', self._on_mouse_move)
        self.canvas.bind('<Button-1>', self._on_click)
        self.window.bind('<Escape>', self._on_cancel)
        
        # 初始化十字准星
        self.crosshair_h = None
        self.crosshair_v = None
        self.coord_text = None
        
        logger.info("坐标选择器已显示")
    
    def _on_mouse_move(self, event) -> None:
        """鼠标移动事件处理"""
        # 删除旧的十字准星
        if self.crosshair_h:
            self.canvas.delete(self.crosshair_h)
        if self.crosshair_v:
            self.canvas.delete(self.crosshair_v)
        if self.coord_text:
            self.canvas.delete(self.coord_text)
        
        # 绘制新的十字准星
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        
        # 水平线
        self.crosshair_h = self.canvas.create_line(
            0, event.y, screen_width, event.y,
            fill='red', width=2, tags='crosshair'
        )
        
        # 垂直线
        self.crosshair_v = self.canvas.create_line(
            event.x, 0, event.x, screen_height,
            fill='red', width=2, tags='crosshair'
        )
        
        # 显示坐标
        self.coord_text = self.canvas.create_text(
            event.x + 20, event.y - 20,
            text=f"({event.x}, {event.y})",
            font=('Arial', 16, 'bold'),
            fill='yellow',
            tags='coord'
        )
    
    def _on_click(self, event) -> None:
        """鼠标点击事件处理"""
        self.selected_pos = (event.x, event.y)
        logger.info(f"已选择坐标: {self.selected_pos}")
        
        # 调用回调函数
        if self.callback:
            self.callback(event.x, event.y)
        
        # 关闭窗口
        self._close()
    
    def _on_cancel(self, event=None) -> None:
        """取消选择"""
        logger.info("取消坐标选择")
        self._close()
    
    def _close(self) -> None:
        """关闭窗口"""
        if self.window:
            self.window.destroy()
            self.window = None


# 测试代码
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    def on_coordinate_selected(x, y):
        print(f"选择的坐标: ({x}, {y})")
        root.quit()
    
    # 创建主窗口
    root = tk.Tk()
    root.title("坐标选择器测试")
    root.geometry("300x200")
    
    # 创建按钮
    def show_picker():
        picker = CoordinatePicker(on_coordinate_selected)
        picker.show(root)
    
    btn = tk.Button(root, text="选择坐标", command=show_picker, font=('Arial', 14))
    btn.pack(expand=True)
    
    root.mainloop()
