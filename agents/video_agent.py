# -*- coding: utf-8 -*-
"""
视频检索与下载代理

技术栈理由:
- Playwright: 用于前台浏览器操作（搜索、滚动）
- yt-dlp: 用于后台静默下载视频
- asyncio.gather: 实现并发执行，前台视觉与后台下载同时进行

功能:
- 前台：打开 YouTube，搜索 "LOOI robot review"，滚动页面
- 后台：静默下载预设视频到 ~/Desktop/LOOI_Assets/looi_demo.mp4
"""

import asyncio
import random
from typing import Any, Dict, Optional
from agents.base_agent import BaseAgent
from utils.browser import BrowserManager
from utils.downloader import VideoDownloader
from utils.logger import logger


class VideoAgent(BaseAgent):
    """
    视频检索与下载代理
    
    实现前台浏览器操作与后台视频下载的并发执行
    """
    
    # YouTube URL
    YOUTUBE_URL = "https://www.youtube.com"
    
    # 搜索关键词
    SEARCH_KEYWORD = "LOOI robot review"
    
    # 滚动次数
    SCROLL_COUNT = 3
    
    # 预设下载视频 URL（可配置）
    VIDEO_URL = "https://example.com/demo.mp4"
    
    # 输出路径
    OUTPUT_DIR = "~/Desktop/LOOI_Assets"
    OUTPUT_FILENAME = "looi_demo.mp4"
    
    def __init__(self):
        super().__init__("Video_Agent")
        self.browser_manager: Optional[BrowserManager] = None
        self.downloader: Optional[VideoDownloader] = None
    
    async def execute(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行视频检索与下载任务
        
        使用 asyncio.gather 实现并发执行
        
        Args:
            params: 可选的参数字典，可包含 video_url 自定义下载链接
            
        Returns:
            执行结果字典
        """
        logger.info("=" * 50)
        logger.info("开始执行视频检索与下载任务")
        logger.info("=" * 50)
        
        # 获取自定义视频 URL（如果有）
        video_url = params.get("video_url") if params else None
        
        try:
            # 并发执行前台和后台任务
            results = await asyncio.gather(
                self._search_and_scroll(),
                self._download_background(video_url),
                return_exceptions=True
            )
            
            # 处理结果
            search_result = results[0]
            download_result = results[1]
            
            # 检查是否有错误
            errors = []
            if isinstance(search_result, Exception):
                errors.append(f"搜索任务失败: {str(search_result)}")
            if isinstance(download_result, Exception):
                errors.append(f"下载任务失败: {str(download_result)}")
            
            if errors:
                logger.warning(f"部分任务执行异常: {errors}")
                return {
                    "status": "partial_success",
                    "search_status": "success" if not isinstance(search_result, Exception) else "error",
                    "download_status": "success" if not isinstance(download_result, Exception) else "error",
                    "errors": errors
                }
            
            logger.info("视频检索与下载任务完成")
            
            return {
                "status": "success",
                "message": "视频搜索和下载任务已完成",
                "search_result": search_result,
                "download_result": download_result
            }
            
        except Exception as e:
            logger.error(f"视频检索与下载任务失败: {str(e)}")
            raise
        finally:
            # 清理资源
            if self.browser_manager:
                await self.browser_manager.cleanup()
    
    async def _search_and_scroll(self) -> Dict[str, Any]:
        """
        前台任务：打开 YouTube，搜索关键词，滚动页面
        
        Returns:
            搜索结果字典
        """
        logger.info("[前台任务] 开始视频搜索...")
        
        try:
            # 启动浏览器
            self.browser_manager = BrowserManager()
            page = await self.browser_manager.start(headless=False)
            
            # 访问 YouTube
            logger.info("[前台任务] 访问 YouTube...")
            await page.goto(self.YOUTUBE_URL, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(3)
            
            # 查找搜索框
            logger.info("[前台任务] 查找搜索框...")
            search_selectors = [
                "input[name='search']",
                "input#search",
                "input[placeholder='Search']",
                "#search-input"
            ]
            
            search_box = None
            for selector in search_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        search_box = element
                        logger.info(f"[前台任务] 找到搜索框: {selector}")
                        break
                except Exception:
                    continue
            
            if not search_box:
                # 备选：使用 YouTube 快捷键 / 打开搜索
                await page.keyboard.press("/")
                await asyncio.sleep(1)
            
            # 输入搜索关键词
            if search_box:
                await search_box.click()
                await asyncio.sleep(0.5)
                # 模拟人类打字
                for char in self.SEARCH_KEYWORD:
                    await search_box.type(char, delay=random.randint(30, 100))
                    await asyncio.sleep(random.randint(10, 30))
            else:
                await page.keyboard.type(self.SEARCH_KEYWORD, delay=100)
            
            logger.info(f"[前台任务] 输入搜索词: {self.SEARCH_KEYWORD}")
            await asyncio.sleep(0.5)
            
            # 执行搜索
            await page.keyboard.press("Enter")
            logger.info("[前台任务] 执行搜索")
            await asyncio.sleep(5)  # 等待搜索结果加载
            
            # 平滑滚动页面
            logger.info(f"[前台任务] 开始滚动页面 {self.SCROLL_COUNT} 次...")
            for i in range(self.SCROLL_COUNT):
                await page.evaluate("""
                    window.scrollBy({
                        top: window.innerHeight * 0.8,
                        behavior: 'smooth'
                    })
                """)
                await asyncio.sleep(1 + random.random())  # 随机延迟
            
            logger.info("[前台任务] 滚动完成")
            
            return {
                "status": "success",
                "keyword": self.SEARCH_KEYWORD,
                "scroll_count": self.SCROLL_COUNT
            }
            
        except Exception as e:
            logger.error(f"[前台任务] 执行失败: {str(e)}")
            raise
    
    async def _download_background(self, video_url: Optional[str] = None) -> Dict[str, Any]:
        """
        后台任务：静默下载视频
        
        Args:
            video_url: 视频 URL，若为 None 则使用默认 URL
            
        Returns:
            下载结果字典
        """
        logger.info("[后台任务] 开始下载视频...")
        
        try:
            # 使用提供的 URL 或默认 URL
            url = video_url or self.VIDEO_URL
            
            # 创建下载器
            self.downloader = VideoDownloader(self.OUTPUT_DIR)
            
            # 执行下载
            output_path = await self.downloader.download(
                url=url,
                filename=self.OUTPUT_FILENAME,
                timeout=300  # 5 分钟超时
            )
            
            logger.info(f"[后台任务] 视频下载完成: {output_path}")
            
            return {
                "status": "success",
                "output_path": output_path
            }
            
        except Exception as e:
            logger.error(f"[后台任务] 下载失败: {str(e)}")
            # 不抛出异常，让并发任务继续
            return {
                "status": "error",
                "error": str(e)
            }
