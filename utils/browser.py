# -*- coding: utf-8 -*-
"""
浏览器工具封装模块

使用 Playwright 启动 Chrome，保持登录状态
"""

import asyncio
import os
from typing import Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
from utils.logger import logger


class BrowserManager:
    """
    浏览器管理器
    
    启动 Chrome 并使用用户数据目录保持登录状态
    """
    
    def __init__(self):
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
    
    async def start(self, headless: bool = False) -> Page:
        """
        启动 Chrome 并创建页面
        
        Args:
            headless: 是否以无头模式运行
            
        Returns:
            Playwright Page 对象
            
        Raises:
            Exception: 浏览器启动失败时抛出
        """
        try:
            logger.info("正在初始化 Playwright...")
            self.playwright = await async_playwright().start()
            
            # Chrome 用户数据目录
            user_data_dir = os.path.expanduser("~/Library/Application Support/Google/Chrome")
            
            # 获取屏幕尺寸
            import subprocess
            try:
                screen_size = subprocess.run(
                    ["osascript", "-e", 'tell application "Finder" to get bounds of window of desktop'],
                    capture_output=True, text=True, timeout=5
                )
                if screen_size.returncode == 0:
                    parts = screen_size.stdout.strip().split(", ")
                    screen_width = int(parts[2])
                    screen_height = int(parts[3])
                    logger.info(f"屏幕尺寸: {screen_width}x{screen_height}")
                else:
                    screen_width = 1920
                    screen_height = 1080
            except Exception:
                screen_width = 1920
                screen_height = 1080
            
            # 使用 persistent_context 启动 Chrome，保持登录状态
            logger.info(f"使用 Chrome 用户配置: {user_data_dir}")
            
            self.browser = await self.playwright.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                headless=headless,
                viewport={"width": screen_width, "height": screen_height},
                args=[
                    '--start-maximized',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-infobars',
                    '--no-first-run',
                    '--disable-dev-shm-usage',
                    '--disable-gpu',
                    '--disable-software-rasterizer',
                ]
            )
            logger.info("Chrome 启动成功")
            
            # 获取上下文
            self.context = self.browser
            
            # 创建新页面
            self.page = await self.context.new_page()
            
            # 设置视口大小
            await self.page.set_viewport_size({"width": screen_width, "height": screen_height})
            
            # 最大化窗口
            await self.page.evaluate("""
                window.moveTo(0, 0);
                window.resizeTo(screen.width, screen.height);
            """)
            
            logger.info("浏览器页面创建成功")
            return self.page
            
        except Exception as e:
            logger.error(f"浏览器启动失败: {str(e)}")
            await self.cleanup()
            raise
    
    async def cleanup(self):
        """
        清理资源
        """
        try:
            if self.page:
                await self.page.close()
                self.page = None
            
            if self.context:
                await self.context.close()
                self.context = None
            
            if self.browser:
                await self.browser.close()
                self.browser = None
            
            if self.playwright:
                await self.playwright.stop()
                self.playwright = None
            
            logger.info("浏览器资源已清理")
            
        except Exception as e:
            logger.error(f"清理浏览器资源时出错: {str(e)}")
    
    async def close(self):
        """
        关闭浏览器
        """
        await self.cleanup()


async def create_browser_manager() -> BrowserManager:
    """
    创建浏览器管理器
    
    Returns:
        BrowserManager 实例
    """
    manager = BrowserManager()
    await manager.start(headless=False)
    return manager
