from abc import ABC, abstractmethod
from loguru import logger
from storage.saver import DataSaver


class BaseCollector(ABC):
    """所有数据采集模块的抽象基类。

    新增模块只需：
    1. 继承此类
    2. 实现 api_keyword 属性（拦截哪个 API）
    3. 实现 parse(raw_json) 方法（如何解析数据）
    无需改动任何其他文件（除了 settings.py 和 main.py 各加一行注册）。
    """

    def __init__(self, page, module_name: str):
        self.page = page
        self.module_name = module_name
        self.saver = DataSaver(module_name)

    @property
    @abstractmethod
    def api_keyword(self) -> str:
        """返回用于识别目标 API 的 URL 关键词片段。"""
        ...

    @abstractmethod
    def parse(self, raw_json: dict) -> list[dict]:
        """将原始 API 响应解析为结构化记录列表。"""
        ...

    async def start(self):
        """挂载响应拦截器，开始监听网络请求。"""
        self.page.on("response", self._handle)
        logger.info(f"[{self.module_name}] 📡 拦截器就绪，等待数据...")

    async def _handle(self, response):
        """内部处理器：过滤、解析、存储。"""
        if self.api_keyword not in response.url:
            return
        if response.status != 200:
            return
        try:
            raw_json = await response.json()
            records = self.parse(raw_json)
            if records:
                await self.saver.save(records, raw_json)
        except Exception as e:
            logger.error(f"[{self.module_name}] 解析失败: {e}")
