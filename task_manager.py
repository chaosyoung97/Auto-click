#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
任务管理模块
负责管理定时点击任务的调度和执行
"""

import json
import logging
import threading
from datetime import datetime
from typing import List, Dict, Callable, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class ClickTask:
    """点击任务数据类"""
    id: str
    x: int
    y: int
    execute_time: str  # ISO格式时间字符串
    click_type: str = "single"  # "single" 或 "double"
    status: str = "pending"  # pending, completed, cancelled, failed
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ClickTask':
        """从字典创建任务"""
        return cls(**data)
    
    def get_execute_datetime(self) -> datetime:
        """获取执行时间的 datetime 对象"""
        return datetime.fromisoformat(self.execute_time)
    
    def is_due(self) -> bool:
        """检查任务是否到期"""
        return datetime.now() >= self.get_execute_datetime()


class TaskManager:
    """任务管理器"""
    
    def __init__(self, config_file: str = "config.json"):
        """
        初始化任务管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = Path(config_file)
        self.tasks: List[ClickTask] = []
        self.timers: Dict[str, threading.Timer] = {}
        self.task_callback: Optional[Callable] = None
        self._load_tasks()
        self._schedule_existing_tasks()
    
    def _load_tasks(self) -> None:
        """从配置文件加载任务"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    tasks_data = data.get('tasks', [])
                    self.tasks = [ClickTask.from_dict(t) for t in tasks_data]
                    logger.info(f"已加载 {len(self.tasks)} 个任务")
            else:
                logger.info("配置文件不存在，创建新配置")
                self._save_tasks()
        except Exception as e:
            logger.error(f"加载任务失败: {e}")
            self.tasks = []
    
    def _save_tasks(self) -> None:
        """保存任务到配置文件"""
        try:
            data = {
                'tasks': [task.to_dict() for task in self.tasks],
                'last_updated': datetime.now().isoformat()
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info("任务已保存")
        except Exception as e:
            logger.error(f"保存任务失败: {e}")
    
    def _schedule_existing_tasks(self) -> None:
        """为已存在的待执行任务设置定时器"""
        for task in self.tasks:
            if task.status == "pending":
                self._schedule_task(task)
    
    def _schedule_task(self, task: ClickTask) -> None:
        """
        为任务设置定时器
        
        Args:
            task: 要调度的任务
        """
        execute_time = task.get_execute_datetime()
        now = datetime.now()
        
        if execute_time <= now:
            # 如果时间已过，立即执行
            logger.warning(f"任务 {task.id} 的执行时间已过，立即执行")
            self._execute_task(task)
        else:
            # 计算延迟时间（秒）
            delay = (execute_time - now).total_seconds()
            
            # 创建定时器
            timer = threading.Timer(delay, self._execute_task, args=[task])
            timer.daemon = True
            timer.start()
            
            self.timers[task.id] = timer
            logger.info(f"任务 {task.id} 已调度，将在 {delay:.1f} 秒后执行")
    
    def _execute_task(self, task: ClickTask) -> None:
        """
        执行任务
        
        Args:
            task: 要执行的任务
        """
        logger.info(f"执行任务 {task.id}: {task.click_type} 点击 ({task.x}, {task.y})")
        
        # 调用回调函数（由主应用设置）
        if self.task_callback:
            success = self.task_callback(task.x, task.y, task.click_type)
            if success:
                task.status = "completed"
                logger.info(f"任务 {task.id} 执行成功")
            else:
                task.status = "failed"
                logger.error(f"任务 {task.id} 执行失败")
        else:
            logger.warning("未设置任务回调函数")
            task.status = "failed"
        
        # 清理定时器
        if task.id in self.timers:
            del self.timers[task.id]
        
        # 保存更新
        self._save_tasks()
    
    def add_task(self, x: int, y: int, execute_time: datetime, click_type: str = "single") -> ClickTask:
        """
        添加新任务
        
        Args:
            x: X 坐标
            y: Y 坐标
            execute_time: 执行时间
            click_type: 点击类型，"single" 或 "double"
            
        Returns:
            ClickTask: 创建的任务对象
        """
        # 生成任务ID
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        # 创建任务
        task = ClickTask(
            id=task_id,
            x=x,
            y=y,
            execute_time=execute_time.isoformat(),
            click_type=click_type
        )
        
        # 添加到任务列表
        self.tasks.append(task)
        
        # 调度任务
        self._schedule_task(task)
        
        # 保存
        self._save_tasks()
        
        logger.info(f"已添加任务 {task_id}")
        return task
    
    def remove_task(self, task_id: str) -> bool:
        """
        删除任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 删除成功返回 True
        """
        # 取消定时器
        if task_id in self.timers:
            self.timers[task_id].cancel()
            del self.timers[task_id]
        
        # 从列表中移除
        original_length = len(self.tasks)
        self.tasks = [t for t in self.tasks if t.id != task_id]
        
        if len(self.tasks) < original_length:
            self._save_tasks()
            logger.info(f"已删除任务 {task_id}")
            return True
        else:
            logger.warning(f"未找到任务 {task_id}")
            return False
    
    def clear_all_tasks(self) -> None:
        """清空所有任务"""
        # 取消所有定时器
        for timer in self.timers.values():
            timer.cancel()
        self.timers.clear()
        
        # 清空任务列表
        self.tasks.clear()
        
        # 保存
        self._save_tasks()
        logger.info("已清空所有任务")
    
    def get_pending_tasks(self) -> List[ClickTask]:
        """获取所有待执行的任务"""
        return [t for t in self.tasks if t.status == "pending"]
    
    def get_all_tasks(self) -> List[ClickTask]:
        """获取所有任务"""
        return self.tasks.copy()
    
    def set_task_callback(self, callback: Callable[[int, int, str], bool]) -> None:
        """
        设置任务执行回调函数
        
        Args:
            callback: 回调函数，接收 (x, y, click_type) 参数，返回执行是否成功
        """
        self.task_callback = callback
        logger.info("已设置任务回调函数")


# 测试代码
if __name__ == "__main__":
    from datetime import timedelta
    
    # 配置日志
    logging.basicConfig(level=logging.INFO)
    
    # 创建任务管理器
    manager = TaskManager("test_config.json")
    
    # 设置回调函数
    def test_callback(x, y):
        print(f"模拟点击: ({x}, {y})")
        return True
    
    manager.set_task_callback(test_callback)
    
    # 添加测试任务（5秒后执行）
    future_time = datetime.now() + timedelta(seconds=5)
    task = manager.add_task(100, 200, future_time)
    print(f"已添加任务: {task.id}")
    
    # 显示所有任务
    print(f"待执行任务数: {len(manager.get_pending_tasks())}")
