import logging
import akshare as ak
import pandas as pd
from datetime import date, timedelta

logger = logging.getLogger(__name__)


def _safe_call(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.warning(f"akshare call failed: {func.__name__} - {e}")
        return None


def fetch_index_quote(symbol: str) -> dict | None:
    """获取指数当日行情，symbol: sh000001 / sz399001 / sz399006"""
    df = _safe_call(ak.stock_zh_index_spot_em, symbol=symbol)
    if df is None or df.empty:
        return None
    row = df.iloc[0]
    return {
        "current": float(row.get("最新价", 0)),
        "change_pct": float(row.get("涨跌幅", 0)),
    }


def fetch_index_history(symbol: str, days: int = 30) -> list[dict]:
    """获取指数历史行情"""
    end = date.today().strftime("%Y%m%d")
    start = (date.today() - timedelta(days=days + 10)).strftime("%Y%m%d")
    df = _safe_call(ak.stock_zh_index_daily, symbol=symbol, start_date=start, end_date=end)
    if df is None or df.empty:
        return []
    df = df.tail(days)
    return [
        {"date": str(row["date"]), "value": float(row["close"]), "volume": float(row.get("volume", 0))}
        for _, row in df.iterrows()
    ]


def fetch_limit_up_down() -> dict | None:
    """获取今日涨跌停家数"""
    df = _safe_call(ak.stock_limit_up_down)
    if df is None or df.empty:
        return None
    limit_up = int(df[df["状态"] == "涨停"].shape[0]) if "状态" in df.columns else 0
    limit_down = int(df[df["状态"] == "跌停"].shape[0]) if "状态" in df.columns else 0
    return {"limit_up": limit_up, "limit_down": limit_down}


def fetch_north_flow() -> dict | None:
    """获取北向资金净流入（亿元）"""
    sh_df = _safe_call(ak.stock_hsgt_north_net_flow_in, symbol="沪股通")
    sz_df = _safe_call(ak.stock_hsgt_north_net_flow_in, symbol="深股通")
    sh_val = float(sh_df.iloc[-1]["value"]) / 1e8 if sh_df is not None and not sh_df.empty else 0.0
    sz_val = float(sz_df.iloc[-1]["value"]) / 1e8 if sz_df is not None and not sz_df.empty else 0.0
    return {"sh": sh_val, "sz": sz_val, "total": sh_val + sz_val, "unit": "亿元"}


def fetch_north_flow_history(days: int = 30) -> list[dict]:
    """获取北向资金历史净流入"""
    df = _safe_call(ak.stock_hsgt_north_net_flow_in, symbol="沪深港通北向")
    if df is None or df.empty:
        return []
    df = df.tail(days)
    return [{"date": str(row.get("date", "")), "value": float(row.get("value", 0)) / 1e8} for _, row in df.iterrows()]


def fetch_margin() -> dict | None:
    """获取融资融券余额（亿元）"""
    df = _safe_call(ak.stock_margin_sz_summary_sse)
    if df is None or df.empty:
        return None
    latest = df.iloc[-1]
    balance = float(latest.get("融资融券余额", 0)) / 1e8
    prev = float(df.iloc[-2].get("融资融券余额", 0)) / 1e8 if len(df) > 1 else balance
    return {"balance": round(balance, 2), "change": round(balance - prev, 2), "unit": "亿元"}


def fetch_advance_decline() -> dict | None:
    """获取市场涨跌家数"""
    df = _safe_call(ak.stock_advance_decline)
    if df is None or df.empty:
        return None
    advance = int(df[df.columns[1]].iloc[-1]) if len(df.columns) > 1 else 0
    decline = int(df[df.columns[2]].iloc[-1]) if len(df.columns) > 2 else 0
    total = advance + decline
    ratio = advance / total if total > 0 else 0.5
    return {"advance": advance, "decline": decline, "ratio": round(ratio, 3)}
