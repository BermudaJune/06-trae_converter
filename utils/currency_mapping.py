# 货币代码与中文名称映射表
CURRENCY_MAPPING = {
    'USD': '美元',
    'CNY': '人民币',
    'EUR': '欧元',
    'GBP': '英镑',
    'JPY': '日元',
    'KRW': '韩元',
    'HKD': '港元',
    'AUD': '澳元',
    'CAD': '加元',
    'SGD': '新加坡元',
    'CHF': '瑞士法郎',
    'SEK': '瑞典克朗',
    'NZD': '新西兰元',
    'THB': '泰铢',
    'MYR': '马来西亚林吉特',
    'IDR': '印尼盾',
    'PHP': '菲律宾比索',
    'INR': '印度卢比',
    'RUB': '俄罗斯卢布',
    'BRL': '巴西雷亚尔',
    'ZAR': '南非兰特',
    'MXN': '墨西哥比索',
    'ARS': '阿根廷比索',
    'AED': '阿联酋迪拉姆',
    'SAR': '沙特里亚尔',
    'TRY': '土耳其里拉',
    'EGP': '埃及镑',
    'NGN': '尼日利亚奈拉',
    'BDT': '孟加拉塔卡',
    'PKR': '巴基斯坦卢比',
    'VND': '越南盾',
    'ILS': '以色列谢克尔',
    'DKK': '丹麦克朗',
    'NOK': '挪威克朗',
    'PLN': '波兰兹罗提',
    'HUF': '匈牙利福林',
    'CZK': '捷克克朗',
    'RON': '罗马尼亚列伊',
    'HRK': '克罗地亚库纳',
    'BGN': '保加利亚列弗',
    'ISK': '冰岛克朗',
    'KZT': '哈萨克斯坦坚戈',
    'UAH': '乌克兰格里夫纳',
    'BYN': '白俄罗斯卢布',
    'AMD': '亚美尼亚德拉姆',
    'AZN': '阿塞拜疆马纳特',
    'GEL': '格鲁吉亚拉里',
    'KGS': '吉尔吉斯斯坦索姆',
    'TJS': '塔吉克斯坦索莫尼',
    'UZS': '乌兹别克斯坦苏姆',
    'MNT': '蒙古图格里克',
    'LAK': '老挝基普',
    'MMK': '缅甸缅元',
    'KHR': '柬埔寨瑞尔',
    'LKR': '斯里兰卡卢比',
    'NPR': '尼泊尔卢比',
    'AFN': '阿富汗尼',
    'PAB': '巴拿马巴波亚',
    'CRC': '哥斯达黎加科朗',
    'HNL': '洪都拉斯伦皮拉',
    'NIO': '尼加拉瓜科多巴',
    'CUP': '古巴比索',
    'DOP': '多米尼加比索',
    'JMD': '牙买加元',
    'BSD': '巴哈马元',
    'BHD': '巴林第纳尔',
    'IQD': '伊拉克第纳尔',
    'JOD': '约旦第纳尔',
    'KWD': '科威特第纳尔',
    'LBP': '黎巴嫩镑',
    'OMR': '阿曼里亚尔',
    'QAR': '卡塔尔里亚尔',
    'SYP': '叙利亚镑',
    'YER': '也门里亚尔',
    'TND': '突尼斯第纳尔',
    'DZD': '阿尔及利亚第纳尔',
    'MAD': '摩洛哥迪拉姆',
    'LYD': '利比亚第纳尔',
    'SOS': '索马里先令',
    'ETB': '埃塞俄比亚比尔',
    'GHS': '加纳塞地',
    'GNF': '几内亚法郎',
    'MWK': '马拉维克瓦查',
    'MZN': '莫桑比克梅蒂卡尔',
    'RWF': '卢旺达法郎',
    'UGX': '乌干达先令',
    'ZMW': '赞比亚克瓦查',
    'BIF': '布隆迪法郎',
    'DJF': '吉布提法郎',
    'ERN': '厄立特里亚纳克法',
    'KMF': '科摩罗法郎',
    'SCR': '塞舌尔卢比',
    'SZL': '斯威士兰里兰吉尼',
    'TZS': '坦桑尼亚先令',
    'XAF': '中非金融合作法郎',
    'XOF': '西非国家中央银行法郎',
    'XPF': '太平洋法郎',
    'CLP': '智利比索',
    'COP': '哥伦比亚比索',
    'PEN': '秘鲁索尔',
    'PYG': '巴拉圭瓜拉尼',
    'UYU': '乌拉圭比索',
    'VUV': '瓦努阿图瓦图',
    'FJD': '斐济元',
    'PGK': '巴布亚新几内亚基那',
    'WST': '萨摩亚塔拉',
    'TWD': '新台币',
    'MOP': '澳门元'
}

# 中文名称到货币代码的映射
CURRENCY_NAME_TO_CODE = {v: k for k, v in CURRENCY_MAPPING.items()}


def get_currency_name(code: str) -> str:
    """根据货币代码获取中文名称"""
    return CURRENCY_MAPPING.get(code, code)


def get_currency_code(name: str) -> str:
    """根据中文名称获取货币代码"""
    return CURRENCY_NAME_TO_CODE.get(name, name)


def search_currency(query: str) -> list:
    """搜索货币，支持代码和中文名称"""
    results = []
    query = query.upper()
    
    for code, name in CURRENCY_MAPPING.items():
        if query in code or query in name.upper():
            results.append((code, name))
    
    return results


def get_all_currencies() -> list:
    """获取所有货币列表，格式为[(code, name), ...]"""
    return list(CURRENCY_MAPPING.items())