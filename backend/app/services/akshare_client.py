import logging
import akshare as ak
import pandas as pd
from datetime import date, timedelta

logger = logging.getLogger(__name__)

# 指数代码到 stock_zh_index_spot_em symbol 参数的映射
# 000001 上证指数 -> 上证系列指数
# 399001 深证成指 / 399006 创业板 -> 深证系列指数
_INDEX_SYMBOL_MAP = {
    "000001": "上证系列指数",
    "399001": "深证系列指数",
    "399006": "深证系列指数",
}


def _safe_call(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.warning(f"akshare call failed: {func.__name__} - {e}")
        return None


def _strip_prefix(symbol: str) -> str:
    """将 sh000001 / sz399001 格式转为纯代码 000001 / 399001"""
    for prefix in ("sh", "sz", "bj"):
        if symbol.startswith(prefix):
            return symbol[len(prefix):]
    return symbol


def fetch_index_quote(symbol: str) -> dict | None:
    """获取指数当日行情。
    symbol 支持 sh000001 / sz399001 / sz399006 或纯代码 000001 / 399001 / 399006。
    """
    code = _strip_prefix(symbol)
    spot_symbol = _INDEX_SYMBOL_MAP.get(code)
    if spot_symbol is None:
        logger.warning(f"未知指数代码: {code}")
        return None

    df = _safe_call(ak.stock_zh_index_spot_em, symbol=spot_symbol)
    if df is None or df.empty:
        return None

    row = df[df["代码"] == code]
    if row.empty:
        logger.warning(f"指数 {code} 在 {spot_symbol} 数据中未找到")
        return None

    row = row.iloc[0]
    return {
        "current": float(row.get("最新价", 0) or 0),
        "change_pct": float(row.get("涨跌幅", 0) or 0),
    }


def fetch_index_history(symbol: str, days: int = 30) -> list[dict]:
    """获取指数历史行情，symbol: sh000001 / sz399001 / sz399006"""
    end = date.today().strftime("%Y%m%d")
    start = (date.today() - timedelta(days=days + 10)).strftime("%Y%m%d")
    df = _safe_call(
        ak.stock_zh_index_daily,
        symbol=symbol,
        start_date=start,
        end_date=end,
    )
    if df is None or df.empty:
        return []
    df = df.tail(days)
    return [
        {
            "date": str(row["date"]),
            "value": float(row["close"]),
            "volume": float(row.get("volume", 0) or 0),
        }
        for _, row in df.iterrows()
    ]


def fetch_limit_up_down() -> dict | None:
    """获取今日涨跌停家数，使用涨停池和跌停池"""
    today = date.today().strftime("%Y%m%d")

    up_df = _safe_call(ak.stock_zt_pool_em, date=today)
    limit_up = len(up_df) if up_df is not None else 0

    down_df = _safe_call(ak.stock_zt_pool_dtgc_em, date=today)
    limit_down = len(down_df) if down_df is not None else 0

    return {"limit_up": limit_up, "limit_down": limit_down}


def fetch_north_flow() -> dict | None:
    """获取北向资金当日净流入（亿元），使用沪深港通资金流向汇总"""
    df = _safe_call(ak.stock_hsgt_fund_flow_summary_em)
    if df is None or df.empty:
        return {"sh": 0.0, "sz": 0.0, "total": 0.0, "unit": "亿元"}

    # 板块列区分沪股通/深股通，成交净买额单位为万元
    sh_row = df[df["板块"] == "沪股通"]
    sz_row = df[df["板块"] == "深股通"]

    sh_val = float(sh_row["成交净买额"].iloc[0]) / 10000 if not sh_row.empty else 0.0
    sz_val = float(sz_row["成交净买额"].iloc[0]) / 10000 if not sz_row.empty else 0.0

    return {
        "sh": round(sh_val, 2),
        "sz": round(sz_val, 2),
        "total": round(sh_val + sz_val, 2),
        "unit": "亿元",
    }


def fetch_north_flow_history(days: int = 30) -> list[dict]:
    """获取北向资金历史净流入（亿元）"""
    df = _safe_call(ak.stock_hsgt_hist_em, symbol="北向资金")
    if df is None or df.empty:
        return []
    df = df.tail(days)
    # 当日成交净买额单位为元，除以 1e8 转亿元
    return [
        {
            "date": str(row.get("日期", "")),
            "value": float(row.get("当日成交净买额", 0) or 0) / 1e8,
        }
        for _, row in df.iterrows()
    ]


def fetch_margin() -> dict | None:
    """获取融资融券余额（亿元），使用上海融资融券报告"""
    df = _safe_call(ak.macro_china_market_margin_sh)
    if df is None or df.empty:
        return None
    latest = df.iloc[-1]
    balance = float(latest.get("融资融券余额", 0) or 0) / 1e8
    prev = float(df.iloc[-2].get("融资融券余额", 0) or 0) / 1e8 if len(df) > 1 else balance
    return {"balance": round(balance, 2), "change": round(balance - prev, 2), "unit": "亿元"}


def fetch_advance_decline() -> dict | None:
    """获取市场涨跌家数，从北向资金汇总的上涨数/下跌数推算"""
    df = _safe_call(ak.stock_hsgt_fund_flow_summary_em)
    if df is None or df.empty:
        return None

    # 取沪股通行的上涨数/下跌数作为参考（非全市场，但可用）
    sh_row = df[df["板块"] == "沪股通"]
    if sh_row.empty:
        return None

    row = sh_row.iloc[0]
    advance = int(row.get("上涨数", 0) or 0)
    decline = int(row.get("下跌数", 0) or 0)
    total = advance + decline
    ratio = advance / total if total > 0 else 0.5
    return {"advance": advance, "decline": decline, "ratio": round(ratio, 3)}
