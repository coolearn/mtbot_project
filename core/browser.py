import os
from playwright.async_api import async_playwright
from config.settings import USER_DATA_DIR
from loguru import logger


class MeituanBrowser:
    """管理 Playwright 持久化浏览器上下文，保留完整登录 session。

    首次运行时需人工登录，之后 session 自动复用，无需重复登录。
    Session 数据保存在 sessions/meituan_user_data/ 目录。
    """

    def __init__(self):
        self.user_data_dir = USER_DATA_DIR

    async def launch(self, headless: bool = False):
        """启动持久化上下文，session 自动保存到本地。"""
        os.makedirs(self.user_data_dir, exist_ok=True)
        playwright = await async_playwright().start()
        logger.info(f"启动浏览器，session 路径: {self.user_data_dir}")

        context = await playwright.chromium.launch_persistent_context(
            user_data_dir=self.user_data_dir,
            headless=headless,
            args=["--disable-blink-features=AutomationControlled"],
            viewport={"width": 1920, "height": 1080},
        )
        return playwright, context

    @staticmethod
    async def get_page(context):
        """获取当前页面，若无则新建。"""
        return context.pages[0] if context.pages else await context.new_page()
