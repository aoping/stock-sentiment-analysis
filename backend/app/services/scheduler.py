import logging
from datetime import datetime, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from app.cache.memory_cache import MemoryCache
from app.services import akshare_client as ak_client
from app.services.fear_greed import calculate_fear_greed, get_label
from app.db.history_repo import HistoryRepo
from app.db.database import DEFAULT_DB_PATH

logger = logging.getLogger(__name__)

CACHE_KEY = "market_snapshot"
cache = MemoryCache(default_ttl=120)
repo = HistoryRepo(DEFAULT_DB_PATH)


def _build_snapshot() -> dict:
    stale = False

    indices = {}
    for code, key in [("sh000001", "sh"), ("sz399001", "sz"), ("sz399006", "cyb")]:
        data = ak_client.fetch_index_quote(code)
        indices[key] = data or {"current": 0.0, "change_pct": 0.0}
        if data is None:
            stale = True

    limit = ak_client.fetch_limit_up_down() or {"limit_up": 0, "limit_down": 0}
    north = ak_client.fetch_north_flow() or {"sh": 0.0, "sz": 0.0, "total": 0.0, "unit": "亿元"}
    margin = ak_client.fetch_margin() or {"balance": 0.0, "change": 0.0, "unit": "亿元"}
    breadth = ak_client.fetch_advance_decline() or {"advance": 0, "decline": 0, "ratio": 0.5}

    sh_history = ak_client.fetch_index_history("sh000001", days=30)
    rsi_14 = 50.0
    macd_signal = "中性"
    vol_today = 0.0
    vol_avg_20 = 0.0
    if len(sh_history) >= 14:
        closes = [h["value"] for h in sh_history]
        try:
            import ta
            import pandas as pd
            s = pd.Series(closes)
            rsi_14 = float(ta.momentum.RSIIndicator(close=s, window=14).rsi().iloc[-1])
            macd = ta.trend.MACD(close=s)
            macd_diff = float(macd.macd_diff().iloc[-1])
            macd_signal = "多头" if macd_diff > 0 else "空头"
        except Exception:
            pass
        vols = [h.get("volume", 0) for h in sh_history]
        vol_today = vols[-1] if vols else 0.0
        vol_avg_20 = sum(vols) / len(vols) if vols else 0.0

    north_history = ak_client.fetch_north_flow_history(days=5)
    north_5d = [h["value"] for h in north_history] or [north["total"]]

    fear_greed_val = calculate_fear_greed(
        limit_up=limit["limit_up"],
        limit_down=limit["limit_down"],
        north_flow_5d=north_5d,
        advance=breadth["advance"],
        decline=breadth["decline"],
        today_vol=vol_today,
        avg_vol_20=vol_avg_20,
        rsi_14=rsi_14,
    )

    snapshot = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "stale": stale,
        "fear_greed": {"value": fear_greed_val, "label": get_label(fear_greed_val)},
        "indices": indices,
        "volume": {"sh_vol": round(vol_today, 2), "sz_vol": 0.0, "unit": "手"},
        "limit_up_down": limit,
        "north_flow": north,
        "margin": margin,
        "breadth": breadth,
        "technical": {"rsi_14": round(rsi_14, 1), "macd_signal": macd_signal},
        "volatility": {"hv_20": 0.0, "hv_60": 0.0},
    }

    today_str = datetime.now().strftime("%Y-%m-%d")
    try:
        repo.insert("fear_greed", today_str, fear_greed_val)
        repo.insert("north_flow", today_str, north["total"])
        repo.insert("margin", today_str, margin["balance"])
        repo.insert("rsi_14", today_str, rsi_14)
    except Exception as e:
        logger.warning(f"历史数据写入失败: {e}")

    return snapshot


def refresh_snapshot() -> None:
    logger.info("开始刷新市场快照...")
    try:
        snapshot = _build_snapshot()
        cache.set(CACHE_KEY, snapshot, ttl=120)
        logger.info(f"快照刷新完成，stale={snapshot['stale']}")
    except Exception as e:
        logger.error(f"快照刷新失败: {e}")


def get_cached_snapshot() -> dict | None:
    return cache.get(CACHE_KEY)


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()
    scheduler.add_job(refresh_snapshot, "interval", seconds=30, id="market_refresh")
    scheduler.start()
    logger.info("调度器已启动，每 30 秒刷新一次市场快照")
    return scheduler
