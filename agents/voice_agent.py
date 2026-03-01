# -*- coding: utf-8 -*-
"""
系统级语音呼叫代理

技术栈理由:
- subprocess: Python 内置模块，用于执行系统命令
- urllib.parse: Python 内置模块，用于 URL 编码
- 无需额外依赖，直接调用 macOS 系统级能力

功能:
- 使用 URI Scheme 调用 FaceTime
- 无需复杂的 UI 按钮点击
- 直接向预设目标手机号拨打 FaceTime Audio 语音电话
"""

import subprocess
import urllib.parse
from typing import Any, Dict, Optional
from agents.base_agent import BaseAgent
from utils.logger import logger


class VoiceAgent(BaseAgent):
    """
    系统级语音呼叫代理
    
    实现 FaceTime Audio 语音电话拨打
    无需 UI 点击，直接系统级调用
    """
    
    # 默认目标手机号（可配置）
    DEFAULT_PHONE_NUMBER = "+86138****8888"
    
    # FaceTime URI Scheme
    FACETIME_URI = "facetime://"
    
    def __init__(self, phone_number: Optional[str] = None):
        super().__init__("Voice_Agent")
        self.phone_number = phone_number or self.DEFAULT_PHONE_NUMBER
    
    async def execute(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行语音呼叫任务
        
        Args:
            params: 可选的参数字典，可包含 phone_number 自定义电话号码
            
        Returns:
            执行结果字典
        """
        logger.info("=" * 50)
        logger.info("开始执行 FaceTime Audio 语音呼叫任务")
        logger.info("=" * 50)
        
        # 获取自定义电话号码（如果有）
        phone_number = params.get("phone_number") if params else None
        target_number = phone_number or self.phone_number
        
        try:
            # 清理电话号码格式
            cleaned_number = self._clean_phone_number(target_number)
            
            logger.info(f"准备拨打 FaceTime Audio 到: {cleaned_number}")
            
            # 调用 FaceTime
            result = self._call_facetime(cleaned_number)
            
            if result["success"]:
                logger.info("FaceTime Audio 呼叫已发起")
                return {
                    "status": "success",
                    "message": f"FaceTime Audio 呼叫已发起到 {cleaned_number}",
                    "phone_number": cleaned_number
                }
            else:
                logger.error(f"FaceTime Audio 呼叫失败: {result['error']}")
                return {
                    "status": "error",
                    "error": result["error"]
                }
                
        except Exception as e:
            logger.error(f"语音呼叫任务失败: {str(e)}")
            raise
    
    def _clean_phone_number(self, phone_number: str) -> str:
        """
        清理电话号码格式
        
        Args:
            phone_number: 原始电话号码
            
        Returns:
            清理后的电话号码
        """
        # 移除空格和连字符
        cleaned = phone_number.replace(" ", "").replace("-", "")
        
        # 如果是中国手机号，确保以 +86 开头
        if cleaned.startswith("1") and len(cleaned) == 11:
            cleaned = "+86" + cleaned
        
        return cleaned
    
    def _call_facetime(self, phone_number: str) -> Dict[str, Any]:
        """
        调用 FaceTime 拨打语音电话
        
        Args:
            phone_number: 目标电话号码
            
        Returns:
            结果字典
        """
        try:
            # 构建 FaceTime URI
            # facetime://+86138xxxx8888 使用 FaceTime Audio
            facetime_url = f"{self.FACETIME_URI}{urllib.parse.quote(phone_number)}"
            
            logger.info(f"执行命令: open {facetime_url}")
            
            # 使用 open 命令打开 FaceTime URI
            result = subprocess.run(
                ["open", facetime_url],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                return {
                    "success": True,
                    "message": "FaceTime 启动成功"
                }
            else:
                error_msg = result.stderr or "未知错误"
                return {
                    "success": False,
                    "error": error_msg
                }
                
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "命令执行超时"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "未找到 open 命令（macOS 系统）"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def set_phone_number(self, phone_number: str):
        """
        设置目标电话号码
        
        Args:
            phone_number: 新的电话号码
        """
        self.phone_number = phone_number
        logger.info(f"已更新目标电话号码: {phone_number}")
