# -*- coding: utf-8 -*-
"""
任务执行代理抽象基类

技术栈理由:
- ABC (Abstract Base Class): Python 内置抽象类模块
- 定义统一的接口规范，实现通信层与执行层完全解耦
- 所有具体任务 Agent 都继承此基类
- 支持异步执行和错误处理
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from utils.logger import logger


class BaseAgent(ABC):
    """
    任务执行代理抽象基类
    
    定义所有任务代理的统一接口
    实现通信层与执行层解耦
    """
    
    def __init__(self, name: str):
        """
        初始化代理
        
        Args:
            name: 代理名称
        """
        self.name = name
        self.is_running = False
        self.last_error: Optional[str] = None
    
    @abstractmethod
    async def execute(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行任务
        
        Args:
            params: 任务参数字典
            
        Returns:
            执行结果字典
            
        Raises:
            Exception: 执行失败时抛出
        """
        pass
    
    async def start(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        启动任务执行（包含错误处理）
        
        Args:
            params: 任务参数字典
            
        Returns:
            执行结果字典
        """
        self.is_running = True
        self.last_error = None
        
        logger.info(f"[{self.name}] 开始执行任务...")
        
        try:
            result = await self.execute(params)
            logger.info(f"[{self.name}] 任务执行成功")
            self.is_running = False
            return result
            
        except Exception as e:
            error_msg = str(e)
            self.last_error = error_msg
            self.is_running = False
            logger.error(f"[{self.name}] 任务执行失败: {error_msg}")
            return {
                "status": "error",
                "error": error_msg,
                "agent": self.name
            }
    
    def get_status(self) -> Dict[str, Any]:
        """
        获取代理状态
        
        Returns:
            状态字典
        """
        return {
            "name": self.name,
            "is_running": self.is_running,
            "last_error": self.last_error
        }
