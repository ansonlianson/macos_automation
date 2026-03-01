# -*- coding: utf-8 -*-
"""
Web 服务器配置模块

技术栈理由:
- FastAPI: 轻量级、高性能、支持异步
- uvicorn: ASGI 服务器
- Pydantic: 数据验证

功能:
- 配置 CORS 允许跨域
- 异常处理中间件
- 健康检查端点
- 转发开关状态管理
"""

import threading
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from utils.logger import logger


class ForwardStateRequest(BaseModel):
    enabled: bool


class ForwardState:
    """转发状态管理"""
    _instance = None
    _lock = threading.Lock()
    _enabled = False
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    @property
    def enabled(self) -> bool:
        return self._enabled
    
    @enabled.setter
    def enabled(self, value: bool):
        self._enabled = value
        logger.info(f"[转发开关] {'开启' if value else '关闭'}")


def create_app() -> FastAPI:
    """
    创建并配置 FastAPI 应用
    
    Returns:
        配置好的 FastAPI 实例
    """
    # 创建 FastAPI 应用
    app = FastAPI(
        title="macOS 自动化执行中枢",
        description="接收移动端请求，执行自动化任务的 Web 服务器",
        version="1.0.0"
    )
    
    # 转发状态
    forward_state = ForwardState()
    
    # 配置 CORS 中间件，允许跨域访问
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 允许所有来源
        allow_credentials=True,
        allow_methods=["*"],  # 允许所有方法
        allow_headers=["*"],  # 允许所有请求头
    )
    
    # 全局异常处理
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"全局异常: {str(exc)}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": "服务器内部错误",
                "detail": str(exc)
            }
        )
    
    # 健康检查端点
    @app.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "service": "macOS 自动化执行中枢"
        }
    
    # 转发开关状态
    @app.get("/forward-state")
    async def get_forward_state():
        return {"enabled": forward_state.enabled}
    
    @app.post("/forward-state")
    async def set_forward_state(request: ForwardStateRequest):
        forward_state.enabled = request.enabled
        return {"enabled": forward_state.enabled, "message": f"转发已{'开启' if request.enabled else '关闭'}"}
    
    # GUI 控制页面
    @app.get("/", response_class=HTMLResponse)
    async def control_panel():
        return '''<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LOOI 控制面板</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            text-align: center;
            max-width: 400px;
            width: 100%;
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 24px;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        .switch-container {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 15px;
            margin-bottom: 30px;
        }
        .switch {
            position: relative;
            width: 80px;
            height: 40px;
        }
        .switch input {
            opacity: 0;
            width: 0;
            height: 0;
        }
        .slider {
            position: absolute;
            cursor: pointer;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: #ccc;
            transition: 0.4s;
            border-radius: 40px;
        }
        .slider:before {
            position: absolute;
            content: "";
            height: 32px;
            width: 32px;
            left: 4px;
            bottom: 4px;
            background-color: white;
            transition: 0.4s;
            border-radius: 50%;
        }
        input:checked + .slider {
            background-color: #4CAF50;
        }
        input:checked + .slider:before {
            transform: translateX(40px);
        }
        .status {
            font-size: 16px;
            font-weight: bold;
            color: #666;
        }
        .status.on { color: #4CAF50; }
        .status.off { color: #999; }
        .info {
            background: #f5f5f5;
            border-radius: 10px;
            padding: 15px;
            margin-top: 20px;
            text-align: left;
            font-size: 13px;
            color: #666;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 LOOI 控制面板</h1>
        <p class="subtitle">自动化中枢转发开关</p>
        
        <div class="switch-container">
            <label class="switch">
                <input type="checkbox" id="toggle" onchange="toggleForward()">
                <span class="slider"></span>
            </label>
            <span class="status off" id="statusText">关闭</span>
        </div>
        
        <div class="info">
            <strong>说明：</strong><br>
            • 关闭：只监听消息，收到"auto work"时触发自动化<br>
            • 开启：将消息转发给 OpenClaw 进行对话
        </div>
    </div>
    
    <script>
        async function updateStatus() {
            try {
                const resp = await fetch('/forward-state');
                const data = await resp.json();
                document.getElementById('toggle').checked = data.enabled;
                updateText(data.enabled);
            } catch(e) { console.error(e); }
        }
        
        function updateText(enabled) {
            const text = document.getElementById('statusText');
            text.textContent = enabled ? '开启' : '关闭';
            text.className = 'status ' + (enabled ? 'on' : 'off');
        }
        
        async function toggleForward() {
            const enabled = document.getElementById('toggle').checked;
            updateText(enabled);
            try {
                await fetch('/forward-state', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({enabled})
                });
            } catch(e) { console.error(e); }
        }
        
        updateStatus();
    </script>
</body>
</html>'''
    
    # 保存引用供其他模块使用
    app.state.forward_state = forward_state
    
    logger.info("FastAPI 应用配置完成")
    
    return app


def get_app() -> FastAPI:
    """
    获取 FastAPI 应用的工厂函数
    
    Returns:
        FastAPI 实例
    """
    return create_app()
