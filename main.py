from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from typing import Dict
import time
from contextlib import asynccontextmanager
from models.currency_models import ConversionRequest, ConversionResult
from services.currency_cache import currency_cache
from utils.currency_mapping import get_currency_name, get_currency_code, get_all_currencies
from utils.error_handlers import (
    APIError, NetworkError, AuthenticationError, ValidationError,
    handle_api_error, handle_network_error, handle_authentication_error,
    handle_validation_error, handle_generic_error
)
from services.api_client import api_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    print("正在初始化汇率缓存...")
    try:
        await currency_cache._update_rates()
        await currency_cache.start_auto_update()
        print("汇率缓存初始化成功")
    except Exception as e:
        print(f"汇率缓存初始化失败：{str(e)}")
    
    yield
    
    # 关闭时执行
    await currency_cache.stop_auto_update()
    print("应用已关闭")


# 创建FastAPI应用
app = FastAPI(
    title="货币转换服务", 
    description="一个基于FastAPI的货币转换Web应用", 
    version="1.0.0",
    lifespan=lifespan
)

# 配置模板引擎
templates = Jinja2Templates(directory="templates")

# 配置静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.exception_handler(APIError)
async def api_error_handler(request: Request, exc: APIError):
    """API错误处理"""
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=500, content=handle_api_error(exc))
    return templates.TemplateResponse("error.html", {"request": request, "error": handle_api_error(exc)})


@app.exception_handler(NetworkError)
async def network_error_handler(request: Request, exc: NetworkError):
    """网络错误处理"""
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=503, content=handle_network_error(exc))
    return templates.TemplateResponse("error.html", {"request": request, "error": handle_network_error(exc)})


@app.exception_handler(AuthenticationError)
async def auth_error_handler(request: Request, exc: AuthenticationError):
    """认证错误处理"""
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=401, content=handle_authentication_error(exc))
    return templates.TemplateResponse("error.html", {"request": request, "error": handle_authentication_error(exc)})


@app.exception_handler(ValidationError)
async def validation_error_handler(request: Request, exc: ValidationError):
    """验证错误处理"""
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=400, content=handle_validation_error(exc))
    return templates.TemplateResponse("error.html", {"request": request, "error": handle_validation_error(exc)})


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    """通用错误处理"""
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=500, content=handle_generic_error(exc))
    return templates.TemplateResponse("error.html", {"request": request, "error": handle_generic_error(exc)})


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """主页面"""
    currencies = get_all_currencies()
    last_update = currency_cache.get_last_update_time()
    # 格式化更新时间
    last_update_str = ""
    if last_update:
        last_update_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last_update / 1000))
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "currencies": currencies,
        "last_update": last_update_str
    })


@app.post("/convert", response_class=HTMLResponse)
async def convert_currency(
    request: Request,
    from_currency: str = Form(...),
    to_currency: str = Form(...),
    amount: float = Form(...)
):
    """货币转换表单提交"""
    try:
        # 直接使用API进行货币转换，确保获取实时汇率
        conversion_response = await api_client.convert_currency(from_currency, to_currency, amount)
        result = conversion_response.result
        rate = conversion_response.rate
        
        # 处理更新时间
        last_update = currency_cache.get_last_update_time() or int(time.time() * 1000)
        last_update_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last_update / 1000))
        
        # 构建响应数据
        conversion_result = ConversionResult(
            from_currency=from_currency,
            from_currency_name=get_currency_name(from_currency),
            to_currency=to_currency,
            to_currency_name=get_currency_name(to_currency),
            amount=amount,
            rate=rate,
            result=result,
            update_at=last_update,
            update_at_str=last_update_str
        )
        
        currencies = get_all_currencies()
        
        return templates.TemplateResponse("index.html", {
            "request": request,
            "currencies": currencies,
            "last_update": last_update_str,
            "result": conversion_result
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/convert", response_model=ConversionResult)
async def api_convert_currency(request: ConversionRequest):
    """货币转换API"""
    try:
        # 直接使用API进行货币转换，确保获取实时汇率
        conversion_response = await api_client.convert_currency(request.from_currency, request.to_currency, request.amount)
        result = conversion_response.result
        rate = conversion_response.rate
        
        # 处理更新时间
        last_update = currency_cache.get_last_update_time() or int(time.time() * 1000)
        last_update_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last_update / 1000))
        
        # 构建响应数据
        return ConversionResult(
            from_currency=request.from_currency,
            from_currency_name=get_currency_name(request.from_currency),
            to_currency=request.to_currency,
            to_currency_name=get_currency_name(request.to_currency),
            amount=request.amount,
            rate=rate,
            result=result,
            update_at=last_update,
            update_at_str=last_update_str
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/rates", response_model=Dict[str, float])
async def get_rates():
    """获取所有汇率API"""
    try:
        rates = await currency_cache.get_all_rates()
        return rates
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/currencies", response_model=Dict[str, str])
async def get_currencies():
    """获取所有货币列表API"""
    return dict(get_all_currencies())


@app.get("/api/health", response_model=Dict[str, str])
async def health_check():
    """健康检查API"""
    return {
        "status": "ok",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "last_update": currency_cache.get_last_update_time()
    }


if __name__ == "__main__":
    import uvicorn
    print("启动货币转换服务...")
    print("服务地址: http://localhost:8000")
    print("API文档: http://localhost:8000/docs")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, log_level="info")