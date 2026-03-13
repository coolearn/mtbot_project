"""
bootstrap_login.py — 首次登录（只需运行一次）
==============================================
运行后浏览器打开美团商家后台，手动完成登录，
按 Enter 后 session 永久保存，后续采集无需重新登录。

用法:
    python bootstrap_login.py
"""

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

SESSION_DIR = Path(__file__).parent / "sessions" / "meituan_user_data"
MEITUAN_HOME_URL = "https://waimaie.meituan.com/"


async def main():
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Session 将保存到: {SESSION_DIR}")
    print("正在打开浏览器，请手动扫码或账号密码登录...")

    async with async_playwright() as pw:
        context = await pw.chromium.launch_persistent_context(
            user_data_dir=str(SESSION_DIR),
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
            viewport={"width": 1920, "height": 1080},
        )
        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto(MEITUAN_HOME_URL)

        input("\n>>> 登录成功后按 Enter 保存 session 并退出...")
        await context.close()

    print("Session 已保存，后续直接运行 python main.py --module order 即可。")


if __name__ == "__main__":
    asyncio.run(main())
