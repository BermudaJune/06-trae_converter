class CurrencyConverterError(Exception):
    """货币转换服务基础异常"""
    pass


class APIError(CurrencyConverterError):
    """API相关异常"""
    pass


class NetworkError(CurrencyConverterError):
    """网络相关异常"""
    pass


class AuthenticationError(CurrencyConverterError):
    """认证相关异常"""
    pass


class ValidationError(CurrencyConverterError):
    """数据验证异常"""
    pass


class CacheError(CurrencyConverterError):
    """缓存相关异常"""
    pass


class RateNotFoundError(CurrencyConverterError):
    """汇率未找到异常"""
    pass


def handle_api_error(error: APIError) -> dict:
    """处理API错误"""
    return {
        "code": 500,
        "message": str(error),
        "type": "api_error"
    }


def handle_network_error(error: NetworkError) -> dict:
    """处理网络错误"""
    return {
        "code": 503,
        "message": str(error),
        "type": "network_error"
    }


def handle_authentication_error(error: AuthenticationError) -> dict:
    """处理认证错误"""
    return {
        "code": 401,
        "message": str(error),
        "type": "authentication_error"
    }


def handle_validation_error(error: ValidationError) -> dict:
    """处理验证错误"""
    return {
        "code": 400,
        "message": str(error),
        "type": "validation_error"
    }


def handle_rate_not_found_error(error: RateNotFoundError) -> dict:
    """处理汇率未找到错误"""
    return {
        "code": 404,
        "message": str(error),
        "type": "rate_not_found_error"
    }


def handle_generic_error(error: Exception) -> dict:
    """处理通用错误"""
    return {
        "code": 500,
        "message": f"服务器内部错误：{str(error)}",
        "type": "internal_error"
    }