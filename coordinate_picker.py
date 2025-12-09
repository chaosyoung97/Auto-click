#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
坐标选择器模块
组合方案：pynput 监听点击 + 窗口阻止穿透
"""

import tkinter as tk
from typing import Optional, Tuple, Callable
import logging
from pynput import mouse

logger = logging.getLogger(__name__)


class CoordinatePicker:
    """坐标选择器 - pynput监听 + 窗口阻止穿透"""
    
    def __init__(self, callback: Callable[[int, int], None]):
        """
        初始化坐标选择器
        
        Args:
            callback: 选择坐标后的回调函数，接收 (x, y) 参数
        """
        self.callback = callback
        self.selected_pos: Optional[Tuple[int, int]] = None
        self.window: Optional[tk.Toplevel] = None
        self.canvas = None
        self.mouse_listener = None
        self.is_active = False
        self.coord_text = None
        self.coord_shadow = None  # 文字阴影
        self.parent = None
    
    def show(self, parent: tk.Tk) -> None:
        """
        显示坐标选择器
        
        Args:
            parent: 父窗口
        """
        try:
            self.parent = parent
            self.is_active = True
            
            # 隐藏父窗口
            parent.withdraw()
            
            # 创建遮罩窗口（阻止点击穿透）
            self._create_overlay()
            
            # 启动鼠标监听器（快速响应点击）
            self.mouse_listener = mouse.Listener(
                on_click=self._on_click,
                on_move=self._on_mouse_move
            )
            self.mouse_listener.start()
            
            logger.info("坐标选择器已启动（组合模式）")
            
        except Exception as e:
            logger.error(f"启动坐标选择器失败: {e}")
            self._cleanup()
            if parent:
                parent.deiconify()
            raise
    
    def _create_overlay(self) -> None:
        """创建遮罩窗口"""
        try:
            # 创建顶层窗口
            self.window = tk.Toplevel(self.parent)
            
            # 获取屏幕尺寸
            screen_width = self.window.winfo_screenwidth()
            screen_height = self.window.winfo_screenheight()
            
            # 设置窗口属性
            self.window.overrideredirect(True)
            self.window.geometry(f"{screen_width}x{screen_height}+0+0")
            self.window.attributes('-topmost', True)
            self.window.attributes('-alpha', 0.1)  # 更透明（10%不透明度）
            self.window.configure(bg='gray', cursor='crosshair')
            
            # 创建画布
            self.canvas = tk.Canvas(
                self.window,
                width=screen_width,
                height=screen_height,
                bg='gray',
                highlightthickness=0,
                cursor='crosshair'
            )
            self.canvas.pack()
            
            # 初始化坐标显示 - 纯文字，无边框
            # 使用文字阴影效果提高可见度
            self.coord_shadow = self.canvas.create_text(
                67, 22,
                text="y:0,x:0",
                font=('Arial', 20, 'bold'),
                fill='black'  # 阴影
            )
            
            self.coord_text = self.canvas.create_text(
                65, 20,
                text="y:0,x:0",
                font=('Arial', 20, 'bold'),
                fill='#00FF00'  # 亮绿色（高对比度）
            )
            
            # 绑定ESC键
            self.window.bind('<Escape>', self._on_cancel)
            
            # 获取焦点
            self.window.lift()
            self.window.focus_force()
            
        except Exception as e:
            logger.error(f"创建遮罩窗口失败: {e}")
            raise
    
    def _on_mouse_move(self, x, y) -> None:
        """鼠标移动事件 - 更新坐标显示"""
        if not self.is_active or not self.canvas:
            return
        
        try:
            # 更新坐标显示（在主线程中）
            if self.parent and self.canvas:
                self.parent.after(0, self._update_coord_display, int(x), int(y))
        except Exception as e:
            logger.error(f"更新坐标失败: {e}")
    
    def _update_coord_display(self, x: int, y: int) -> None:
        """更新坐标显示（主线程）"""
        try:
            if not self.canvas or not self.window:
                return
            
            # 更新文本格式：y:111,x:111
            coord_str = f"y:{y},x:{x}"
            self.canvas.itemconfig(self.coord_text, text=coord_str)
            self.canvas.itemconfig(self.coord_shadow, text=coord_str)
            
            # 获取屏幕尺寸
            screen_width = self.window.winfo_screenwidth()
            screen_height = self.window.winfo_screenheight()
            
            # 计算显示位置（跟随鼠标）
            text_x = x + 25
            text_y = y - 25
            
            # 边界检查
            if text_x > screen_width - 100:
                text_x = x - 100
            if text_y < 25:
                text_y = y + 35
            
            # 更新文本和阴影位置
            self.canvas.coords(self.coord_text, text_x, text_y)
            self.canvas.coords(self.coord_shadow, text_x + 2, text_y + 2)  # 阴影偏移
            
        except Exception as e:
            logger.error(f"更新坐标显示失败: {e}")
    
    def _on_click(self, x, y, button, pressed) -> bool:
        """鼠标点击事件（pynput）"""
        if not self.is_active:
            return False
        
        # 只处理左键按下
        if button == mouse.Button.left and pressed:
            try:
                self.selected_pos = (int(x), int(y))
                logger.info(f"已选择坐标: {self.selected_pos}")
                
                self.is_active = False
                
                # 停止监听
                if self.mouse_listener:
                    self.mouse_listener.stop()
                
                # 在主线程中完成选择
                if self.parent:
                    self.parent.after(0, self._finish_selection, int(x), int(y))
                
                return False
                
            except Exception as e:
                logger.error(f"处理点击失败: {e}")
                if self.parent:
                    self.parent.after(0, self._cleanup_and_restore)
                return False
        
        return True
    
    def _on_cancel(self, event=None) -> None:
        """ESC取消"""
        logger.info("取消选择")
        self.is_active = False
        
        if self.mouse_listener:
            self.mouse_listener.stop()
        
        self._cleanup_and_restore()
    
    def _finish_selection(self, x: int, y: int) -> None:
        """完成选择（主线程）"""
        try:
            self._cleanup()
            
            if self.parent:
                self.parent.deiconify()
            
            if self.callback:
                self.callback(x, y)
        except Exception as e:
            logger.error(f"完成选择失败: {e}")
    
    def _cleanup_and_restore(self) -> None:
        """清理并恢复（主线程）"""
        try:
            self._cleanup()
            if self.parent:
                self.parent.deiconify()
        except Exception as e:
            logger.error(f"清理失败: {e}")
    
    def _cleanup(self) -> None:
        """清理资源"""
        self.is_active = False
        
        if self.window:
            try:
                self.window.destroy()
            except:
                pass
            self.window = None
            self.canvas = None
        
        if self.mouse_listener:
            try:
                self.mouse_listener.stop()
            except:
                pass
            self.mouse_listener = None
