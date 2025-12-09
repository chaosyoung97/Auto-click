#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cliclick 命令执行模块
负责封装 cliclick 命令并执行屏幕点击操作
"""

import subprocess
import logging
from typing import Tuple, Optional

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ClickExecutor:
    """cliclick 点击执行器"""
    
    def __init__(self, cliclick_path: str = "/opt/homebrew/bin/cliclick"):
        """
        初始化点击执行器
        
        Args:
            cliclick_path: cliclick 可执行文件的路径
        """
        self.cliclick_path = cliclick_path
        self._verify_cliclick()
    
    def _verify_cliclick(self) -> None:
        """验证 cliclick 是否可用"""
        try:
            result = subprocess.run(
                [self.cliclick_path, "-V"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                logger.info(f"cliclick 已找到: {result.stdout.strip()}")
            else:
                logger.warning("cliclick 可能未正确安装")
        except FileNotFoundError:
            logger.error(f"未找到 cliclick: {self.cliclick_path}")
            raise FileNotFoundError(
                f"cliclick 未找到。请确保已安装 cliclick 并位于: {self.cliclick_path}\n"
                "安装方法: brew install cliclick"
            )
        except Exception as e:
            logger.error(f"验证 cliclick 时出错: {e}")
            raise
    
    def click(self, x: int, y: int) -> bool:
        """
        在指定坐标执行点击
        
        Args:
            x: X 坐标
            y: Y 坐标
            
        Returns:
            bool: 执行成功返回 True，失败返回 False
        """
        try:
            # cliclick 命令格式: cliclick c:x,y
            command = [self.cliclick_path, f"c:{x},{y}"]
            command_str = ' '.join(command)
            
            logger.info(f"执行点击: ({x}, {y})")
            logger.info(f"完整命令: {command_str}")
            print(f"\n{'='*60}")
            print(f"执行 cliclick 命令:")
            print(f"  命令: {command_str}")
            print(f"  坐标: ({x}, {y})")
            print(f"{'='*60}\n")
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                logger.info(f"点击成功: ({x}, {y})")
                print(f"✅ 点击执行成功")
                return True
            else:
                logger.error(f"点击失败: {result.stderr}")
                print(f"❌ 点击执行失败: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("点击命令超时")
            print(f"❌ 点击命令超时")
            return False
        except Exception as e:
            logger.error(f"执行点击时出错: {e}")
            print(f"❌ 执行点击时出错: {e}")
            return False
    
    def double_click(self, x: int, y: int) -> bool:
        """
        在指定坐标执行双击
        
        Args:
            x: X 坐标
            y: Y 坐标
            
        Returns:
            bool: 执行成功返回 True，失败返回 False
        """
        try:
            # cliclick 双击命令格式: cliclick dc:x,y
            command = [self.cliclick_path, f"dc:{x},{y}"]
            command_str = ' '.join(command)
            
            logger.info(f"执行双击: ({x}, {y})")
            logger.info(f"完整命令: {command_str}")
            print(f"\n{'='*60}")
            print(f"执行 cliclick 双击命令:")
            print(f"  命令: {command_str}")
            print(f"  坐标: ({x}, {y})")
            print(f"{'='*60}\n")
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                logger.info(f"双击成功: ({x}, {y})")
                print(f"✅ 双击执行成功")
                return True
            else:
                logger.error(f"双击失败: {result.stderr}")
                print(f"❌ 双击执行失败: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("双击命令超时")
            print(f"❌ 双击命令超时")
            return False
        except Exception as e:
            logger.error(f"执行双击时出错: {e}")
            print(f"❌ 执行双击时出错: {e}")
            return False
    
    def get_mouse_position(self) -> Optional[Tuple[int, int]]:
        """
        获取当前鼠标位置
        
        Returns:
            Optional[Tuple[int, int]]: 返回 (x, y) 坐标，失败返回 None
        """
        try:
            # cliclick 获取位置命令: cliclick p
            command = [self.cliclick_path, "p"]
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # 输出格式通常是 "x,y"
                output = result.stdout.strip()
                x, y = map(int, output.split(','))
                logger.info(f"当前鼠标位置: ({x}, {y})")
                return (x, y)
            else:
                logger.error(f"获取鼠标位置失败: {result.stderr}")
                return None
                
        except Exception as e:
            logger.error(f"获取鼠标位置时出错: {e}")
            return None
    
    def execute_click(self, x: int, y: int, click_type: str = "single") -> bool:
        """
        根据点击类型执行点击
        
        Args:
            x: X 坐标
            y: Y 坐标
            click_type: 点击类型，"single" 或 "double"
            
        Returns:
            bool: 执行成功返回 True，失败返回 False
        """
        if click_type == "double":
            return self.double_click(x, y)
        else:
            return self.click(x, y)


# 测试代码
if __name__ == "__main__":
    # 创建执行器实例
    executor = ClickExecutor()
    
    # 测试获取鼠标位置
    pos = executor.get_mouse_position()
    if pos:
        print(f"当前鼠标位置: {pos}")
    
    # 测试点击（注意：这会实际执行点击！）
    # executor.click(100, 100)
