# -*- coding: utf-8 -*-
"""
macOS 端自动化执行中枢 - 主入口

技术栈理由:
- FastAPI: 轻量级 Python Web 框架，原生支持异步 (async/await)，非阻塞响应能力强
- uvicorn: ASGI 服务器，运行 FastAPI 应用
- Python 3.13+: 原生支持 asyncio，无需额外事件循环库

启动指令:
    python main.py

服务地址:
    http://localhost:8080
    健康检查: http://localhost:8080/health
    Webhook: http://localhost:8080/webhook
"""

import sys
import subprocess
import uvicorn
from pathlib import Path


def kill_port_8080():
    """清理占用 8080 端口的进程"""
    try:
        result = subprocess.run(
            ["lsof", "-ti", ":8080"],
            capture_output=True,
            text=True
        )
        if result.stdout.strip():
            pids = result.stdout.strip().split("\n")
            for pid in pids:
                if pid:
                    try:
                        subprocess.run(["kill", "-9", pid], capture_output=True)
                        print(f"已杀死占用 8080 端口的进程: {pid}")
                    except:
                        pass
    except:
        pass


PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.server import create_app
from app.routes.webhook import router as webhook_router
from utils.logger import logger


def main():
    """
    主函数
    
    启动 FastAPI 服务器
    """
    # 清理占用 8080 端口的进程
    kill_port_8080()
    
    logger.info("=" * 60)
    logger.info("macOS 端自动化执行中枢启动中...")
    logger.info("=" * 60)
    
    # 创建 FastAPI 应用
    app = create_app()
    
    # 注册路由
    app.include_router(webhook_router)
    
    # 打印启动信息
    logger.info("服务配置完成")
    logger.info("=" * 60)
    logger.info("启动信息:")
    logger.info("  - 服务地址: http://localhost:8080")
    logger.info("  - 健康检查: http://localhost:8080/health")
    logger.info("  - Webhook 端点: http://localhost:8080/webhook")
    logger.info("=" * 60)
    logger.info("支持的任务:")
    logger.info("  - ppt_generation: PPT 自动化生成")
    logger.info("  - video_search: 视频检索与下载")
    logger.info("  - voice_call: FaceTime Audio 语音呼叫")
    logger.info("=" * 60)
    
    # 启动 uvicorn 服务器
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8080,
        log_level="info",
        access_log=True
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        # 退出时清理端口
        kill_port_8080()
        logger.info("服务已停止")
    except Exception as e:
        logger.error(f"服务启动失败: {str(e)}")
        sys.exit(1)
