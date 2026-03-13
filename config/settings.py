import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# 路径配置
USER_DATA_DIR = str(BASE_DIR / "sessions" / "meituan_user_data")
RAW_DATA_PATH = str(BASE_DIR / "data" / "raw")

# 美团商家后台地址
MEITUAN_HOME_URL = "https://waimaie.meituan.com/"
MEITUAN_ORDER_URL = "https://waimaie.meituan.com/order/history"
MEITUAN_REVIEW_URL = "https://waimaie.meituan.com/#https://waimaieapp.meituan.com/frontweb/ffw/userComment_gw"
MEITUAN_REVIEW_API = "https://waimaieapp.meituan.com/gw/customer/comment/list"

# 各模块 API 关键词（新增模块时在此登记一行即可）
API_KEYWORDS = {
    "order":  "/gw/api/unified/r/order/list/page/history",
    "review": "/gw/customer/comment/list",
    # 新模块示例：
    # "promo": "/gw/api/mkt/r/activity/list",
}
