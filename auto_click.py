#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动点击应用 - 主程序（增强版）
提供GUI界面用于设置和管理屏幕自动点击任务
新功能：双击选项、毫秒级时间控制、毫秒级倒计时显示
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from typing import Optional
import logging

from click_executor import ClickExecutor
from task_manager import TaskManager, ClickTask
from coordinate_picker import CoordinatePicker

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AutoClickApp:
    """自动点击应用主窗口"""
    
    def __init__(self, root: tk.Tk):
        """
        初始化应用
        
        Args:
            root: Tkinter 根窗口
        """
        self.root = root
        self.root.title("自动点击工具")
        
        # 计算屏幕中央位置
        window_width = 700
        window_height = 550
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x_c = (screen_width - window_width) // 2
        y_c = (screen_height - window_height) // 2
        
        self.root.geometry(f"{window_width}x{window_height}+{x_c}+{y_c}")
        self.root.resizable(True, True)
        
        # 使用标准方式将窗口带到前台
        self.root.lift()
        self.root.focus_force()
        
        # 初始化组件
        self.executor = ClickExecutor()
        self.task_manager = TaskManager()
        self.task_manager.set_task_callback(self._execute_click)
        
        # 创建UI
        self._create_ui()
        
        # 加载现有任务
        self._refresh_task_list()
        
        # 设置定时刷新（100ms刷新倒计时）
        self._schedule_refresh()
        
        logger.info("应用已启动")
    
    def _create_ui(self) -> None:
        """创建用户界面"""
        # 配置全局样式
        style = ttk.Style()
        # 针对 Treeview 设置白色字体和深色背景
        style.configure("Treeview", 
                       foreground="white", 
                       background="#333333", 
                       fieldbackground="#333333")
        style.map("Treeview", 
                 background=[('selected', '#007ACC')],
                 foreground=[('selected', 'white')])
        
        # 主容器
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # === 坐标选择区域 ===
        coord_frame = ttk.LabelFrame(main_frame, text="坐标设置", padding="10")
        coord_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 第一行：坐标和点击类型
        row1_frame = ttk.Frame(coord_frame)
        row1_frame.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        # X 坐标
        ttk.Label(row1_frame, text="X 坐标:").pack(side=tk.LEFT, padx=(0, 5))
        self.x_var = tk.StringVar(value="0")
        ttk.Entry(row1_frame, textvariable=self.x_var, width=10).pack(side=tk.LEFT, padx=(0, 10))
        
        # Y 坐标
        ttk.Label(row1_frame, text="Y 坐标:").pack(side=tk.LEFT, padx=(0, 5))
        self.y_var = tk.StringVar(value="0")
        ttk.Entry(row1_frame, textvariable=self.y_var, width=10).pack(side=tk.LEFT, padx=(0, 20))
        
        # 点击类型
        ttk.Label(row1_frame, text="点击类型:").pack(side=tk.LEFT, padx=(0, 5))
        self.click_type_var = tk.StringVar(value="single")
        ttk.Radiobutton(row1_frame, text="单击", variable=self.click_type_var, value="single").pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(row1_frame, text="双击", variable=self.click_type_var, value="double").pack(side=tk.LEFT, padx=2)
        
        # 第二行：按钮
        row2_frame = ttk.Frame(coord_frame)
        row2_frame.grid(row=1, column=0, sticky=tk.W)
        
        ttk.Button(row2_frame, text="获取鼠标位置", command=self._get_mouse_position).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row2_frame, text="点击屏幕选择", command=self._show_coordinate_picker).pack(side=tk.LEFT, padx=5)
        
        # === 时间设置区域 ===
        time_frame = ttk.LabelFrame(main_frame, text="时间设置", padding="10")
        time_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 延迟执行选项
        delay_frame = ttk.Frame(time_frame)
        delay_frame.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(delay_frame, text="延迟:").pack(side=tk.LEFT, padx=(0, 5))
        self.delay_sec_var = tk.StringVar(value="5")
        ttk.Entry(delay_frame, textvariable=self.delay_sec_var, width=6).pack(side=tk.LEFT, padx=(0, 2))
        ttk.Label(delay_frame, text="秒").pack(side=tk.LEFT, padx=(0, 5))
        
        self.delay_ms_var = tk.StringVar(value="0")
        ttk.Entry(delay_frame, textvariable=self.delay_ms_var, width=6).pack(side=tk.LEFT, padx=(0, 2))
        ttk.Label(delay_frame, text="毫秒").pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(delay_frame, text="添加任务", command=self._add_delay_task).pack(side=tk.LEFT, padx=(5, 0))
        
        # 分隔线
        ttk.Separator(time_frame, orient=tk.HORIZONTAL).grid(row=1, column=0, sticky=(tk.W, tk.E), pady=10)
        
        # 指定时间执行选项
        specific_frame = ttk.Frame(time_frame)
        specific_frame.grid(row=2, column=0, sticky=tk.W)
        
        ttk.Label(specific_frame, text="定时:").pack(side=tk.LEFT, padx=(0, 5))
        
        # 小时
        self.hour_var = tk.StringVar(value=str(datetime.now().hour))
        ttk.Spinbox(specific_frame, from_=0, to=23, textvariable=self.hour_var, width=4).pack(side=tk.LEFT, padx=1)
        ttk.Label(specific_frame, text=":").pack(side=tk.LEFT)
        
        # 分钟
        self.minute_var = tk.StringVar(value=str(datetime.now().minute))
        ttk.Spinbox(specific_frame, from_=0, to=59, textvariable=self.minute_var, width=4).pack(side=tk.LEFT, padx=1)
        ttk.Label(specific_frame, text=":").pack(side=tk.LEFT)
        
        # 秒
        self.second_var = tk.StringVar(value="0")
        ttk.Spinbox(specific_frame, from_=0, to=59, textvariable=self.second_var, width=4).pack(side=tk.LEFT, padx=1)
        ttk.Label(specific_frame, text=".").pack(side=tk.LEFT)
        
        # 毫秒
        self.millisecond_var = tk.StringVar(value="0")
        ttk.Spinbox(specific_frame, from_=0, to=999, textvariable=self.millisecond_var, width=4).pack(side=tk.LEFT, padx=1)
        ttk.Label(specific_frame, text="ms").pack(side=tk.LEFT, padx=(2, 10))
        
        ttk.Button(specific_frame, text="添加任务", command=self._add_specific_task).pack(side=tk.LEFT, padx=(5, 0))
        
        # === 任务列表区域 ===
        task_frame = ttk.LabelFrame(main_frame, text="任务列表", padding="10")
        task_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        task_frame.columnconfigure(0, weight=1)
        task_frame.rowconfigure(0, weight=1)
        
        # 创建任务列表（使用 Treeview）
        columns = ('id', 'click_type', 'position', 'time', 'countdown', 'status')
        self.task_tree = ttk.Treeview(task_frame, columns=columns, show='headings', height=10)
        
        # 设置列标题
        self.task_tree.heading('id', text='任务ID')
        self.task_tree.heading('click_type', text='类型')
        self.task_tree.heading('position', text='坐标')
        self.task_tree.heading('time', text='执行时间')
        self.task_tree.heading('countdown', text='倒计时')
        self.task_tree.heading('status', text='状态')
        
        # 设置列宽
        self.task_tree.column('id', width=120)
        self.task_tree.column('click_type', width=50)
        self.task_tree.column('position', width=80)
        self.task_tree.column('time', width=150)
        self.task_tree.column('countdown', width=100)
        self.task_tree.column('status', width=60)
        
        # 配置标签颜色
        self.task_tree.tag_configure('warning', foreground='#FF5555')  # 亮红色
        self.task_tree.tag_configure('normal', foreground='white')     # 白色
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(task_frame, orient=tk.VERTICAL, command=self.task_tree.yview)
        self.task_tree.configure(yscrollcommand=scrollbar.set)
        
        self.task_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # === 控制按钮区域 ===
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=3, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="立即执行", command=self._execute_now).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(control_frame, text="删除选中任务", command=self._delete_selected_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="清空所有任务", command=self._clear_all_tasks).pack(side=tk.LEFT, padx=5)
        
        # 状态标签
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(control_frame, textvariable=self.status_var, foreground="blue").pack(side=tk.RIGHT)
    
    def _get_mouse_position(self) -> None:
        """获取当前鼠标位置"""
        pos = self.executor.get_mouse_position()
        if pos:
            self.x_var.set(str(pos[0]))
            self.y_var.set(str(pos[1]))
            self.status_var.set(f"已获取鼠标位置: ({pos[0]}, {pos[1]})")
            logger.info(f"获取鼠标位置: {pos}")
        else:
            messagebox.showerror("错误", "无法获取鼠标位置")
    
    def _show_coordinate_picker(self) -> None:
        """显示坐标选择器"""
        def on_selected(x, y):
            self.x_var.set(str(x))
            self.y_var.set(str(y))
            self.status_var.set(f"已选择坐标: ({x}, {y})")
        
        picker = CoordinatePicker(on_selected)
        picker.show(self.root)
    
    def _add_delay_task(self) -> None:
        """添加延迟执行任务"""
        try:
            x = int(self.x_var.get())
            y = int(self.y_var.get())
            delay_sec = float(self.delay_sec_var.get())
            delay_ms = int(self.delay_ms_var.get())
            click_type = self.click_type_var.get()
            
            # 计算总延迟（秒）
            total_delay = delay_sec + (delay_ms / 1000.0)
            
            if total_delay <= 0:
                messagebox.showerror("错误", "延迟时间必须大于0")
                return
            
            # 计算执行时间（精确到微秒）
            execute_time = datetime.now() + timedelta(seconds=total_delay)
            
            # 添加任务
            task = self.task_manager.add_task(x, y, execute_time, click_type)
            
            self._refresh_task_list()
            click_type_cn = "双击" if click_type == "double" else "单击"
            self.status_var.set(f"已添加任务: {total_delay:.3f}秒后{click_type_cn} ({x}, {y})")
            logger.info(f"添加延迟任务: {task.id}")
            
        except ValueError as e:
            messagebox.showerror("错误", "请输入有效的数字")
            logger.error(f"输入错误: {e}")
    
    def _add_specific_task(self) -> None:
        """添加指定时间执行任务"""
        try:
            x = int(self.x_var.get())
            y = int(self.y_var.get())
            hour = int(self.hour_var.get())
            minute = int(self.minute_var.get())
            second = int(self.second_var.get())
            millisecond = int(self.millisecond_var.get())
            click_type = self.click_type_var.get()
            
            # 构建执行时间（包含毫秒）
            now = datetime.now()
            microsecond = millisecond * 1000  # 毫秒转微秒
            execute_time = now.replace(
                hour=hour, 
                minute=minute, 
                second=second, 
                microsecond=microsecond
            )
            
            # 如果时间已过，设置为明天
            if execute_time <= now:
                execute_time += timedelta(days=1)
            
            # 添加任务
            task = self.task_manager.add_task(x, y, execute_time, click_type)
            
            self._refresh_task_list()
            time_str = execute_time.strftime("%H:%M:%S.%f")[:-3]  # 显示到毫秒
            click_type_cn = "双击" if click_type == "double" else "单击"
            self.status_var.set(f"已添加任务: {time_str} {click_type_cn} ({x}, {y})")
            logger.info(f"添加定时任务: {task.id}")
            
        except ValueError as e:
            messagebox.showerror("错误", "请输入有效的数字")
            logger.error(f"输入错误: {e}")
    
    def _execute_now(self) -> None:
        """立即执行点击"""
        try:
            x = int(self.x_var.get())
            y = int(self.y_var.get())
            click_type = self.click_type_var.get()
            
            success = self.executor.execute_click(x, y, click_type)
            click_type_cn = "双击" if click_type == "double" else "单击"
            
            if success:
                self.status_var.set(f"已执行{click_type_cn}: ({x}, {y})")
                messagebox.showinfo("成功", f"已在 ({x}, {y}) 位置执行{click_type_cn}")
            else:
                messagebox.showerror("错误", f"{click_type_cn}执行失败")
                
        except ValueError:
            messagebox.showerror("错误", "请输入有效的坐标")
    
    def _execute_click(self, x: int, y: int, click_type: str) -> bool:
        """
        执行点击（由任务管理器调用）
        
        Args:
            x: X 坐标
            y: Y 坐标
            click_type: 点击类型
            
        Returns:
            bool: 执行成功返回 True
        """
        success = self.executor.execute_click(x, y, click_type)
        
        # 在主线程中更新UI
        click_type_cn = "双击" if click_type == "double" else "单击"
        self.root.after(0, self._refresh_task_list)
        self.root.after(0, lambda: self.status_var.set(f"已自动{click_type_cn}: ({x}, {y})"))
        
        return success
    
    def _delete_selected_task(self) -> None:
        """删除选中的任务"""
        selection = self.task_tree.selection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要删除的任务")
            return
        
        # 获取选中的任务ID
        item = self.task_tree.item(selection[0])
        task_id = item['values'][0]
        
        # 删除任务
        if self.task_manager.remove_task(task_id):
            self._refresh_task_list()
            self.status_var.set(f"已删除任务: {task_id}")
        else:
            messagebox.showerror("错误", "删除任务失败")
    
    def _clear_all_tasks(self) -> None:
        """清空所有任务"""
        if messagebox.askyesno("确认", "确定要清空所有任务吗？"):
            self.task_manager.clear_all_tasks()
            self._refresh_task_list()
            self.status_var.set("已清空所有任务")
    
    def _format_countdown(self, seconds: float) -> str:
        """
        格式化倒计时显示
        
        Args:
            seconds: 剩余秒数
            
        Returns:
            str: 格式化的倒计时字符串 HH:MM:SS.mmm
        """
        if seconds < 0:
            return "00:00:00.000"
        
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
    
    def _refresh_task_list(self) -> None:
        """刷新任务列表显示（包含倒计时）"""
        # 清空现有列表
        for item in self.task_tree.get_children():
            self.task_tree.delete(item)
        
        # 添加所有任务
        tasks = self.task_manager.get_all_tasks()
        now = datetime.now()
        
        for task in tasks:
            execute_time = datetime.fromisoformat(task.execute_time)
            time_str = execute_time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]  # 显示到毫秒
            
            # 点击类型翻译
            click_type_cn = "双击" if task.click_type == "double" else "单击"
            
            # 状态翻译
            status_map = {
                'pending': '待执行',
                'completed': '已完成',
                'cancelled': '已取消',
                'failed': '失败'
            }
            status = status_map.get(task.status, task.status)
            
            # 计算倒计时
            if task.status == 'pending':
                remaining = (execute_time - now).total_seconds()
                countdown_str = self._format_countdown(remaining)
                
                # 根据剩余时间设置标签（颜色）
                tag = 'warning' if remaining <= 5.0 else 'normal'
            else:
                countdown_str = "-"
                tag = 'normal'
            
            self.task_tree.insert('', tk.END, values=(
                task.id,
                click_type_cn,
                f"({task.x}, {task.y})",
                time_str,
                countdown_str,
                status
            ), tags=(tag,))
    
    def _schedule_refresh(self) -> None:
        """定时刷新任务列表（100ms刷新一次以更新倒计时）"""
        self._refresh_task_list()
        # 每100毫秒刷新一次
        self.root.after(100, self._schedule_refresh)


def main():
    """主函数"""
    root = tk.Tk()
    app = AutoClickApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
