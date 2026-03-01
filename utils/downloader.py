# -*- coding: utf-8 -*-
"""
视频下载工具封装模块

技术栈理由:
- yt-dlp: 功能强大的命令行视频下载工具
- 支持 YouTube 等 1700+ 视频网站
- 占用资源少，支持后台静默下载
- 提供丰富的下载选项和错误处理
"""

import asyncio
import os
import subprocess
from pathlib import Path
from typing import Optional
from utils.logger import logger


class VideoDownloader:
    """
    视频下载器
    
    负责在后台静默下载视频
    提供异常处理和进度跟踪
    """
    
    def __init__(self, output_dir: str = "~/Desktop/LOOI_Assets"):
        self.output_dir = Path(output_dir).expanduser()
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.output_path: Optional[Path] = None
    
    async def download(
        self,
        url: str,
        filename: str = "looi_demo.mp4",
        timeout: int = 300
    ) -> str:
        """
        异步下载视频
        
        Args:
            url: 视频 URL
            filename: 保存的文件名
            timeout: 超时时间（秒）
            
        Returns:
            下载文件的绝对路径
            
        Raises:
            Exception: 下载失败时抛出
        """
        self.output_path = self.output_dir / filename
        
        # 构建 yt-dlp 命令
        cmd = [
            "yt-dlp",
            "-f", "best[height<=720]",  # 限制分辨率以减小体积
            "-o", str(self.output_path),
            "--no-playlist",
            "--no-warnings",
            url
        ]
        
        logger.info(f"开始下载视频: {url}")
        logger.info(f"保存路径: {self.output_path}")
        
        try:
            # 在子进程中运行下载命令
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            # 等待下载完成，设置超时
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )
                
                if process.returncode == 0:
                    logger.info(f"视频下载成功: {self.output_path}")
                    return str(self.output_path)
                else:
                    error_msg = stderr.decode() if stderr else "未知错误"
                    raise Exception(f"下载失败: {error_msg}")
                    
            except asyncio.TimeoutError:
                logger.error(f"下载超时（{timeout}秒）")
                process.kill()
                raise Exception(f"下载超时（{timeout}秒）")
                
        except FileNotFoundError:
            logger.error("yt-dlp 未安装，请运行: pip install yt-dlp")
            raise Exception("yt-dlp 未安装")
        except Exception as e:
            logger.error(f"视频下载失败: {str(e)}")
            raise
    
    def get_output_path(self) -> Optional[str]:
        """
        获取下载文件的路径
        
        Returns:
            文件路径字符串，若未下载则返回 None
        """
        if self.output_path and self.output_path.exists():
            return str(self.output_path)
        return None


async def download_video(
    url: str,
    output_dir: str = "~/Desktop/LOOI_Assets",
    filename: str = "looi_demo.mp4",
    timeout: int = 300
) -> str:
    """
    异步下载视频的便捷函数
    
    Args:
        url: 视频 URL
        output_dir: 输出目录
        filename: 文件名
        timeout: 超时时间
        
    Returns:
        下载文件的路径
    """
    downloader = VideoDownloader(output_dir)
    return await downloader.download(url, filename, timeout)
