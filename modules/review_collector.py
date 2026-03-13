from modules.base_collector import BaseCollector
from config.settings import API_KEYWORDS


class ReviewCollector(BaseCollector):
    """美团评论采集模块。

    API 关键词: /gw/customer/comment/list
    主要字段: 店名、评论ID、评分、内容、用户名、时间、商家回复、菜品详情
    触发方式: 在商家后台「评价管理」页面翻页即可自动采集
    """

    def __init__(self, page):
        super().__init__(page, "review")

    @property
    def api_keyword(self) -> str:
        return "/gw/customer/comment/list"

    def parse(self, raw_json: dict) -> list[dict]:
        # 新版评论 API 格式
        review_list = raw_json.get("data", {}).get("list", [])
        records = []
        for item in review_list:
            # 商家回复
            replies = item.get("eCommentList", [])
            reply_text = "; ".join([
                r.get("cleanComment", "") for r in replies if r.get("type") == 0
            ])
            
            # 菜品详情
            food_details = item.get("orderDetails", [])
            foods = [f"{f.get('foodName')} x{f.get('count')}" for f in food_details]
            
            records.append({
                "poi_name":      item.get("poiName"),
                "review_id":     item.get("id"),
                "user_name":     item.get("userName"),
                "comment":       item.get("cleanComment") or item.get("comment", ""),
                "create_time":   item.get("createTime"),
                "taste_score":   item.get("tasteScore"),      # 口味评分
                "product_score": item.get("productScore"),    # 商品评分
                "packaging_score": item.get("packagingScore"), # 包装评分
                "delivery_score": item.get("deliveryCommentScore"),  # 配送评分
                "reply":         reply_text,
                "foods":        "; ".join(foods) if foods else "",
            })
        return records
