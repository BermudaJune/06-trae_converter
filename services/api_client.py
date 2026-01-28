import aiohttp
import asyncio
from typing import Optional, Dict, Any
from dotenv import load_dotenv
import os
from models.currency_models import APIResponse, ConversionResponse
from utils.error_handlers import APIError, NetworkError, AuthenticationError

# 加载环境变量
load_dotenv()

class CurrencyAPIClient:
    """货币API客户端，用于获取汇率和进行货币转换"""
    
    def __init__(self):
        self.base_url = "https://v2.xxapi.cn/api"
        self.api_key = os.getenv("API_KEY")
        if not self.api_key:
            raise ValueError("API_KEY未配置，请在.env文件中设置")
        self.headers = {
            "User-Agent": "xiaoxiaoapi/1.0.0"
        }
    
    async def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """发送异步HTTP请求"""
        url = f"{self.base_url}/{endpoint}"
        
        # 添加API Key到参数中
        if params is None:
            params = {}
        params["key"] = self.api_key
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.headers, params=params, timeout=10) as response:
                    response.raise_for_status()
                    data = await response.json()
                    return data
        except aiohttp.ClientError as e:
            if isinstance(e, aiohttp.ClientResponseError):
                if e.status == 401:
                    raise AuthenticationError("API认证失败，请检查API Key是否正确")
                elif e.status == 429:
                    raise APIError("API请求限流，请稍后重试")
                elif e.status >= 500:
                    raise APIError(f"API服务器错误：{e.status}")
            raise NetworkError(f"网络请求失败：{str(e)}")
    
    async def get_all_rates(self) -> Dict[str, float]:
        """获取所有货币汇率"""
        endpoint = "allrates"
        
        try:
            response = await self._make_request(endpoint)
            # 检查response是否是有效的字典
            if not isinstance(response, dict):
                raise APIError(f"API返回数据格式错误：{type(response)}")
            
            # 检查code字段
            if "code" not in response:
                raise APIError("API返回数据缺少code字段")
            
            if response["code"] != 200:
                raise APIError(f"API请求失败：{response.get('msg', '未知错误')}")
            
            # 检查data字段
            if "data" not in response:
                raise APIError("API返回数据缺少data字段")
            
            data = response["data"]
            if not isinstance(data, dict):
                raise APIError(f"API返回data字段格式错误：期望字典类型，实际为{type(data)}")
            
            # 假设API返回的数据结构为：{"USD": 1.0, "CNY": 7.3325, ...}
            rates = data
            return rates
        except ValueError as e:
            raise APIError(f"API返回数据格式错误：{str(e)}")
    
    async def convert_currency(self, from_currency: str, to_currency: str, amount: float) -> ConversionResponse:
        """进行货币转换"""
        endpoint = "exchange"
        params = {
            "from": from_currency,
            "to": to_currency,
            "amount": amount
        }
        
        try:
            response = await self._make_request(endpoint, params)
            # 检查response是否是有效的字典
            if not isinstance(response, dict):
                raise APIError(f"API返回数据格式错误：{type(response)}")
            
            # 检查code字段
            if "code" not in response:
                raise APIError("API返回数据缺少code字段")
            
            if response["code"] != 200:
                raise APIError(f"API请求失败：{response.get('msg', '未知错误')}")
            
            # 检查data字段
            if "data" not in response:
                raise APIError("API返回数据缺少data字段")
            
            data = response["data"]
            if not isinstance(data, dict):
                raise APIError(f"API返回data字段格式错误：期望字典类型，实际为{type(data)}")
            
            # 转换为ConversionResponse对象
            return ConversionResponse(**data)
        except ValueError as e:
            raise APIError(f"API返回数据格式错误：{str(e)}")
    
    async def get_exchange_rate(self, from_currency: str, to_currency: str) -> float:
        """获取特定货币对的汇率"""
        # 使用exchange接口获取汇率
        endpoint = "exchange"
        params = {
            "from": from_currency,
            "to": to_currency,
            "amount": 1
        }
        
        try:
            response = await self._make_request(endpoint, params)
            # 检查response是否是有效的字典
            if not isinstance(response, dict):
                raise APIError(f"API返回数据格式错误：{type(response)}")
            
            # 检查code字段
            if "code" not in response:
                raise APIError("API返回数据缺少code字段")
            
            if response["code"] != 200:
                raise APIError(f"API请求失败：{response.get('msg', '未知错误')}")
            
            # 检查data字段
            if "data" not in response:
                raise APIError("API返回数据缺少data字段")
            
            data = response["data"]
            if not isinstance(data, dict):
                raise APIError(f"API返回data字段格式错误：期望字典类型，实际为{type(data)}")
            
            # 从返回数据中提取汇率
            if "rate" not in data:
                raise APIError("API返回数据缺少rate字段")
            
            return data["rate"]
        except ValueError as e:
            raise APIError(f"API返回数据格式错误：{str(e)}")


# 创建全局API客户端实例
api_client = CurrencyAPIClient()