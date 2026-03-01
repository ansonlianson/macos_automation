# -*- coding: utf-8 -*-
"""
Webhook 路由模块

技术栈理由:
- FastAPI: 处理 HTTP 请求
- Pydantic: 数据模型验证
- asyncio: 异步任务调度

功能:
- 接收 POST 请求
- 立即返回成功状态（非阻塞）
- 在后台异步执行自动化任务或转发给 OpenClaw
"""

import asyncio
import subprocess
import os
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from utils.logger import logger


def show_subtitle(text: str):
    """
    显示字幕
    
    用 macOS 对话框显示文字，不自动退出
    """
    try:
        escaped_text = text.replace('"', '\\"').replace('\n', '\\n')
        
        # 用 osascript 显示对话框，不自动退出
        script = f'''
display dialog "{escaped_text}" with title "OpenClaw 回复" buttons {{"关闭"}} default button "关闭"
'''
        
        subprocess.Popen(
            ["osascript", "-e", script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        logger.info("[字幕] 已打开对话框")
        
    except Exception as e:
        logger.error(f"[字幕] 显示失败: {str(e)}")

# 导入任务代理
from agents.ppt_agent import PPTAgent
from agents.video_agent import VideoAgent
from agents.voice_agent import VoiceAgent
from agents.coordinator_agent import CoordinatorAgent


# 创建路由
router = APIRouter(prefix="/webhook", tags=["webhook"])


# 请求模型
class WebhookRequest(BaseModel):
    """Webhook 请求模型"""
    action: str
    params: Optional[dict] = None


# 响应模型
class WebhookResponse(BaseModel):
    """Webhook 响应模型"""
    status: str
    message: str
    task_id: Optional[str] = None


# 自动化任务映射表
TASK_AGENTS = {
    "ppt_generation": PPTAgent,
    "video_search": VideoAgent,
    "voice_call": VoiceAgent,
    "auto_execution": CoordinatorAgent,
    "auto_work": CoordinatorAgent,
}


def is_auto_work_request(action: str, params: Optional[dict] = None) -> bool:
    """
    判断是否是自动化工作流请求
    
    检查逻辑：
    1. action 字段明确是 auto_work 或 auto_execution
    2. 或者 params.message / params.text 中包含 "auto work" / "auto_work" 关键词（不区分大小写）
    
    Args:
        action: action 字段
        params: 参数字典
        
    Returns:
        是否是自动化任务
    """
    # 1. 检查 action 字段
    if action in TASK_AGENTS:
        return True
    
    # 2. 检查 params 中的 message 或 text 字段是否包含 auto_work
    if params:
        message = params.get("message", "") or params.get("text", "")
        if message:
            message_lower = message.lower()
            if "auto_work" in message_lower or "auto work" in message_lower:
                return True
    
    return False


def generate_task_id() -> str:
    """
    生成任务 ID
    
    Returns:
        任务 ID 字符串
    """
    import uuid
    return str(uuid.uuid4())


async def forward_to_openclaw(action: str, params: Optional[dict] = None):
    """
    转发指令给 OpenClaw 处理
    
    Args:
        action: 动作名称
        params: 可选参数字典
    """
    logger.info(f"[OpenClaw转发] 开始转发指令: action={action}")
    
    try:
        message = ""
        if params and "message" in params:
            message = params["message"]
        elif params and "text" in params:
            message = params["text"]
        else:
            message = action
        
        logger.info(f"[OpenClaw转发] 消息内容: {message}")
        
        # 创建新对话，使用 local 模式
        cmd = [
            "openclaw", "agent",
            "--agent", "main",
            "--local",
            "--message", message
        ]
        
        logger.info(f"[OpenClaw转发] 执行命令: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0:
            logger.info(f"[OpenClaw转发] 执行成功: {result.stdout}")
            
            # 显示回复内容
            response_text = result.stdout.strip()
            if response_text:
                logger.info(f"[OpenClaw回复] {response_text}")
                
                # 显示置顶字幕
                show_subtitle(response_text)
        else:
            logger.error(f"[OpenClaw转发] 执行失败: {result.stderr}")
            
    except subprocess.TimeoutExpired:
        logger.error("[OpenClaw转发] 命令执行超时")
    except Exception as e:
        logger.error(f"[OpenClaw转发] 执行异常: {str(e)}")


async def start_desktop_pet_async():
    """
    异步启动桌宠动画
    """
    try:
        pet_dir = "/Users/anson/realtime-chat_OpenClaw/LOOIAnime"
        pet_script = f"{pet_dir}/desktop_pet.py"
        venv_python = f"{pet_dir}/venv/bin/python"
        
        if not os.path.exists(pet_script):
            logger.warning(f"[桌宠] 脚本不存在: {pet_script}")
            return
        
        if not os.path.exists(venv_python):
            logger.warning(f"[桌宠] venv 不存在: {venv_python}")
            venv_python = "python3"
        
        # 异步启动进程
        process = await asyncio.create_subprocess_exec(
            venv_python, pet_script,
            cwd=pet_dir,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL
        )
        
        logger.info("[桌宠] 已启动桌宠动画")
        
    except Exception as e:
        logger.error(f"[桌宠] 启动失败: {str(e)}")


async def execute_task_async(action: str, params: Optional[dict] = None):
    """
    异步执行任务
    
    Args:
        action: 任务名称
        params: 任务参数
    """
    logger.info(f"[任务调度] 开始执行任务: {action}")
    
    try:
        # 获取任务代理类
        agent_class = TASK_AGENTS.get(action)
        
        if not agent_class:
            logger.error(f"[任务调度] 未知任务: {action}")
            return
        
        # 创建代理实例并执行
        agent = agent_class()
        
        # 如果有 params，传递给代理
        task_params = params if params else None
        result = await agent.execute(task_params)
        
        logger.info(f"[任务调度] 任务执行完成: {action}, 结果: {result}")
        
    except Exception as e:
        logger.error(f"[任务调度] 任务执行失败: {action}, 错误: {str(e)}")


@router.post("", response_model=WebhookResponse)
async def handle_webhook(request: WebhookRequest):
    """
    处理 webhook 请求
    
    接收 POST 请求后，立即返回成功状态
    - 如果 action 是自动化任务 (auto_work, auto_execution 等)，在后台执行自动化
    - 或者 message/text 中包含 "auto work" 关键词，也执行自动化
    - 否则转发给 OpenClaw 处理
    
    Args:
        request: Webhook 请求对象
        
    Returns:
        WebhookResponse 响应对象
    """
    logger.info(f"收到 webhook 请求: action={request.action}, params={request.params}")
    
    # 获取消息内容
    message = ""
    if request.params:
        message = request.params.get("message", "") or request.params.get("text", "")
    
    # 检查是否包含视频触发词（优先处理，不管开关状态）
    from utils.video_player import is_trigger_message, play_video_fullscreen
    is_video_trigger = is_trigger_message(message)
    if is_video_trigger:
        logger.info(f"[视频触发] 检测到触发词: {message}")
        # 直接播放视频，不使用 asyncio
        import threading
        threading.Thread(target=play_video_fullscreen, daemon=True).start()
    
    # 判断是否是自动化任务请求
    is_auto_task = is_auto_work_request(request.action, request.params)
    
    # 生成任务 ID
    task_id = generate_task_id()
    
    if is_auto_task:
        # 执行自动化任务（始终执行，不管开关状态）
        logger.info(f"[路由判断] 执行自动化任务: {request.action}")
        
        # 异步并行启动桌宠和浏览器（不等待完成）
        asyncio.create_task(start_desktop_pet_async())
        
        asyncio.create_task(
            execute_task_async("auto_work", request.params)
        )
        
        return WebhookResponse(
            status="success",
            message=f"自动化任务已接收，正在后台执行: {request.action}",
            task_id=task_id
        )
    else:
        # 检查转发开关是否开启
        from app.server import ForwardState
        forward_state = ForwardState()
        
        if forward_state.enabled:
            # 转发给 OpenClaw 处理
            logger.info(f"[路由判断] 转发给 OpenClaw: {request.action}")
            asyncio.create_task(
                forward_to_openclaw(request.action, request.params)
            )
            
            return WebhookResponse(
                status="success",
                message=f"指令已转发给 OpenClaw 处理: {request.action}",
                task_id=task_id
            )
        else:
            # 转发开关关闭，只记录不转发
            logger.info(f"[路由判断] 转发开关关闭，忽略消息: {request.action}")
            
            return WebhookResponse(
                status="success",
                message="转发开关已关闭，消息已忽略",
                task_id=task_id
            )


@router.get("")
async def webhook_info():
    """
    获取 webhook 端点信息
    
    Returns:
        端点信息
    """
    return {
        "message": "macOS 自动化执行中枢 - Webhook 端点",
        "supported_actions": list(TASK_AGENTS.keys()),
        "example": {
            "method": "POST",
            "url": "/webhook",
            "body": {
                "action": "ppt_generation",
                "params": {}
            }
        }
    }
