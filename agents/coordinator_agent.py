# -*- coding: utf-8 -*-
"""
任务协调代理

技术栈理由:
- 协调两个独立任务的顺序执行
- AIPPT -> YouTube
- 使用单个浏览器实例，所有任务完成后保持浏览器打开

功能:
1. 打开 AIPPT（已登录状态），输入 prompt 并自动生成，展示 15 秒
2. 等待 10 秒后新开窗口打开 YouTube，搜索 LOOI 相关视频，下载封面图片，打开 Finder
"""

import asyncio
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional
from agents.base_agent import BaseAgent
from utils.browser import BrowserManager
from utils.logger import logger


class CoordinatorAgent(BaseAgent):
    """
    任务协调代理

    按顺序执行两个任务:
    1. AIPPT 生成（已登录）
    2. YouTube 搜索并下载封面
    """

    # AIPPT URL（使用免登录模式）
    AIPPT_URL = "https://www.aippt.cn/generate"

    # AIPPT Prompt
    AIPPT_PROMPT = "做一个LOOI的桌面机器人的市场调研报告"

    # YouTube URL
    YOUTUBE_URL = "https://www.youtube.com"

    # 搜索关键词
    SEARCH_KEYWORD = "LOOI robot"

    # 滚动次数
    SCROLL_COUNT = 3

    # 输出目录
    OUTPUT_DIR = "~/Desktop/LOOI_Assets"

    # 等待时间
    YOUTUBE_DELAY = 10

    # AIPPT 展示时间
    AIPPT_DISPLAY_DURATION = 15

    def __init__(self):
        super().__init__("Coordinator_Agent")
        self.browser_manager: Optional[BrowserManager] = None

    async def execute(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行协调任务

        按顺序执行:
        1. AIPPT 生成
        2. YouTube 搜索封面下载

        Args:
            params: 可选的参数字典

        Returns:
            执行结果字典
        """
        logger.info("=" * 60)
        logger.info("开始执行协调任务")
        logger.info("=" * 60)

        try:
            # 启动浏览器（保持运行，不关闭）
            logger.info("[步骤 0] 启动浏览器...")
            self.browser_manager = BrowserManager()
            page = await self.browser_manager.start(headless=False)

            # ===== 步骤 1: AIPPT =====
            logger.info("=" * 40)
            logger.info("[步骤 1/2] 开始执行 AIPPT 任务")
            logger.info("=" * 40)

            await self._run_aippt(page)

            # ===== 等待 10 秒 =====
            logger.info(f"等待 {self.YOUTUBE_DELAY} 秒...")
            await asyncio.sleep(self.YOUTUBE_DELAY)

            # ===== 步骤 2: YouTube =====
            logger.info("=" * 40)
            logger.info("[步骤 2/2] 开始执行 YouTube 任务")
            logger.info("=" * 40)

            await self._run_youtube(page)

            # ===== 保持浏览器运行 =====
            logger.info("所有任务完成，浏览器保持打开状态")
            logger.info("按 Ctrl+C 关闭浏览器")

            # 保持浏览器打开，不清理
            while True:
                await asyncio.sleep(10)

        except Exception as e:
            logger.error(f"协调任务执行失败: {str(e)}")
            raise
        finally:
            # 不关闭浏览器，让用户手动关闭
            pass

    async def _run_aippt(self, page) -> Dict[str, Any]:
        """
        执行 AIPPT 任务（免登录模式）

        Args:
            page: Playwright Page 对象

        Returns:
            结果字典
        """
        try:
            # 访问 AIPPT
            logger.info("[AIPPT] 访问网站...")
            await page.goto(self.AIPPT_URL, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(3)

            # 等待页面加载
            logger.info("[AIPPT] 等待页面加载...")
            await page.wait_for_load_state("networkidle")
            await asyncio.sleep(2)

            # 尝试跳过登录弹窗
            logger.info("[AIPPT] 检查登录弹窗...")
            await self._skip_login_popup(page)

            # 查找输入框并输入 Prompt
            logger.info(f"[AIPPT] 输入 Prompt: {self.AIPPT_PROMPT}")

            # 尝试多种输入方式
            input_success = False

            # 方法1: 查找 textarea 或 input
            for selector in ["textarea", "input[type='text']", "#prompt-input", ".prompt-input"]:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        await element.click()
                        await asyncio.sleep(0.5)
                        await element.fill(self.AIPPT_PROMPT)
                        input_success = True
                        logger.info(f"[AIPPT] 通过 {selector} 输入成功")
                        break
                except Exception:
                    continue

            # 方法2: 如果没找到输入框，尝试点击页面中央再输入
            if not input_success:
                await page.click("body")
                await asyncio.sleep(0.5)
                await page.keyboard.type(self.AIPPT_PROMPT)
                input_success = True
                logger.info("[AIPPT] 通过键盘输入成功")

            await asyncio.sleep(1)

            # 输入完成后按 Enter 提交
            logger.info("[AIPPT] 按 Enter 提交...")
            await page.keyboard.press("Enter")
            
            # 等待大纲生成 (15秒)
            logger.info("[AIPPT] 等待大纲生成 (约15秒)...")
            await asyncio.sleep(15)

            # 查找并点击"生成PPT"按钮 (添加等待机制)
            logger.info("[AIPPT] 查找生成PPT按钮...")
            
            ppt_button_clicked = False
            ppt_button_selectors = [
                "button.generate-ppt",
                "button.ant-btn.generate-ppt",
                "button[data-v-10cb57eb].generate-ppt",
                "button[class*='generate-ppt']",
                "button:has-text('生成PPT')",
                "button:has-text('生成 PPT')"
            ]
            
            # 等待按钮出现 (最多等待30秒)
            for selector in ppt_button_selectors:
                try:
                    # 等待元素出现
                    button = await page.wait_for_selector(selector, timeout=5000)
                    if button:
                        await button.click()
                        logger.info(f"[AIPPT] 点击生成PPT按钮: {selector}")
                        ppt_button_clicked = True
                        break
                except Exception:
                    continue
            
            if not ppt_button_clicked:
                logger.warning("[AIPPT] 未找到生成PPT按钮，可能已自动开始生成")

            # 展示 15 秒
            logger.info(f"[AIPPT] 任务完成，展示 {self.AIPPT_DISPLAY_DURATION} 秒...")
            await asyncio.sleep(self.AIPPT_DISPLAY_DURATION)

            return {"status": "success", "message": "AIPPT 已开始生成"}

        except Exception as e:
            logger.error(f"[AIPPT] 执行失败: {str(e)}")
            raise

    async def _skip_login_popup(self, page) -> bool:
        """
        尝试跳过登录弹窗

        Args:
            page: Playwright Page 对象

        Returns:
            是否跳过成功
        """
        try:
            # 常见的登录/扫码弹窗关闭按钮
            close_keywords = ["跳过", "跳过登录", "暂不登录", "取消", "关闭", "skip", "close", "later"]

            for keyword in close_keywords:
                try:
                    # 尝试多种选择器
                    selectors = [
                        f"button:has-text('{keyword}')",
                        f"a:has-text('{keyword}')",
                        f"div:has-text('{keyword}')",
                        f"span:has-text('{keyword}')"
                    ]

                    for selector in selectors:
                        elements = await page.query_selector_all(selector)
                        for element in elements:
                            try:
                                # 检查元素是否可见
                                if await element.is_visible():
                                    await element.click()
                                    logger.info(f"[AIPPT] 点击关闭按钮: {keyword}")
                                    await asyncio.sleep(1)
                                    return True
                            except Exception:
                                continue

                except Exception:
                    continue

            logger.info("[AIPPT] 未检测到登录弹窗")
            return False

        except Exception as e:
            logger.warning(f"[AIPPT] 检查登录弹窗时出错: {str(e)}")
            return False

    async def _run_youtube(self, original_page) -> Dict[str, Any]:
        """
        执行 YouTube 任务（下载视频封面）

        Args:
            original_page: 原始页面，用于创建新窗口

        Returns:
            结果字典
        """
        try:
            # 创建新窗口
            logger.info("[YouTube] 创建新窗口...")
            context = original_page.context
            new_page = await context.new_page()

            # 访问 YouTube
            logger.info("[YouTube] 在新窗口中访问网站...")
            await new_page.goto(self.YOUTUBE_URL, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(3)

            # 查找搜索框
            logger.info("[YouTube] 查找搜索框...")

            search_box = None
            for selector in [
                "input[name='search']",
                "input#search",
                "input[placeholder='Search']",
                "input[placeholder='搜索']"
            ]:
                try:
                    element = await new_page.query_selector(selector)
                    if element:
                        search_box = element
                        logger.info(f"[YouTube] 找到搜索框: {selector}")
                        break
                except Exception:
                    continue

            # 输入搜索词
            if search_box:
                await search_box.click()
                await asyncio.sleep(0.5)
                await search_box.fill(self.SEARCH_KEYWORD)
            else:
                await new_page.keyboard.type(self.SEARCH_KEYWORD)

            logger.info(f"[YouTube] 输入搜索词: {self.SEARCH_KEYWORD}")
            await asyncio.sleep(0.5)

            # 执行搜索
            await new_page.keyboard.press("Enter")
            logger.info("[YouTube] 执行搜索")
            await asyncio.sleep(5)

            # 滚动页面
            logger.info(f"[YouTube] 滚动页面 {self.SCROLL_COUNT} 次...")
            for i in range(self.SCROLL_COUNT):
                await new_page.evaluate("window.scrollBy(0, window.innerHeight * 0.8)")
                await asyncio.sleep(1)

            logger.info("[YouTube] 滚动完成")

            # 打开 Finder 让用户能看到
            output_dir = Path(self.OUTPUT_DIR).expanduser()
            output_dir.mkdir(parents=True, exist_ok=True)
            logger.info("[YouTube] 打开 Finder...")
            subprocess.run(["open", str(output_dir)], check=True)
            logger.info("[YouTube] Finder 已打开")

            # 下载视频封面图片
            logger.info("[YouTube] 下载视频封面...")

            # 查找所有视频封面图片
            thumbnail_selectors = [
                "ytd-thumbnail img",
                "ytd-grid-video-renderer img",
                "ytd-video-renderer img",
                "#thumbnail img",
                ".ytp-thumbnail img"
            ]

            downloaded_count = 0

            for selector in thumbnail_selectors:
                try:
                    images = await new_page.query_selector_all(selector)
                    logger.info(f"[YouTube] 找到 {len(images)} 个封面图片: {selector}")

                    for i, img in enumerate(images[:10]):  # 最多下载10个
                        try:
                            # 获取图片src
                            src = await img.get_attribute("src")
                            if src and src.startswith("http"):
                                # 下载图片
                                import aiohttp
                                img_path = output_dir / f"looi_cover_{i+1}.jpg"

                                async with aiohttp.ClientSession() as session:
                                    async with session.get(src) as resp:
                                        if resp.status == 200:
                                            with open(img_path, 'wb') as f:
                                                f.write(await resp.read())
                                            logger.info(f"[YouTube] 下载封面: {img_path}")
                                            downloaded_count += 1
                        except Exception as e:
                            logger.warning(f"[YouTube] 下载封面失败: {str(e)}")
                            continue

                    if downloaded_count > 0:
                        break

                except Exception as e:
                    logger.warning(f"[YouTube] 选择器 {selector} 失败: {str(e)}")
                    continue

            logger.info(f"[YouTube] 共下载 {downloaded_count} 个封面图片")

            # 如果没有找到封面，使用截图备选
            if downloaded_count == 0:
                logger.info("[YouTube] 未找到封面，使用截图备选...")
                screenshot_path = output_dir / "looi_youtube_screenshot.png"
                await new_page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"[YouTube] 截图已保存: {screenshot_path}")

            return {"status": "success", "message": f"YouTube 任务完成，下载了 {downloaded_count} 个封面"}

        except Exception as e:
            logger.error(f"[YouTube] 执行失败: {str(e)}")
            raise
