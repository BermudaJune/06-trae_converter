import asyncio
from typing import Dict, Optional
import time
from services.api_client import api_client
from utils.error_handlers import CacheError, APIError

class CurrencyCache:
    """货币汇率缓存，用于存储和管理汇率数据"""
    
    def __init__(self, update_interval: int = 600):
        """
        初始化缓存
        :param update_interval: 更新间隔，单位为秒，默认10分钟
        """
        self.update_interval = update_interval
        self._rates: Dict[str, float] = {}
        self._last_update: Optional[int] = None
        self._lock = asyncio.Lock()
        self._update_task: Optional[asyncio.Task] = None
    
    async def _update_rates(self):
        """更新汇率数据"""
        async with self._lock:
            try:
                print("开始更新汇率数据...")
                # 只使用API获取汇率，不使用默认值
                self._rates = await api_client.get_all_rates()
                self._last_update = int(time.time() * 1000)  # 毫秒时间戳
                print(f"汇率更新成功，共获取 {len(self._rates)} 种货币汇率")
                print(f"汇率数据：{self._rates}")
            except Exception as e:
                print(f"更新汇率失败：{str(e)}")
                # 抛出异常，确保应用知道API调用失败
                raise CacheError(f"更新汇率失败：{str(e)}")
    
    async def get_rate(self, currency: str) -> float:
        """获取特定货币的汇率"""
        await self.ensure_fresh_rates()
        
        if currency not in self._rates:
            raise ValueError(f"未找到货币代码 {currency} 的汇率")
        
        return self._rates[currency]
    
    async def get_all_rates(self) -> Dict[str, float]:
        """获取所有货币汇率"""
        await self.ensure_fresh_rates()
        return self._rates.copy()
    
    async def ensure_fresh_rates(self):
        """确保汇率数据是最新的"""
        # 检查是否需要更新
        if not self._rates or self._is_expired():
            await self._update_rates()
    
    def _is_expired(self) -> bool:
        """检查汇率是否过期"""
        if not self._last_update:
            return True
        
        current_time = int(time.time() * 1000)
        time_since_update = (current_time - self._last_update) / 1000
        
        return time_since_update > self.update_interval
    
    async def start_auto_update(self):
        """启动自动更新任务"""
        async def auto_update_loop():
            while True:
                try:
                    await self._update_rates()
                except Exception as e:
                    print(f"自动更新汇率失败：{str(e)}")
                await asyncio.sleep(self.update_interval)
        
        self._update_task = asyncio.create_task(auto_update_loop())
    
    async def stop_auto_update(self):
        """停止自动更新任务"""
        if self._update_task:
            self._update_task.cancel()
            try:
                await self._update_task
            except asyncio.CancelledError:
                pass
    
    async def convert_currency(self, from_currency: str, to_currency: str, amount: float) -> float:
        """使用缓存的汇率进行货币转换"""
        print(f"转换货币：{from_currency} → {to_currency}，金额：{amount}")
        
        # 直接使用API进行货币转换，确保获取实时汇率
        conversion_response = await api_client.convert_currency(from_currency, to_currency, amount)
        print(f"转换结果：{conversion_response.result}")
        
        return conversion_response.result
    
    def get_last_update_time(self) -> Optional[int]:
        """获取最后更新时间"""
        return self._last_update


# 创建全局缓存实例
currency_cache = CurrencyCache()