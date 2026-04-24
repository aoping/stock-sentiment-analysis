import numpy as np


def _normalize(value: float, min_val: float, max_val: float) -> float:
    if max_val == min_val:
        return 50.0
    return max(0.0, min(100.0, (value - min_val) / (max_val - min_val) * 100))


def calculate_fear_greed(
    limit_up: int,
    limit_down: int,
    north_flow_5d: list[float],
    advance: int,
    decline: int,
    today_vol: float,
    avg_vol_20: float,
    rsi_14: float,
) -> float:
    total_limit = limit_up + limit_down
    limit_score = (limit_up / total_limit * 100) if total_limit > 0 else 50.0

    avg_flow = float(np.mean(north_flow_5d)) if north_flow_5d else 0.0
    flow_score = _normalize(avg_flow, -30.0, 30.0)

    total_stocks = advance + decline
    breadth_score = (advance / total_stocks * 100) if total_stocks > 0 else 50.0

    vol_ratio = today_vol / avg_vol_20 if avg_vol_20 > 0 else 1.0
    vol_score = _normalize(vol_ratio, 0.5, 2.0)

    rsi_score = max(0.0, min(100.0, rsi_14))

    return round((limit_score + flow_score + breadth_score + vol_score + rsi_score) / 5, 1)


def get_label(score: float) -> str:
    if score < 20:
        return "极度恐惧"
    elif score < 40:
        return "恐惧"
    elif score < 60:
        return "中性"
    elif score < 80:
        return "贪婪"
    else:
        return "极度贪婪"
