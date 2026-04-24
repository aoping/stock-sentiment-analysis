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


# 指数代码映射：纯代码 -> stock_zh_index_spot_em 的 symbol 参数
_INDEX_SPOT_SYMBOL = {
    "000001": "上证系列指数",
    "399001": "深证系列指数",
    "399006": "深证系列指数",
}

# stock_zh_index_daily 使用新浪格式：sh000001 / sz399001
_INDEX_SINA_SYMBOL = {
    "000001": "sh000001",
    "399001": "sz399001",
    "399006": "sz399006",
}


def fetch_index_quote(symbol: str) -> dict | None:
    """获取指数当日行情，symbol 为纯代码如 000001 / 399001 / 399006。
    优先用东方财富实时接口，失败时 fallback 到新浪历史接口取最新一条。
    """
    spot_symbol = _INDEX_SPOT_SYMBOL.get(symbol)
    if spot_symbol is None:
        logger.warning(f"未知指数代码: {symbol}")
        return None

    df = _safe_call(ak.stock_zh_index_spot_em, symbol=spot_symbol)
    if df is not None and not df.empty:
        row = df[df["代码"] == symbol]
        if not row.empty:
            row = row.iloc[0]
            return {
                "current": float(row.get("最新价", 0) or 0),
                "change_pct": float(row.get("涨跌幅", 0) or 0),
            }

    # fallback：从历史日线取最近两条计算涨跌幅
    logger.info(f"指数 {symbol} 实时接口失败，使用历史日线 fallback")
    sina_symbol = _INDEX_SINA_SYMBOL.get(symbol, f"sh{symbol}")
    hist_df = _safe_call(ak.stock_zh_index_daily, symbol=sina_symbol)
    if hist_df is None or len(hist_df) < 2:
        return None
    latest = hist_df.iloc[-1]
    prev = hist_df.iloc[-2]
    current = float(latest["close"])
    prev_close = float(prev["close"])
    change_pct = (current - prev_close) / prev_close * 100 if prev_close else 0.0
    return {"current": current, "change_pct": round(change_pct, 2)}


def fetch_index_history(symbol: str, days: int = 30) -> list[dict]:
    """获取指数历史行情，symbol 为纯代码如 000001 / 399001 / 399006"""
    sina_symbol = _INDEX_SINA_SYMBOL.get(symbol, f"sh{symbol}")
    df = _safe_call(ak.stock_zh_index_daily, symbol=sina_symbol)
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
    """获取今日涨跌停家数"""
    today = date.today().strftime("%Y%m%d")
    up_df = _safe_call(ak.stock_zt_pool_em, date=today)
    limit_up = len(up_df) if up_df is not None else 0
    down_df = _safe_call(ak.stock_zt_pool_dtgc_em, date=today)
    limit_down = len(down_df) if down_df is not None else 0
    return {"limit_up": limit_up, "limit_down": limit_down}


def fetch_north_flow() -> dict | None:
    """获取北向资金当日净流入（亿元）。
    优先取 成交净买额（交易中实时更新），收盘后若为0则取 资金净流入（结算后更新）。
    """
    df = _safe_call(ak.stock_hsgt_fund_flow_summary_em)
    if df is None or df.empty:
        return {"sh": 0.0, "sz": 0.0, "total": 0.0, "unit": "亿元"}

    sh_row = df[df["板块"] == "沪股通"]
    sz_row = df[df["板块"] == "深股通"]

    def _pick(row: pd.DataFrame) -> float:
        if row.empty:
            return 0.0
        net_buy = float(row["成交净买额"].iloc[0] or 0)
        net_flow = float(row["资金净流入"].iloc[0] or 0)
        # 成交净买额非零时更准确（交易中），否则用资金净流入（结算后）
        return net_buy if net_buy != 0.0 else net_flow

    sh_val = _pick(sh_row)
    sz_val = _pick(sz_row)

    return {
        "sh": round(sh_val, 2),
        "sz": round(sz_val, 2),
        "total": round(sh_val + sz_val, 2),
        "unit": "亿元",
    }


def fetch_north_flow_history(days: int = 30) -> list[dict]:
    """获取北向资金历史净流入（亿元）。
    stock_hsgt_hist_em 在2024年后数据已失效，改用有效数据段。
    返回空列表时由 scheduler 依赖 SQLite 累积数据。
    """
    df = _safe_call(ak.stock_hsgt_hist_em, symbol="北向资金")
    if df is None or df.empty:
        return []
    # 过滤掉 NaN 行，只返回有效历史数据
    valid = df[df["当日成交净买额"].notna()].tail(days)
    if valid.empty:
        return []
    return [
        {
            "date": str(row["日期"]),
            "value": round(float(row["当日成交净买额"]), 2),
        }
        for _, row in valid.iterrows()
    ]


def fetch_margin() -> dict | None:
    """获取融资融券余额（亿元），使用上海融资融券汇总"""
    df = _safe_call(ak.macro_china_market_margin_sh)
    if df is None or df.empty:
        return None
    latest = df.iloc[-1]
    # 融资融券余额单位为元，除以 1e8 转亿元
    balance = float(latest.get("融资融券余额", 0) or 0) / 1e8
    prev = float(df.iloc[-2].get("融资融券余额", 0) or 0) / 1e8 if len(df) > 1 else balance
    return {"balance": round(balance, 2), "change": round(balance - prev, 2), "unit": "亿元"}


def fetch_advance_decline() -> dict | None:
    """获取市场涨跌家数，从沪深港通资金流向汇总中提取沪股通+深股通的上涨/下跌数"""
    df = _safe_call(ak.stock_hsgt_fund_flow_summary_em)
    if df is None or df.empty:
        return None

    north_df = df[df["板块"].isin(["沪股通", "深股通"])]
    if north_df.empty:
        return None

    advance = int(north_df["上涨数"].sum())
    decline = int(north_df["下跌数"].sum())
    total = advance + decline
    ratio = advance / total if total > 0 else 0.5
    return {"advance": advance, "decline": decline, "ratio": round(ratio, 3)}
