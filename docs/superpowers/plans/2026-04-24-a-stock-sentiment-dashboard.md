# A股市场情绪监控表 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个暗黑科技风格的 A 股市场情绪监控网站，前端每 30 秒自动刷新，展示恐贪指数、资金流向、技术指标等全量情绪数据及历史走势图。

**Architecture:** 后端 FastAPI 通过 APScheduler 每 30 秒调用 akshare 抓取数据写入内存缓存，历史数据落盘 SQLite；前端 React 19 轮询 `/api/market/snapshot`，用 ECharts 渲染走势图，JWT 保护所有接口。

**Tech Stack:** Python 3.11+, FastAPI, akshare, APScheduler, SQLite, python-jose, uv | React 19, TypeScript, Vite, Tailwind CSS v4, ECharts, pnpm

---

## 文件清单

### 后端 `backend/`

| 文件 | 职责 |
|------|------|
| `app/main.py` | FastAPI 应用入口，注册路由、CORS、生命周期 |
| `app/api/auth.py` | POST /api/auth/login |
| `app/api/market.py` | GET /api/market/snapshot, GET /api/market/history |
| `app/auth/jwt_handler.py` | JWT 生成与验证 |
| `app/cache/memory_cache.py` | 线程安全内存缓存，TTL 管理 |
| `app/db/database.py` | SQLite 连接与表初始化 |
| `app/db/history_repo.py` | 历史数据读写 |
| `app/services/akshare_client.py` | akshare 调用封装，异常隔离 |
| `app/services/fear_greed.py` | 恐贪指数复合计算 |
| `app/services/scheduler.py` | APScheduler 30 秒定时刷新 |
| `tests/test_fear_greed.py` | 恐贪指数单元测试 |
| `tests/test_auth.py` | 认证接口测试 |
| `tests/test_market_api.py` | 市场接口测试 |
| `pyproject.toml` | 依赖声明 |
| `.env.example` | 环境变量示例 |

### 前端 `frontend/`

| 文件 | 职责 |
|------|------|
| `src/types/market.ts` | 所有数据类型定义 |
| `src/lib/api.ts` | fetch 封装，自动带 token，401 跳登录 |
| `src/lib/auth.ts` | token 存取 localStorage |
| `src/hooks/useMarketSnapshot.ts` | 30 秒轮询快照 |
| `src/hooks/useHistoryData.ts` | 按需获取历史数据 |
| `src/components/layout/Navbar.tsx` | 顶部导航：站名+时钟+刷新倒计时 |
| `src/components/layout/TabBar.tsx` | 总览/资金流/技术面 Tab |
| `src/components/charts/LineChart.tsx` | 通用 ECharts 折线图 |
| `src/components/indicators/FearGreedGauge.tsx` | 恐贪指数主视觉 |
| `src/components/indicators/IndexCard.tsx` | 指数涨跌卡片 |
| `src/components/indicators/NorthFlowCard.tsx` | 北向资金卡片 |
| `src/components/indicators/LimitUpDownCard.tsx` | 涨跌停卡片 |
| `src/components/indicators/MarginCard.tsx` | 融资融券卡片 |
| `src/components/indicators/BreadthCard.tsx` | 市场宽度卡片 |
| `src/components/indicators/TechnicalCard.tsx` | RSI/MACD 卡片 |
| `src/components/indicators/VolatilityCard.tsx` | 历史波动率卡片 |
| `src/pages/LoginPage.tsx` | 登录页 |
| `src/pages/DashboardPage.tsx` | 仪表板主页 |
| `src/main.tsx` | React 入口，路由配置 |
| `index.html` | HTML 入口 |
| `vite.config.ts` | Vite 配置（代理 /api 到 :8000） |
| `package.json` | 依赖声明 |

### 项目根目录

| 文件 | 职责 |
|------|------|
| `scripts/dev.sh` | 开发模式启动（前后端分别） |
| `scripts/start.sh` | 生产模式一键启动 |
| `logs/` | 日志输出目录 |

---

## Task 1: 后端项目初始化

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/.env.example`
- Create: `backend/.env`
- Create: `backend/app/__init__.py`

- [ ] **Step 1: 初始化 uv 项目**

```bash
cd /Users/bytedance/Documents/test/cc_test
mkdir -p backend
cd backend
uv init --name a-stock-sentiment --python 3.11
```

- [ ] **Step 2: 写入 pyproject.toml 依赖**

编辑 `backend/pyproject.toml`，确保 `[project].dependencies` 包含：

```toml
[project]
name = "a-stock-sentiment"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.30.0",
    "akshare>=1.14.0",
    "apscheduler>=3.10.0",
    "python-jose[cryptography]>=3.3.0",
    "python-dotenv>=1.0.0",
    "pandas>=2.2.0",
    "ta>=0.11.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "httpx>=0.27.0",
]
```

- [ ] **Step 3: 安装依赖**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv sync
```

Expected: `.venv/` 目录创建，所有包安装成功，无报错。

- [ ] **Step 4: 创建 .env.example 和 .env**

`backend/.env.example`：
```
DASHBOARD_PASSWORD=your_password_here
JWT_SECRET_KEY=your_secret_key_here_at_least_32_chars
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24
```

`backend/.env`（本地使用，不提交）：
```
DASHBOARD_PASSWORD=admin123
JWT_SECRET_KEY=supersecretkey_for_development_only_32ch
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24
```

- [ ] **Step 5: 创建包初始化文件**

```bash
mkdir -p /Users/bytedance/Documents/test/cc_test/backend/app/{api,auth,cache,db,services}
touch /Users/bytedance/Documents/test/cc_test/backend/app/__init__.py
touch /Users/bytedance/Documents/test/cc_test/backend/app/api/__init__.py
touch /Users/bytedance/Documents/test/cc_test/backend/app/auth/__init__.py
touch /Users/bytedance/Documents/test/cc_test/backend/app/cache/__init__.py
touch /Users/bytedance/Documents/test/cc_test/backend/app/db/__init__.py
touch /Users/bytedance/Documents/test/cc_test/backend/app/services/__init__.py
mkdir -p /Users/bytedance/Documents/test/cc_test/backend/tests
touch /Users/bytedance/Documents/test/cc_test/backend/tests/__init__.py
mkdir -p /Users/bytedance/Documents/test/cc_test/logs
```

