"""
mtbot — 美团外卖商家数据采集
==============================
供 OpenClaw/Clawbot 直接调用，支持命令行参数。

用法:
    python main.py --module order               # 采集订单（默认等待 60 分钟）
    python main.py --module review              # 采集评论
    python main.py --module order --wait 120    # 采集订单，等待 2 小时
    python main.py --status                     # 查看 session 状态和最近采集结果
    python main.py --list                       # 列出所有可用模块
"""

import argparse
import asyncio
import sys
from datetime import datetime
from pathlib import Path

from loguru import logger

BASE_DIR = Path(__file__).resolve().parent

from modules.order_collector import OrderCollector
from modules.review_collector import ReviewCollector

COLLECTORS = {
    "order":  OrderCollector,
    "review": ReviewCollector,
    # "promo": PromoCollector,
}


def cmd_list():
    from config.settings import API_KEYWORDS
    print("\n可用采集模块:")
    for name, keyword in API_KEYWORDS.items():
        data_dir = BASE_DIR / "data" / "raw" / name
        file_count = len(list(data_dir.glob("*.json"))) if data_dir.exists() else 0
        print(f"  {name:<12} 已采集: {file_count} 个文件")
    print()


def cmd_status():
    session_dir = BASE_DIR / "sessions" / "meituan_user_data"
    print("\n── Session 状态 ──")
    if not session_dir.exists() or not any(session_dir.iterdir()):
        print("未登录，请先运行: python bootstrap_login.py")
    else:
        latest = max(session_dir.rglob("*"), key=lambda p: p.stat().st_mtime, default=None)
        last_active = datetime.fromtimestamp(latest.stat().st_mtime).strftime("%Y-%m-%d %H:%M") if latest else "未知"
        print(f"Session 有效，最后活跃: {last_active}")

    print("\n── 采集结果 ──")
    raw_dir = BASE_DIR / "data" / "raw"
    for module in COLLECTORS:
        module_dir = raw_dir / module
        if not module_dir.exists():
            print(f"  {module}: 无数据")
            continue
        files = sorted(module_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not files:
            print(f"  {module}: 无数据")
            continue
        t = datetime.fromtimestamp(files[0].stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        print(f"  {module}: 共 {len(files)} 个文件，最新: {t}")
    print()


async def cmd_collect(module: str, wait_minutes: int):
    if module not in COLLECTORS:
        print(f"未知模块 '{module}'，可用: {list(COLLECTORS.keys())}")
        sys.exit(1)

    from core.browser import MeituanBrowser
    from config.settings import MEITUAN_HOME_URL, MEITUAN_ORDER_URL, MEITUAN_REVIEW_URL

    browser = MeituanBrowser()
    playwright, context = await browser.launch(headless=False)

    try:
        page = context.pages[0] if context.pages else await context.new_page()
        collector = COLLECTORS[module](page)
        await collector.start()
        
        # 根据模块自动导航到对应页面
        if module == "order":
            target_url = MEITUAN_ORDER_URL
        elif module == "review":
            target_url = MEITUAN_REVIEW_URL
        else:
            target_url = MEITUAN_HOME_URL
        await page.goto(target_url)

        print(f"浏览器已打开，已自动进入{'订单' if module == 'order' else '首页'}")
        print(f"正在自动采集数据，数据保存到 data/raw/{module}/")
        print(f"持续 {wait_minutes} 分钟，Ctrl+C 可提前退出")

        await page.wait_for_timeout(wait_minutes * 60 * 1000)

    except KeyboardInterrupt:
        print("已退出")
    finally:
        await context.close()
        await playwright.stop()

    cmd_status()


def main():
    parser = argparse.ArgumentParser(description="mtbot — 美团外卖商家数据采集工具")
    parser.add_argument("--module", "-m", help="采集模块（order / review / ...）")
    parser.add_argument("--wait",   "-w", type=int, default=60, help="等待时长（分钟），默认 60")
    parser.add_argument("--status", "-s", action="store_true", help="查看 session 和采集状态")
    parser.add_argument("--list",   "-l", action="store_true", help="列出所有模块")
    args = parser.parse_args()

    if args.list:
        cmd_list()
    elif args.status:
        cmd_status()
    elif args.module:
        asyncio.run(cmd_collect(args.module, args.wait))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
