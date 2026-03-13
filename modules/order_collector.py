import json
from modules.base_collector import BaseCollector
from config.settings import API_KEYWORDS


class OrderCollector(BaseCollector):
    """美团历史订单采集模块。

    API 关键词: /gw/api/unified/r/order/list/page/history
    主要字段: 店名、订单号、流水号、下单时间、状态、用户实付、结算金额、备注
    触发方式: 在商家后台「历史订单」页面翻页即可自动采集
    """

    def __init__(self, page):
        super().__init__(page, "order")

    @property
    def api_keyword(self) -> str:
        return API_KEYWORDS["order"]

    def parse(self, raw_json: dict) -> list[dict]:
        order_list = raw_json.get("data", {}).get("orderList", [])
        records = []
        for item in order_list:
            # 美团订单数据为双层转义 JSON，需要先解包
            common = json.loads(item.get("commonInfo", "{}"))
            order = json.loads(item.get("orderInfo", "{}"))
            u_order = order.get("unifiedOrderInfo", {})
            charge = order.get("chargeInfo", {}).get("fixedSettlementInfo", {})
            records.append({
                "poi_name":   u_order.get("poiName"),
                "order_id":   common.get("wm_order_id_view"),
                "day_seq":    u_order.get("dayseq"),
                "order_time": common.get("order_time_fmt"),
                "status":     u_order.get("statusDesc"),
                "user_pay":   charge.get("userPayTotalAmount"),
                "income":     charge.get("settleAmount"),
                "remark":     order.get("foodInfo", {}).get("remark"),
            })
        return records