- [ ] **Step 6: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git init
git add backend/pyproject.toml backend/.env.example backend/app/ backend/tests/ logs/
git commit -m "chore: 初始化后端项目结构"
```

---

## Task 2: JWT 认证模块

**Files:**
- Create: `backend/app/auth/jwt_handler.py`
- Create: `backend/tests/test_auth_handler.py`

- [ ] **Step 1: 写失败测试**

`backend/tests/test_auth_handler.py`：

```python
import pytest
from app.auth.jwt_handler import create_token, verify_token, TokenData


def test_create_and_verify_token():
    token = create_token(subject="user")
    data = verify_token(token)
    assert data is not None
    assert data.subject == "user"


def test_verify_invalid_token_returns_none():
    result = verify_token("invalid.token.here")
    assert result is None


def test_verify_empty_token_returns_none():
    result = verify_token("")
    assert result is None
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_auth_handler.py -v
```

Expected: `ImportError` 或 `ModuleNotFoundError`

- [ ] **Step 3: 实现 jwt_handler.py**

`backend/app/auth/jwt_handler.py`：

```python
import os
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass
from jose import JWTError, jwt
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev_secret_key_change_in_production")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", "24"))


@dataclass
class TokenData:
    subject: str


def create_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=EXPIRE_HOURS)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> TokenData | None:
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        subject = payload.get("sub")
        if subject is None:
            return None
        return TokenData(subject=subject)
    except JWTError:
        return None
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_auth_handler.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add backend/app/auth/jwt_handler.py backend/tests/test_auth_handler.py
git commit -m "feat: 实现 JWT 生成与验证"
```

---

## Task 3: 内存缓存模块

**Files:**
- Create: `backend/app/cache/memory_cache.py`
- Create: `backend/tests/test_memory_cache.py`

- [ ] **Step 1: 写失败测试**

`backend/tests/test_memory_cache.py`：

```python
import time
from app.cache.memory_cache import MemoryCache


def test_set_and_get():
    cache = MemoryCache()
    cache.set("key1", {"value": 42})
    result = cache.get("key1")
    assert result == {"value": 42}


def test_get_missing_key_returns_none():
    cache = MemoryCache()
    assert cache.get("nonexistent") is None


def test_ttl_expiry():
    cache = MemoryCache(default_ttl=1)
    cache.set("key2", "data")
    assert cache.get("key2") == "data"
    time.sleep(1.1)
    assert cache.get("key2") is None
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_memory_cache.py -v
```

Expected: `ImportError`

- [ ] **Step 3: 实现 memory_cache.py**

`backend/app/cache/memory_cache.py`：

```python
import time
import threading
from typing import Any


class MemoryCache:
    def __init__(self, default_ttl: int = 60):
        self._store: dict[str, tuple[Any, float]] = {}
        self._lock = threading.Lock()
        self._default_ttl = default_ttl

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        expire_at = time.monotonic() + (ttl or self._default_ttl)
        with self._lock:
            self._store[key] = (value, expire_at)

    def get(self, key: str) -> Any | None:
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            value, expire_at = entry
            if time.monotonic() > expire_at:
                del self._store[key]
                return None
            return value
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_memory_cache.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add backend/app/cache/memory_cache.py backend/tests/test_memory_cache.py
git commit -m "feat: 实现线程安全内存缓存（含 TTL）"
```

---

## Task 4: SQLite 历史数据库

**Files:**
- Create: `backend/app/db/database.py`
- Create: `backend/app/db/history_repo.py`
- Create: `backend/tests/test_history_repo.py`

- [ ] **Step 1: 写失败测试**

`backend/tests/test_history_repo.py`：

```python
import pytest
from app.db.database import init_db
from app.db.history_repo import HistoryRepo


