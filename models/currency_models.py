from pydantic import BaseModel, Field, validator
from typing import Optional, Dict


class ConversionRequest(BaseModel):
    """货币转换请求模型"""
    from_currency: str = Field(..., alias='from', description='源货币代码')
    to_currency: str = Field(..., alias='to', description='目标货币代码')
    amount: float = Field(..., description='转换金额，必须为正数，支持两位小数')
    
    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('转换金额必须为正数')
        if round(v, 2) != v:
            raise ValueError('转换金额最多支持两位小数')
        return v
    
    class Config:
        populate_by_name = True


class ConversionResponse(BaseModel):
    """货币转换响应模型"""
    from_currency: str = Field(..., alias='from', description='源货币代码')
    to_currency: str = Field(..., alias='to', description='目标货币代码')
    amount: float = Field(..., description='原始金额')
    rate: float = Field(..., description='汇率')
    result: float = Field(..., description='转换结果')
    update_at: int = Field(..., description='汇率更新时间戳')
    
    class Config:
        populate_by_name = True


class APIResponse(BaseModel):
    """API响应基础模型"""
    code: int = Field(..., description='响应代码')
    data: Optional[Dict] = Field(None, description='响应数据')
    msg: Optional[str] = Field(None, description='响应消息')
    request_id: Optional[str] = Field(None, description='请求ID')


class CurrencyRate(BaseModel):
    """货币汇率模型"""
    currency: str = Field(..., description='货币代码')
    rate: float = Field(..., description='汇率')
    update_at: int = Field(..., description='更新时间戳')


class CurrencyInfo(BaseModel):
    """货币信息模型"""
    code: str = Field(..., description='货币代码')
    name: str = Field(..., description='货币中文名称')
    rate: Optional[float] = Field(None, description='汇率')


class ConversionResult(BaseModel):
    """转换结果模型（用于Web API返回）"""
    from_currency: str = Field(..., description='源货币代码')
    from_currency_name: str = Field(..., description='源货币中文名称')
    to_currency: str = Field(..., description='目标货币代码')
    to_currency_name: str = Field(..., description='目标货币中文名称')
    amount: float = Field(..., description='原始金额')
    rate: float = Field(..., description='汇率')
    result: float = Field(..., description='转换结果')
    update_at: int = Field(..., description='汇率更新时间戳')
    update_at_str: str = Field(..., description='汇率更新时间字符串')