# -*- coding: utf-8 -*-
"""
日志配置模块

技术栈理由:
- Python 内置 logging 模块，无需额外依赖
- 支持多级别日志 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- 支持输出到控制台和文件
- 可配置格式和时间戳
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
LOG_DIR = PROJECT_ROOT / "logs"

# 确保日志目录存在
LOG_DIR.mkdir(exist_ok=True)


def setup_logger(name: str = "macos_automation") -> logging.Logger:
    """
    配置并返回日志记录器
    
    Args:
        name: 日志记录器名称
        
    Returns:
        配置好的 Logger 实例
    """
    logger = logging.getLogger(name)
    
    # 避免重复添加 handler
    if logger.handlers:
        return logger
    
    logger.setLevel(logging.DEBUG)
    
    # 控制台 Handler - INFO 级别
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    
    # 文件 Handler - DEBUG 级别，使用 RotatingFileHandler
    file_handler = RotatingFileHandler(
        LOG_DIR / "automation.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


# 默认日志记录器
logger = setup_logger()