@pytest.fixture
def tmp_db(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    return db_path


def test_insert_and_fetch(tmp_db):
    repo = HistoryRepo(tmp_db)
    repo.insert("fear_greed", "2026-04-24", 72.0)
    rows = repo.fetch("fear_greed", days=7)
    assert len(rows) == 1
    assert rows[0]["date"] == "2026-04-24"
    assert rows[0]["value"] == 72.0


def test_fetch_returns_sorted_by_date(tmp_db):
    repo = HistoryRepo(tmp_db)
    repo.insert("fear_greed", "2026-04-22", 60.0)
    repo.insert("fear_greed", "2026-04-24", 72.0)
    repo.insert("fear_greed", "2026-04-23", 65.0)
    rows = repo.fetch("fear_greed", days=7)
    dates = [r["date"] for r in rows]
    assert dates == sorted(dates)


def test_upsert_same_date(tmp_db):
    repo = HistoryRepo(tmp_db)
    repo.insert("fear_greed", "2026-04-24", 60.0)
    repo.insert("fear_greed", "2026-04-24", 72.0)
    rows = repo.fetch("fear_greed", days=7)
    assert len(rows) == 1
    assert rows[0]["value"] == 72.0
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_history_repo.py -v
```

Expected: `ImportError`

- [ ] **Step 3: 实现 database.py**

`backend/app/db/database.py`：

```python
import sqlite3
import os

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "../../../data/history.db")


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS market_history (
                indicator TEXT NOT NULL,
                date TEXT NOT NULL,
                value REAL NOT NULL,
                PRIMARY KEY (indicator, date)
            )
        """)
        conn.commit()


def get_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn
```

- [ ] **Step 4: 实现 history_repo.py**

`backend/app/db/history_repo.py`：

```python
from app.db.database import get_connection, init_db


class HistoryRepo:
    def __init__(self, db_path: str):
        self._db_path = db_path
        init_db(db_path)

    def insert(self, indicator: str, date: str, value: float) -> None:
        with get_connection(self._db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO market_history (indicator, date, value) VALUES (?, ?, ?)",
                (indicator, date, value),
            )
            conn.commit()

    def fetch(self, indicator: str, days: int = 30) -> list[dict]:
        with get_connection(self._db_path) as conn:
            rows = conn.execute(
                """
                SELECT date, value FROM market_history
                WHERE indicator = ?
                ORDER BY date ASC
                LIMIT ?
                """,
                (indicator, days),
            ).fetchall()
        return [{"date": r["date"], "value": r["value"]} for r in rows]
```

- [ ] **Step 5: 运行测试确认通过**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_history_repo.py -v
```

Expected: 3 passed

- [ ] **Step 6: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add backend/app/db/ backend/tests/test_history_repo.py
git commit -m "feat: 实现 SQLite 历史数据存储"
```

---

## Task 5: 恐贪指数计算

**Files:**
- Create: `backend/app/services/fear_greed.py`
- Create: `backend/tests/test_fear_greed.py`

- [ ] **Step 1: 写失败测试**

`backend/tests/test_fear_greed.py`：

```python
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
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_fear_greed.py -v
```

Expected: `ImportError`

- [ ] **Step 3: 实现 fear_greed.py**

`backend/app/services/fear_greed.py`：

```python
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
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_fear_greed.py -v
```

Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add backend/app/services/fear_greed.py backend/tests/test_fear_greed.py
git commit -m "feat: 实现恐贪指数复合计算"
```

---

## Task 6: akshare 数据抓取服务

**Files:**
- Create: `backend/app/services/akshare_client.py`

- [ ] **Step 1: 实现 akshare_client.py**

`backend/app/services/akshare_client.py`：

```python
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
```

- [ ] **Step 2: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add backend/app/services/akshare_client.py
git commit -m "feat: 实现 akshare 数据抓取封装"
```

---

## Task 7: 调度器与快照组装

**Files:**
- Create: `backend/app/services/scheduler.py`

- [ ] **Step 1: 实现 scheduler.py**

`backend/app/services/scheduler.py`：

```python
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
```

- [ ] **Step 2: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add backend/app/services/scheduler.py
git commit -m "feat: 实现 APScheduler 定时刷新与快照组装"
```

---

## Task 8: FastAPI 路由与应用入口

**Files:**
- Create: `backend/app/api/auth.py`
- Create: `backend/app/api/market.py`
- Create: `backend/app/main.py`
- Create: `backend/tests/test_market_api.py`

- [ ] **Step 1: 实现 auth.py 路由**

`backend/app/api/auth.py`：

```python
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from app.auth.jwt_handler import create_token

load_dotenv()
router = APIRouter()


class LoginRequest(BaseModel):
    password: str


class LoginResponse(BaseModel):
    token: str


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest):
    expected = os.getenv("DASHBOARD_PASSWORD", "")
    if not expected or body.password != expected:
        raise HTTPException(status_code=401, detail="密码错误")
    token = create_token(subject="dashboard_user")
    return LoginResponse(token=token)
```

- [ ] **Step 2: 实现 market.py 路由**

`backend/app/api/market.py`：

```python
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth.jwt_handler import verify_token
from app.services.scheduler import get_cached_snapshot
from app.db.history_repo import HistoryRepo
from app.db.database import DEFAULT_DB_PATH

router = APIRouter()
security = HTTPBearer()
repo = HistoryRepo(DEFAULT_DB_PATH)


def _get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token_data = verify_token(credentials.credentials)
    if token_data is None:
        raise HTTPException(status_code=401, detail="Token 无效或已过期")
    return token_data


@router.get("/snapshot")
def get_snapshot(user=Depends(_get_current_user)):
    snapshot = get_cached_snapshot()
    if snapshot is None:
        raise HTTPException(status_code=503, detail="数据尚未就绪，请稍后再试")
    return snapshot


@router.get("/history")
def get_history(
    indicator: str = Query(..., description="指标名称，如 fear_greed, north_flow, margin, rsi_14"),
    days: int = Query(30, ge=1, le=365),
    user=Depends(_get_current_user),
):
    rows = repo.fetch(indicator, days=days)
    return {"indicator": indicator, "data": rows}
```

- [ ] **Step 3: 实现 main.py**

`backend/app/main.py`：

```python
import logging
import logging.handlers
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, market
from app.services.scheduler import start_scheduler, refresh_snapshot
from app.db.database import init_db, DEFAULT_DB_PATH

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    handlers=[
        logging.handlers.TimedRotatingFileHandler("logs/backend.log", when="midnight", backupCount=7),
        logging.StreamHandler(),
    ],
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)
_scheduler = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _scheduler
    init_db(DEFAULT_DB_PATH)
    refresh_snapshot()
    _scheduler = start_scheduler()
    yield
    if _scheduler:
        _scheduler.shutdown(wait=False)


app = FastAPI(title="A股情绪监控", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(market.router, prefix="/api/market", tags=["market"])
```

- [ ] **Step 4: 写 API 集成测试**

`backend/tests/test_market_api.py`：

```python
import pytest
import os
os.environ["DASHBOARD_PASSWORD"] = "testpass"
os.environ["JWT_SECRET_KEY"] = "test_secret_key_at_least_32_characters_long"

from fastapi.testclient import TestClient
from unittest.mock import patch

MOCK_SNAPSHOT = {
    "timestamp": "2026-04-24T14:32:05+00:00",
    "stale": False,
    "fear_greed": {"value": 72.0, "label": "贪婪"},
    "indices": {
        "sh": {"current": 3312.45, "change_pct": 1.23},
        "sz": {"current": 10891.23, "change_pct": 0.87},
        "cyb": {"current": 2156.78, "change_pct": 1.45},
    },
    "volume": {"sh_vol": 3821.5, "sz_vol": 5123.2, "unit": "手"},
    "limit_up_down": {"limit_up": 87, "limit_down": 12},
    "north_flow": {"sh": 23.4, "sz": -5.6, "total": 17.8, "unit": "亿元"},
    "margin": {"balance": 15234.5, "change": 123.4, "unit": "亿元"},
    "breadth": {"advance": 2341, "decline": 1023, "ratio": 0.696},
    "technical": {"rsi_14": 58.3, "macd_signal": "多头"},
    "volatility": {"hv_20": 18.5, "hv_60": 22.1},
}


@pytest.fixture
def client():
    with patch("app.services.scheduler.refresh_snapshot"), \
         patch("app.services.scheduler.start_scheduler"):
        from app.main import app
        return TestClient(app)


def test_login_success(client):
    resp = client.post("/api/auth/login", json={"password": "testpass"})
    assert resp.status_code == 200
    assert "token" in resp.json()


def test_login_wrong_password(client):
    resp = client.post("/api/auth/login", json={"password": "wrong"})
    assert resp.status_code == 401


def test_snapshot_requires_auth(client):
    resp = client.get("/api/market/snapshot")
    assert resp.status_code == 403


def test_snapshot_returns_data(client):
    login = client.post("/api/auth/login", json={"password": "testpass"})
    token = login.json()["token"]
    with patch("app.api.market.get_cached_snapshot", return_value=MOCK_SNAPSHOT):
        resp = client.get("/api/market/snapshot", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["fear_greed"]["value"] == 72.0
```

- [ ] **Step 5: 运行测试确认通过**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/test_market_api.py -v
```

Expected: 4 passed

- [ ] **Step 6: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add backend/app/api/ backend/app/main.py backend/tests/test_market_api.py
git commit -m "feat: 实现 FastAPI 路由与应用入口"
```

---

## Task 9: 前端项目初始化

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/index.html`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/index.css`

- [ ] **Step 1: 用 Vite 初始化 React TypeScript 项目**

```bash
cd /Users/bytedance/Documents/test/cc_test
pnpm create vite frontend --template react-ts
cd frontend
pnpm install
```

- [ ] **Step 2: 安装依赖**

```bash
cd /Users/bytedance/Documents/test/cc_test/frontend
pnpm add echarts react-router-dom
pnpm add -D @tailwindcss/vite tailwindcss
```

- [ ] **Step 3: 配置 vite.config.ts**

`frontend/vite.config.ts`：

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
```

- [ ] **Step 4: 配置 Tailwind CSS v4 与全局样式**

`frontend/src/index.css`（替换全部内容）：

```css
@import "tailwindcss";

:root {
  --color-bg: #0a0f1e;
  --color-surface: #0d1421;
  --color-border: rgba(255, 255, 255, 0.08);
  --color-accent: #00d4ff;
  --color-up: #ff6b35;
  --color-down: #39d353;
  --color-purple: #a78bfa;
  --color-orange: #fb923c;
  --color-blue: #60a5fa;
  --color-text-muted: rgba(255, 255, 255, 0.4);
}

body {
  background-color: var(--color-bg);
  color: #e2e8f0;
  font-family: system-ui, sans-serif;
  margin: 0;
}
```

- [ ] **Step 5: 配置路由入口**

`frontend/src/main.tsx`：

```tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import { getToken } from './lib/auth'
import './index.css'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  return getToken() ? <>{children}</> : <Navigate to="/login" replace />
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
      </Routes>
    </BrowserRouter>
  </StrictMode>
)
```

- [ ] **Step 6: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add frontend/
git commit -m "chore: 初始化前端项目（React 19 + Vite + Tailwind v4）"
```

---

## Task 10: 前端类型定义与 API 工具

**Files:**
- Create: `frontend/src/types/market.ts`
- Create: `frontend/src/lib/auth.ts`
- Create: `frontend/src/lib/api.ts`

- [ ] **Step 1: 定义所有类型**

`frontend/src/types/market.ts`：

```typescript
export interface IndexQuote {
  current: number
  change_pct: number
}

export interface FearGreed {
  value: number
  label: string
}

export interface NorthFlow {
  sh: number
  sz: number
  total: number
  unit: string
}

export interface Margin {
  balance: number
  change: number
  unit: string
}

export interface Breadth {
  advance: number
  decline: number
  ratio: number
}

export interface Technical {
  rsi_14: number
  macd_signal: string
}

export interface Volatility {
  hv_20: number
  hv_60: number
}

export interface Volume {
  sh_vol: number
  sz_vol: number
  unit: string
}

export interface LimitUpDown {
  limit_up: number
  limit_down: number
}

export interface MarketSnapshot {
  timestamp: string
  stale: boolean
  fear_greed: FearGreed
  indices: {
    sh: IndexQuote
    sz: IndexQuote
    cyb: IndexQuote
  }
  volume: Volume
  limit_up_down: LimitUpDown
  north_flow: NorthFlow
  margin: Margin
  breadth: Breadth
  technical: Technical
  volatility: Volatility
}

export interface HistoryPoint {
  date: string
  value: number
}

export interface HistoryResponse {
  indicator: string
  data: HistoryPoint[]
}
```

- [ ] **Step 2: 实现 auth.ts**

`frontend/src/lib/auth.ts`：

```typescript
const TOKEN_KEY = 'dashboard_token'

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY)
}
```

- [ ] **Step 3: 实现 api.ts**

`frontend/src/lib/api.ts`：

```typescript
import { getToken, clearToken } from './auth'
import type { MarketSnapshot, HistoryResponse } from '../types/market'

const BASE = '/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const token = getToken()
  const res = await fetch(`${BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options?.headers,
    },
  })
  if (res.status === 401 || res.status === 403) {
    clearToken()
    window.location.href = '/login'
    throw new Error('未授权')
  }
  if (!res.ok) {
    throw new Error(`请求失败: ${res.status}`)
  }
  return res.json()
}

export async function login(password: string): Promise<string> {
  const data = await request<{ token: string }>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ password }),
  })
  return data.token
}

export async function fetchSnapshot(): Promise<MarketSnapshot> {
  return request<MarketSnapshot>('/market/snapshot')
}

export async function fetchHistory(indicator: string, days = 30): Promise<HistoryResponse> {
  return request<HistoryResponse>(`/market/history?indicator=${indicator}&days=${days}`)
}
```

- [ ] **Step 4: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add frontend/src/types/ frontend/src/lib/
git commit -m "feat: 定义前端类型系统与 API 工具函数"
```

---

## Task 11: 前端 Hooks

**Files:**
- Create: `frontend/src/hooks/useMarketSnapshot.ts`
- Create: `frontend/src/hooks/useHistoryData.ts`

- [ ] **Step 1: 实现 useMarketSnapshot.ts**

`frontend/src/hooks/useMarketSnapshot.ts`：

```typescript
import { useState, useEffect, useCallback } from 'react'
import { fetchSnapshot } from '../lib/api'
import type { MarketSnapshot } from '../types/market'

const INTERVAL_MS = 30_000

export function useMarketSnapshot() {
  const [data, setData] = useState<MarketSnapshot | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const [countdown, setCountdown] = useState(30)

  const load = useCallback(async () => {
    try {
      const snapshot = await fetchSnapshot()
      setData(snapshot)
      setLastUpdated(new Date())
      setError(null)
      setCountdown(30)
    } catch (e) {
      setError(e instanceof Error ? e.message : '数据加载失败')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    load()
    const interval = setInterval(load, INTERVAL_MS)
    return () => clearInterval(interval)
  }, [load])

  useEffect(() => {
    const timer = setInterval(() => {
      setCountdown(c => (c <= 1 ? 30 : c - 1))
    }, 1000)
    return () => clearInterval(timer)
  }, [lastUpdated])

  return { data, loading, error, lastUpdated, countdown, refresh: load }
}
```

- [ ] **Step 2: 实现 useHistoryData.ts**

`frontend/src/hooks/useHistoryData.ts`：

```typescript
import { useState, useEffect } from 'react'
import { fetchHistory } from '../lib/api'
import type { HistoryPoint } from '../types/market'

export function useHistoryData(indicator: string, days = 30) {
  const [data, setData] = useState<HistoryPoint[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    fetchHistory(indicator, days)
      .then(res => setData(res.data))
      .catch(() => setData([]))
      .finally(() => setLoading(false))
  }, [indicator, days])

  return { data, loading }
}
```

- [ ] **Step 3: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add frontend/src/hooks/
git commit -m "feat: 实现 useMarketSnapshot 和 useHistoryData hooks"
```

---

## Task 12: 通用图表组件

**Files:**
- Create: `frontend/src/components/charts/LineChart.tsx`

- [ ] **Step 1: 实现 LineChart.tsx**

`frontend/src/components/charts/LineChart.tsx`：

```tsx
import { useEffect, useRef } from 'react'
import * as echarts from 'echarts'
import type { HistoryPoint } from '../../types/market'

interface LineChartProps {
  data: HistoryPoint[]
  color?: string
  height?: number
  unit?: string
}

export default function LineChart({ data, color = '#00d4ff', height = 120, unit = '' }: LineChartProps) {
  const ref = useRef<HTMLDivElement>(null)
  const chartRef = useRef<echarts.ECharts | null>(null)

  useEffect(() => {
    if (!ref.current) return
    if (!chartRef.current) {
      chartRef.current = echarts.init(ref.current, 'dark')
    }
    const chart = chartRef.current
    chart.setOption({
      backgroundColor: 'transparent',
      grid: { top: 8, right: 8, bottom: 24, left: 40 },
      xAxis: {
        type: 'category',
        data: data.map(d => d.date.slice(5)),
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
        axisLabel: { color: 'rgba(255,255,255,0.4)', fontSize: 10 },
        splitLine: { show: false },
      },
      yAxis: {
        type: 'value',
        axisLine: { show: false },
        axisLabel: { color: 'rgba(255,255,255,0.4)', fontSize: 10, formatter: (v: number) => `${v}${unit}` },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
      },
      series: [{
        type: 'line',
        data: data.map(d => d.value),
        smooth: true,
        symbol: 'none',
        lineStyle: { color, width: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: color + '44' },
            { offset: 1, color: color + '00' },
          ]),
        },
      }],
      tooltip: {
        trigger: 'axis',
        backgroundColor: '#0d1421',
        borderColor: 'rgba(255,255,255,0.1)',
        textStyle: { color: '#e2e8f0' },
      },
    })
    return () => { chart.dispose(); chartRef.current = null }
  }, [data, color, unit])

  useEffect(() => {
    const handleResize = () => chartRef.current?.resize()
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  if (data.length === 0) {
    return (
      <div style={{ height }} className="flex items-center justify-center text-xs text-white/30">
        暂无历史数据
      </div>
    )
  }

  return <div ref={ref} style={{ width: '100%', height }} />
}
```

- [ ] **Step 2: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add frontend/src/components/charts/
git commit -m "feat: 实现通用 ECharts 折线图组件"
```

---

## Task 13: 布局组件

**Files:**
- Create: `frontend/src/components/layout/Navbar.tsx`
- Create: `frontend/src/components/layout/TabBar.tsx`

- [ ] **Step 1: 实现 Navbar.tsx**

`frontend/src/components/layout/Navbar.tsx`：

```tsx
import { useEffect, useState } from 'react'
import { clearToken } from '../../lib/auth'

interface NavbarProps {
  countdown: number
  stale?: boolean
  lastUpdated: Date | null
}

export default function Navbar({ countdown, stale, lastUpdated }: NavbarProps) {
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(t)
  }, [])

  return (
    <nav
      className="flex items-center justify-between px-6 py-3 border-b"
      style={{ background: 'var(--color-surface)', borderColor: 'var(--color-border)' }}
    >
      <div className="flex items-center gap-2">
        <span className="w-2 h-2 rounded-full bg-[var(--color-accent)] animate-pulse" />
        <span className="font-bold text-[var(--color-accent)] tracking-wider text-sm">A股情绪监控</span>
      </div>
      <div className="flex items-center gap-4 text-xs text-white/40">
        {stale && <span className="text-yellow-400">⚠ 数据可能延迟</span>}
        {lastUpdated && <span>上次更新 {lastUpdated.toLocaleTimeString('zh-CN')}</span>}
        <span>{countdown}s 后刷新</span>
        <span className="font-mono">{time.toLocaleTimeString('zh-CN')}</span>
        <button
          onClick={() => { clearToken(); window.location.href = '/login' }}
          className="text-white/20 hover:text-white/60 transition-colors"
        >
          退出
        </button>
      </div>
    </nav>
  )
}
```

- [ ] **Step 2: 实现 TabBar.tsx**

`frontend/src/components/layout/TabBar.tsx`：

```tsx
export type Tab = 'overview' | 'flow' | 'technical'

interface TabBarProps {
  active: Tab
  onChange: (tab: Tab) => void
}

const TABS: { key: Tab; label: string }[] = [
  { key: 'overview', label: '总览' },
  { key: 'flow', label: '资金流' },
  { key: 'technical', label: '技术面' },
]

export default function TabBar({ active, onChange }: TabBarProps) {
  return (
    <div className="flex gap-1 px-6 pt-4">
      {TABS.map(tab => (
        <button
          key={tab.key}
          onClick={() => onChange(tab.key)}
          className={`px-4 py-1.5 text-sm rounded transition-colors ${
            active === tab.key
              ? 'text-[var(--color-accent)] border-b-2 border-[var(--color-accent)]'
              : 'text-white/40 hover:text-white/60'
          }`}
        >
          {tab.label}
        </button>
      ))}
    </div>
  )
}
```

- [ ] **Step 3: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add frontend/src/components/layout/
git commit -m "feat: 实现导航栏和 Tab 切换组件"
```

---

## Task 14: 恐贪指数主视觉组件

**Files:**
- Create: `frontend/src/components/indicators/FearGreedGauge.tsx`

- [ ] **Step 1: 实现 FearGreedGauge.tsx**

`frontend/src/components/indicators/FearGreedGauge.tsx`：

```tsx
import type { FearGreed } from '../../types/market'

const LABEL_COLORS: Record<string, string> = {
  '极度恐惧': '#60a5fa',
  '恐惧': '#a78bfa',
  '中性': '#94a3b8',
  '贪婪': '#fb923c',
  '极度贪婪': '#ff6b35',
}

export default function FearGreedGauge({ data }: { data: FearGreed }) {
  const pct = Math.max(0, Math.min(100, data.value))
  const color = LABEL_COLORS[data.label] ?? '#94a3b8'

  return (
    <div
      className="rounded-xl p-6 text-center"
      style={{
        background: 'linear-gradient(135deg, rgba(0,212,255,0.06), rgba(57,211,83,0.06))',
        border: '1px solid rgba(0,212,255,0.2)',
      }}
    >
      <div className="text-7xl font-bold font-mono mb-1" style={{ color: 'var(--color-accent)' }}>
        {data.value}
      </div>
      <div className="text-lg font-bold mb-4" style={{ color }}>{data.label}</div>
      <div className="relative w-full h-2 rounded-full mb-1" style={{ background: 'rgba(255,255,255,0.1)' }}>
        <div
          className="absolute left-0 top-0 h-full rounded-full transition-all duration-500"
          style={{ width: `${pct}%`, background: 'linear-gradient(to right, #3b82f6, #39d353, #fb923c, #ff6b35)' }}
        />
        <div
          className="absolute top-1/2 -translate-y-1/2 w-3 h-3 rounded-full border-2 border-white"
          style={{ left: `calc(${pct}% - 6px)`, background: color }}
        />
      </div>
      <div className="flex justify-between text-xs mt-1" style={{ color: 'rgba(255,255,255,0.3)' }}>
        <span>极度恐惧 0</span>
        <span>100 极度贪婪</span>
      </div>
    </div>
  )
}
```

- [ ] **Step 2: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add frontend/src/components/indicators/FearGreedGauge.tsx
git commit -m "feat: 实现恐贪指数主视觉组件"
```

---

## Task 15: 各指标卡片组件

**Files:**
- Create: `frontend/src/components/indicators/IndexCard.tsx`
- Create: `frontend/src/components/indicators/NorthFlowCard.tsx`
- Create: `frontend/src/components/indicators/LimitUpDownCard.tsx`
- Create: `frontend/src/components/indicators/MarginCard.tsx`
- Create: `frontend/src/components/indicators/BreadthCard.tsx`
- Create: `frontend/src/components/indicators/TechnicalCard.tsx`
- Create: `frontend/src/components/indicators/VolatilityCard.tsx`

- [ ] **Step 1: 实现 IndexCard.tsx**

`frontend/src/components/indicators/IndexCard.tsx`：

```tsx
import type { MarketSnapshot } from '../../types/market'
import LineChart from '../charts/LineChart'
import { useHistoryData } from '../../hooks/useHistoryData'

export default function IndexCard({ data }: { data: MarketSnapshot['indices'] }) {
  const { data: shHistory } = useHistoryData('sh_index', 30)
  const rows = [
    { label: '上证', ...data.sh },
    { label: '深证', ...data.sz },
    { label: '创业板', ...data.cyb },
  ]
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-3" style={{ color: 'var(--color-orange)' }}>指数涨跌</div>
      <div className="space-y-2 mb-3">
        {rows.map(r => (
          <div key={r.label} className="flex justify-between items-center">
            <span className="text-xs" style={{ color: 'rgba(255,255,255,0.5)' }}>{r.label}</span>
            <div className="text-right">
              <div className="text-sm font-mono font-bold" style={{ color: r.change_pct >= 0 ? 'var(--color-up)' : 'var(--color-down)' }}>
                {r.change_pct >= 0 ? '+' : ''}{r.change_pct.toFixed(2)}%
              </div>
              <div className="text-xs" style={{ color: 'rgba(255,255,255,0.3)' }}>{r.current.toFixed(2)}</div>
            </div>
          </div>
        ))}
      </div>
      <LineChart data={shHistory} color="var(--color-orange)" height={80} />
    </div>
  )
}
```

- [ ] **Step 2: 实现 NorthFlowCard.tsx**

`frontend/src/components/indicators/NorthFlowCard.tsx`：

```tsx
import type { NorthFlow } from '../../types/market'
import LineChart from '../charts/LineChart'
import { useHistoryData } from '../../hooks/useHistoryData'

export default function NorthFlowCard({ data }: { data: NorthFlow }) {
  const { data: history } = useHistoryData('north_flow', 30)
  const isPositive = data.total >= 0
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-2" style={{ color: 'var(--color-purple)' }}>北向资金</div>
      <div className="text-2xl font-bold font-mono mb-1" style={{ color: isPositive ? 'var(--color-up)' : 'var(--color-down)' }}>
        {isPositive ? '+' : ''}{data.total.toFixed(1)}{data.unit}
      </div>
      <div className="flex gap-4 text-xs mb-3" style={{ color: 'rgba(255,255,255,0.4)' }}>
        <span>沪 {data.sh >= 0 ? '+' : ''}{data.sh.toFixed(1)}</span>
        <span>深 {data.sz >= 0 ? '+' : ''}{data.sz.toFixed(1)}</span>
      </div>
      <LineChart data={history} color="var(--color-purple)" height={80} unit="亿" />
    </div>
  )
}
```

- [ ] **Step 3: 实现 LimitUpDownCard.tsx**

`frontend/src/components/indicators/LimitUpDownCard.tsx`：

```tsx
import type { LimitUpDown } from '../../types/market'

export default function LimitUpDownCard({ data }: { data: LimitUpDown }) {
  const total = data.limit_up + data.limit_down
  const upPct = total > 0 ? (data.limit_up / total) * 100 : 50
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-3" style={{ color: 'var(--color-blue)' }}>涨跌停</div>
      <div className="flex justify-between items-center mb-3">
        <div className="text-center">
          <div className="text-2xl font-bold font-mono" style={{ color: 'var(--color-up)' }}>{data.limit_up}</div>
          <div className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>涨停</div>
        </div>
        <div className="text-xs" style={{ color: 'rgba(255,255,255,0.2)' }}>vs</div>
        <div className="text-center">
          <div className="text-2xl font-bold font-mono" style={{ color: 'var(--color-down)' }}>{data.limit_down}</div>
          <div className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>跌停</div>
        </div>
      </div>
      <div className="flex rounded-full overflow-hidden h-2">
        <div style={{ width: `${upPct}%`, background: 'var(--color-up)' }} />
        <div style={{ width: `${100 - upPct}%`, background: 'var(--color-down)' }} />
      </div>
    </div>
  )
}
```

- [ ] **Step 4: 实现 MarginCard.tsx**

`frontend/src/components/indicators/MarginCard.tsx`：

```tsx
import type { Margin } from '../../types/market'
import LineChart from '../charts/LineChart'
import { useHistoryData } from '../../hooks/useHistoryData'

export default function MarginCard({ data }: { data: Margin }) {
  const { data: history } = useHistoryData('margin', 30)
  const isUp = data.change >= 0
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-2" style={{ color: 'var(--color-blue)' }}>融资融券余额</div>
      <div className="text-xl font-bold font-mono mb-1 text-white">{data.balance.toFixed(0)}{data.unit}</div>
      <div className="text-xs mb-3" style={{ color: isUp ? 'var(--color-up)' : 'var(--color-down)' }}>
        {isUp ? '↑' : '↓'} {Math.abs(data.change).toFixed(1)}{data.unit}
      </div>
      <LineChart data={history} color="var(--color-blue)" height={80} unit="亿" />
    </div>
  )
}
```

- [ ] **Step 5: 实现 BreadthCard.tsx**

`frontend/src/components/indicators/BreadthCard.tsx`：

```tsx
import type { Breadth } from '../../types/market'

export default function BreadthCard({ data }: { data: Breadth }) {
  const pct = (data.ratio * 100).toFixed(1)
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-3" style={{ color: 'var(--color-accent)' }}>市场宽度</div>
      <div className="text-2xl font-bold font-mono mb-1" style={{ color: 'var(--color-accent)' }}>{pct}%</div>
      <div className="text-xs mb-3" style={{ color: 'rgba(255,255,255,0.4)' }}>上涨股票占比</div>
      <div className="flex rounded-full overflow-hidden h-3 mb-2">
        <div style={{ width: `${data.ratio * 100}%`, background: 'var(--color-up)' }} />
        <div style={{ width: `${(1 - data.ratio) * 100}%`, background: 'var(--color-down)' }} />
      </div>
      <div className="flex justify-between text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>
        <span style={{ color: 'var(--color-up)' }}>涨 {data.advance}</span>
        <span style={{ color: 'var(--color-down)' }}>跌 {data.decline}</span>
      </div>
    </div>
  )
}
```

- [ ] **Step 6: 实现 TechnicalCard.tsx**

`frontend/src/components/indicators/TechnicalCard.tsx`：

```tsx
import type { Technical } from '../../types/market'
import LineChart from '../charts/LineChart'
import { useHistoryData } from '../../hooks/useHistoryData'

export default function TechnicalCard({ data }: { data: Technical }) {
  const { data: rsiHistory } = useHistoryData('rsi_14', 30)
  const rsiColor = data.rsi_14 > 70 ? 'var(--color-up)' : data.rsi_14 < 30 ? 'var(--color-down)' : '#34d399'
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-2" style={{ color: '#34d399' }}>RSI / MACD</div>
      <div className="flex justify-between items-center mb-1">
        <div>
          <div className="text-2xl font-bold font-mono" style={{ color: rsiColor }}>{data.rsi_14}</div>
          <div className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>RSI(14)</div>
        </div>
        <div className="text-right">
          <div className="text-sm font-bold" style={{ color: data.macd_signal === '多头' ? 'var(--color-up)' : 'var(--color-down)' }}>
            {data.macd_signal}
          </div>
          <div className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>MACD</div>
        </div>
      </div>
      <LineChart data={rsiHistory} color="#34d399" height={80} />
    </div>
  )
}
```

- [ ] **Step 7: 实现 VolatilityCard.tsx**

`frontend/src/components/indicators/VolatilityCard.tsx`：

```tsx
import type { Volatility } from '../../types/market'

export default function VolatilityCard({ data }: { data: Volatility }) {
  return (
    <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
      <div className="text-xs mb-3" style={{ color: 'var(--color-orange)' }}>历史波动率</div>
      <div className="space-y-3">
        <div>
          <div className="flex justify-between mb-1">
            <span className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>HV20</span>
            <span className="text-sm font-mono font-bold" style={{ color: 'var(--color-orange)' }}>{data.hv_20.toFixed(1)}%</span>
          </div>
          <div className="h-1.5 rounded-full" style={{ background: 'rgba(255,255,255,0.08)' }}>
            <div className="h-full rounded-full" style={{ width: `${Math.min(100, data.hv_20 * 2)}%`, background: 'var(--color-orange)' }} />
          </div>
        </div>
        <div>
          <div className="flex justify-between mb-1">
            <span className="text-xs" style={{ color: 'rgba(255,255,255,0.4)' }}>HV60</span>
            <span className="text-sm font-mono font-bold" style={{ color: 'var(--color-blue)' }}>{data.hv_60.toFixed(1)}%</span>
          </div>
          <div className="h-1.5 rounded-full" style={{ background: 'rgba(255,255,255,0.08)' }}>
            <div className="h-full rounded-full" style={{ width: `${Math.min(100, data.hv_60 * 2)}%`, background: 'var(--color-blue)' }} />
          </div>
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 8: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add frontend/src/components/indicators/
git commit -m "feat: 实现所有指标卡片组件"
```

---

## Task 16: 页面组装

**Files:**
- Create: `frontend/src/pages/LoginPage.tsx`
- Create: `frontend/src/pages/DashboardPage.tsx`

- [ ] **Step 1: 实现 LoginPage.tsx**

`frontend/src/pages/LoginPage.tsx`：

```tsx
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login } from '../lib/api'
import { setToken } from '../lib/auth'

export default function LoginPage() {
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const token = await login(password)
      setToken(token)
      navigate('/')
    } catch {
      setError('密码错误，请重试')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center" style={{ background: 'var(--color-bg)' }}>
      <div className="w-full max-w-sm rounded-2xl p-8" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
        <div className="text-center mb-8">
          <div className="text-2xl font-bold mb-1" style={{ color: 'var(--color-accent)' }}>● A股情绪监控</div>
          <div className="text-sm" style={{ color: 'rgba(255,255,255,0.4)' }}>请输入访问密码</div>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            placeholder="密码"
            className="w-full px-4 py-3 rounded-lg text-white placeholder-white/30 outline-none transition-all"
            style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid var(--color-border)' }}
          />
          {error && <div className="text-sm text-red-400">{error}</div>}
          <button
            type="submit"
            disabled={loading || !password}
            className="w-full py-3 rounded-lg font-bold transition-opacity disabled:opacity-40"
            style={{ background: 'var(--color-accent)', color: '#0a0f1e' }}
          >
            {loading ? '验证中...' : '进入'}
          </button>
        </form>
      </div>
    </div>
  )
}
```

- [ ] **Step 2: 实现 DashboardPage.tsx**

`frontend/src/pages/DashboardPage.tsx`：

```tsx
import { useState } from 'react'
import Navbar from '../components/layout/Navbar'
import TabBar, { type Tab } from '../components/layout/TabBar'
import FearGreedGauge from '../components/indicators/FearGreedGauge'
import IndexCard from '../components/indicators/IndexCard'
import NorthFlowCard from '../components/indicators/NorthFlowCard'
import LimitUpDownCard from '../components/indicators/LimitUpDownCard'
import MarginCard from '../components/indicators/MarginCard'
import BreadthCard from '../components/indicators/BreadthCard'
import TechnicalCard from '../components/indicators/TechnicalCard'
import VolatilityCard from '../components/indicators/VolatilityCard'
import { useMarketSnapshot } from '../hooks/useMarketSnapshot'

export default function DashboardPage() {
  const { data, loading, error, lastUpdated, countdown } = useMarketSnapshot()
  const [tab, setTab] = useState<Tab>('overview')

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: 'var(--color-bg)' }}>
        <div className="text-[var(--color-accent)] animate-pulse">加载市场数据中...</div>
      </div>
    )
  }

  if (error && !data) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: 'var(--color-bg)' }}>
        <div className="text-red-400">{error}</div>
      </div>
    )
  }

  if (!data) return null

  return (
    <div className="min-h-screen" style={{ background: 'var(--color-bg)' }}>
      <Navbar countdown={countdown} stale={data.stale} lastUpdated={lastUpdated} />
      <TabBar active={tab} onChange={setTab} />
      <div className="p-6 space-y-4 max-w-5xl mx-auto">
        <FearGreedGauge data={data.fear_greed} />
        {tab === 'overview' && (
          <div className="grid grid-cols-2 gap-4">
            <IndexCard data={data.indices} />
            <LimitUpDownCard data={data.limit_up_down} />
            <BreadthCard data={data.breadth} />
            <div className="rounded-xl p-4" style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)' }}>
              <div className="text-xs mb-2" style={{ color: 'rgba(255,255,255,0.4)' }}>成交量</div>
              <div className="text-xl font-bold font-mono text-white">{data.volume.sh_vol.toFixed(0)}</div>
              <div className="text-xs" style={{ color: 'rgba(255,255,255,0.3)' }}>{data.volume.unit}</div>
            </div>
          </div>
        )}
        {tab === 'flow' && (
          <div className="grid grid-cols-2 gap-4">
            <NorthFlowCard data={data.north_flow} />
            <MarginCard data={data.margin} />
          </div>
        )}
        {tab === 'technical' && (
          <div className="grid grid-cols-2 gap-4">
            <TechnicalCard data={data.technical} />
            <VolatilityCard data={data.volatility} />
          </div>
        )}
        {data.stale && (
          <div className="text-center text-xs text-yellow-400 py-2">
            ⚠ 数据可能存在延迟，上次成功更新：{lastUpdated?.toLocaleTimeString('zh-CN')}
          </div>
        )}
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add frontend/src/pages/
git commit -m "feat: 实现登录页和仪表板主页"
```

---

## Task 17: 启动脚本

**Files:**
- Create: `scripts/dev.sh`
- Create: `scripts/start.sh`

- [ ] **Step 1: 实现 dev.sh**

`scripts/dev.sh`：

```bash
#!/usr/bin/env bash
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "启动后端开发服务器..."
cd "$ROOT/backend"
uv run uvicorn app.main:app --reload --port 8000 --log-level info &
BACKEND_PID=$!

echo "启动前端开发服务器..."
cd "$ROOT/frontend"
pnpm dev &
FRONTEND_PID=$!

echo ""
echo "后端: http://localhost:8000"
echo "前端: http://localhost:5173"
echo ""
echo "按 Ctrl+C 停止所有服务"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM
wait
```

- [ ] **Step 2: 实现 start.sh**

`scripts/start.sh`：

```bash
#!/usr/bin/env bash
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "构建前端..."
cd "$ROOT/frontend"
pnpm build

echo "启动后端..."
cd "$ROOT/backend"
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

- [ ] **Step 3: 赋予执行权限并 commit**

```bash
chmod +x /Users/bytedance/Documents/test/cc_test/scripts/dev.sh
chmod +x /Users/bytedance/Documents/test/cc_test/scripts/start.sh
cd /Users/bytedance/Documents/test/cc_test
git add scripts/
git commit -m "chore: 添加开发和生产启动脚本"
```

---

## Task 18: 端到端验证

- [ ] **Step 1: 运行所有后端测试**

```bash
cd /Users/bytedance/Documents/test/cc_test/backend
uv run pytest tests/ -v
```

Expected: 所有测试通过，无失败。

- [ ] **Step 2: 前端类型检查**

```bash
cd /Users/bytedance/Documents/test/cc_test/frontend
pnpm tsc --noEmit
```

Expected: 无类型错误。

- [ ] **Step 3: 启动开发服务器验证**

```bash
cd /Users/bytedance/Documents/test/cc_test
bash scripts/dev.sh
```

验证清单：
- 浏览器打开 `http://localhost:5173/login`，显示登录页
- 输入 `.env` 中的 `DASHBOARD_PASSWORD`（`admin123`），跳转到仪表板
- 仪表板显示恐贪指数主视觉（大号数字+进度条）
- Tab 切换「总览/资金流/技术面」正常
- 顶部导航显示倒计时，每 30 秒自动刷新

- [ ] **Step 4: 最终 commit**

```bash
cd /Users/bytedance/Documents/test/cc_test
git add .
git commit -m "chore: 项目完成，端到端验证通过"
```

---

## 自审检查

**Spec 覆盖：**
- ✅ 暗黑科技风（CSS 变量 + 深色主题）
- ✅ 全量指标（恐贪指数、指数涨跌、成交量、涨跌停、北向资金、融资融券、市场宽度、RSI/MACD、历史波动率）
- ✅ 30 秒自动刷新（APScheduler 后端 + setInterval 前端）
- ✅ 历史走势图（ECharts LineChart + useHistoryData）
- ✅ 简单密码保护（JWT + LoginPage）
- ✅ stale 数据标志与前端提示
- ✅ 日志输出到 logs/backend.log
- ✅ scripts/dev.sh 和 scripts/start.sh

**类型一致性：**
- `MarketSnapshot` 在 `types/market.ts` 定义，所有组件通过 props 接收，字段名一致
- `HistoryPoint.date` / `HistoryPoint.value` 在 hooks 和 `LineChart` 中一致使用
- `Tab` 类型从 `TabBar.tsx` 导出，`DashboardPage.tsx` 以 `type Tab` 导入
- `useHistoryData` 返回 `HistoryPoint[]`，`LineChart` 接收 `HistoryPoint[]`，一致
