# -*- coding: utf-8 -*-
"""
PPT 自动化生成代理

技术栈理由:
- Playwright: 用于浏览器自动化操作
- 模拟真实人类打字效果，避免被检测为机器人
- 内置智能等待和异常处理机制
- 支持弹窗检测和自动关闭

功能:
- 打开浏览器并访问 AI PPT 网站
- 检测并关闭随机弹窗
- 在主输入框输入 Prompt
- 点击生成按钮
- 保持浏览器前台展示至少 30 秒
"""

import asyncio
import random
from typing import Any, Dict, Optional
from agents.base_agent import BaseAgent
from utils.browser import BrowserManager
from utils.logger import logger


class PPTAgent(BaseAgent):
    """
    PPT 自动化生成代理
    
    实现 AI PPT 网站的自动化操作
    包含容错机制和异常处理
    """
    
    # AI PPT 网站 URL (可配置)
    PPT_SITE_URL = "https://www.aippt.cn/"
    
    # 输入的 Prompt
    PPT_PROMPT = "生成一份关于 LOOI 桌面机器人的极简风格产品营销 PPT，突出其基于手机算力的具身智能属性。"
    
    # 弹窗关键词（用于检测和关闭）
    POPUP_KEYWORDS = [
        "跳过广告", "关闭", "稍后再说", "我知道了",
        "不再显示", "cancel", "close", "skip"
    ]
    
    # 保持浏览器展示的时间（秒）
    DISPLAY_DURATION = 30
    
    def __init__(self):
        super().__init__("PPT_Agent")
        self.browser_manager: Optional[BrowserManager] = None
    
    async def execute(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行 PPT 自动化生成任务
        
        Args:
            params: 可选的参数字典
            
        Returns:
            执行结果字典
        """
        logger.info("=" * 50)
        logger.info("开始执行 PPT 自动化生成任务")
        logger.info("=" * 50)
        
        try:
            # 步骤 1: 启动浏览器
            logger.info("[步骤 1/6] 启动浏览器...")
            self.browser_manager = BrowserManager()
            page = await self.browser_manager.start(headless=False)
            
            # 步骤 2: 访问 AI PPT 网站
            logger.info("[步骤 2/6] 访问 AI PPT 网站...")
            await page.goto(self.PPT_SITE_URL, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(3)  # 等待页面完全加载
            
            # 步骤 3: 检测并关闭弹窗
            logger.info("[步骤 3/6] 检测并关闭弹窗...")
            await self._handle_popups(page)
            
            # 步骤 4: 定位并输入 Prompt
            logger.info("[步骤 4/6] 定位主输入框并输入 Prompt...")
            await self._input_prompt(page)
            
            # 步骤 5: 点击生成按钮
            logger.info("[步骤 5/6] 点击生成按钮...")
            await self._click_generate(page)
            
            # 步骤 6: 保持浏览器前台展示
            logger.info(f"[步骤 6/6] 保持浏览器前台展示 {self.DISPLAY_DURATION} 秒...")
            await asyncio.sleep(self.DISPLAY_DURATION)
            
            logger.info("PPT 自动化生成任务完成")
            
            return {
                "status": "success",
                "message": "PPT 生成任务已启动，浏览器保持前台展示",
                "duration": self.DISPLAY_DURATION
            }
            
        except Exception as e:
            logger.error(f"PPT 自动化生成任务失败: {str(e)}")
            raise
        finally:
            # 清理资源
            if self.browser_manager:
                await self.browser_manager.cleanup()
    
    async def _handle_popups(self, page) -> bool:
        """
        检测并关闭弹窗
        
        Args:
            page: Playwright Page 对象
            
        Returns:
            是否检测到并关闭了弹窗
        """
        try:
            # 等待弹窗出现（最多等待 5 秒）
            for keyword in self.POPUP_KEYWORDS:
                try:
                    # 尝试多种选择器
                    selectors = [
                        f"button:has-text('{keyword}')",
                        f"a:has-text('{keyword}')",
                        f"div:has-text('{keyword}')",
                        f"span:has-text('{keyword}')"
                    ]
                    
                    for selector in selectors:
                        element = await page.query_selector(selector)
                        if element:
                            await element.click()
                            logger.info(f"已关闭弹窗: {keyword}")
                            await asyncio.sleep(1)
                            return True
                            
                except Exception:
                    continue
            
            # 未检测到弹窗，继续下一步
            logger.info("未检测到弹窗，继续执行")
            return False
            
        except Exception as e:
            logger.warning(f"检测弹窗时出错: {str(e)}")
            return False
    
    async def _input_prompt(self, page) -> bool:
        """
        在主输入框输入 Prompt
        
        使用模拟人类打字效果
        
        Args:
            page: Playwright Page 对象
            
        Returns:
            是否成功输入
        """
        try:
            # 查找输入框（多种常见选择器）
            input_selectors = [
                "textarea[placeholder*='输入']",
                "input[placeholder*='输入']",
                "#prompt-input",
                ".prompt-input",
                "textarea",
                "input[type='text']"
            ]
            
            input_box = None
            for selector in input_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        input_box = element
                        logger.info(f"找到输入框: {selector}")
                        break
                except Exception:
                    continue
            
            if not input_box:
                logger.warning("未找到输入框，尝试直接输入...")
                # 尝试直接在页面点击后输入
                await page.click("body")
                await asyncio.sleep(0.5)
            
            # 模拟人类打字效果
            if input_box:
                await input_box.click()
                await asyncio.sleep(0.3)
                
                # 逐字输入，添加随机延迟
                for char in self.PPT_PROMPT:
                    await input_box.type(char, delay=random.randint(50, 150))
                    await asyncio.sleep(random.randint(10, 50))
                
                logger.info("Prompt 输入完成")
                return True
            else:
                # 使用剪贴板粘贴（备选方案）
                await page.keyboard.type(self.PPT_PROMPT, delay=100)
                logger.info("Prompt 输入完成（键盘输入）")
                return True
                
        except Exception as e:
            logger.error(f"输入 Prompt 失败: {str(e)}")
            raise
    
    async def _click_generate(self, page) -> bool:
        """
        点击生成按钮
        
        Args:
            page: Playwright Page 对象
            
        Returns:
            是否成功点击
        """
        try:
            # 查找生成按钮
            button_selectors = [
                "button:has-text('立即生成')",
                "button:has-text('生成')",
                ".generate-btn",
                "#generate-btn",
                "button[type='submit']"
            ]
            
            for selector in button_selectors:
                try:
                    button = await page.query_selector(selector)
                    if button:
                        await button.click()
                        logger.info(f"已点击生成按钮: {selector}")
                        await asyncio.sleep(2)
                        return True
                except Exception:
                    continue
            
            # 备选：尝试按 Enter 键
            await page.keyboard.press("Enter")
            logger.info("已按 Enter 键提交")
            return True
            
        except Exception as e:
            logger.error(f"点击生成按钮失败: {str(e)}")
            raise
