from app.services.fear_greed import calculate_fear_greed, get_label


def test_all_bullish_gives_high_score():
    score = calculate_fear_greed(
        limit_up=100, limit_down=0,
        north_flow_5d=[10, 15, 20, 12, 18],
        advance=3000, decline=500,
        today_vol=5000, avg_vol_20=3000,
        rsi_14=75.0,
    )
    assert score > 70


def test_all_bearish_gives_low_score():
    score = calculate_fear_greed(
        limit_up=0, limit_down=100,
        north_flow_5d=[-10, -15, -20, -12, -18],
        advance=500, decline=3000,
        today_vol=2000, avg_vol_20=5000,
        rsi_14=25.0,
    )
    assert score < 30


def test_score_is_bounded_0_100():
    score = calculate_fear_greed(
        limit_up=50, limit_down=50,
        north_flow_5d=[0, 0, 0, 0, 0],
        advance=1500, decline=1500,
        today_vol=3000, avg_vol_20=3000,
        rsi_14=50.0,
    )
    assert 0 <= score <= 100


def test_get_label():
    assert get_label(10) == "极度恐惧"
    assert get_label(30) == "恐惧"
    assert get_label(50) == "中性"
    assert get_label(70) == "贪婪"
    assert get_label(90) == "极度贪婪"
