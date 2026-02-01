"""
US Market Constants

S&P 500 종목 및 미국 시장 휴장일 상수
"""

# S&P 500 주요 종목 (실제로는 API에서 조회)
SP500_TICKERS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "BRK.B",
    "UNH", "JNJ", "XOM", "JPM", "V", "PG", "MA", "HD", "CVX", "MRK",
    "ABBV", "LLY", "PEP", "KO", "COST", "AVGO", "WMT", "MCD", "CSCO",
    "ACN", "TMO", "ABT", "DHR", "NKE", "DIS", "VZ", "ADBE", "CRM",
    "TXN", "CMCSA", "NEE", "PM", "WFC", "BMY", "RTX", "INTC", "HON",
    "T", "QCOM", "UPS", "ORCL", "IBM",
]

# 미국 주요 휴장일 (2026년)
US_MARKET_HOLIDAYS_2026 = [
    "2026-01-01",  # New Year's Day
    "2026-01-19",  # Martin Luther King Jr. Day
    "2026-02-16",  # Presidents' Day
    "2026-04-03",  # Good Friday
    "2026-05-25",  # Memorial Day
    "2026-07-03",  # Independence Day (observed)
    "2026-09-07",  # Labor Day
    "2026-11-26",  # Thanksgiving Day
    "2026-12-25",  # Christmas Day
]
