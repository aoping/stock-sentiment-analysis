# A股市场情绪监控表 — 设计文档

**日期：** 2026-04-24  
**状态：** 已批准

---

## 一、项目概述

开发一个 Web 网站，用于实时展示 A 股市场情绪监控指标。前端采用暗黑科技风格，后端通过 akshare 获取 A 股数据，每 30 秒自动刷新，支持历史走势图表和简单密码保护。

---

## 二、技术栈

| 层级 | 技术选型 |
|------|---------|
| 前端框架 | React 19 + TypeScript + Vite |
| UI 样式 | Tailwind CSS v4 |
| 图表库 | ECharts（Apache ECharts，金融场景支持最佳） |
| 后端框架 | FastAPI（Python） |
| 数据获取 | akshare |
| 数据存储 | 内存缓存（快照） + SQLite（历史数据） |
| 认证 | JWT Token（简单密码保护） |
| 包管理 | uv（后端） / pnpm（前端） |

---

## 三、项目结构

```
cc_test/
├── frontend/                    # React + TypeScript + Vite
│   ├── src/
│   │   ├── pages/
│   │   │   ├── LoginPage.tsx    # 登录页
│   │   │   └── DashboardPage.tsx # 主仪表板页
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   │   ├── Navbar.tsx
│   │   │   │   └── TabBar.tsx
│   │   │   ├── indicators/
│   │   │   │   ├── FearGreedGauge.tsx   # 恐贪指数主视觉
│   │   │   │   ├── IndexCard.tsx        # 指数涨跌卡片
│   │   │   │   ├── NorthFlowCard.tsx    # 北向资金卡片
│   │   │   │   ├── LimitUpDownCard.tsx  # 涨跌停卡片
│   │   │   │   ├── MarginCard.tsx       # 融资融券卡片
│   │   │   │   ├── BreadthCard.tsx      # 市场宽度卡片
│   │   │   │   ├── TechnicalCard.tsx    # RSI/MACD卡片
│   │   │   │   └── VolatilityCard.tsx   # 历史波动率卡片
│   │   │   └── charts/
│   │   │       └── LineChart.tsx        # 通用历史走势折线图
│   │   ├── hooks/
│   │   │   ├── useMarketSnapshot.ts     # 快照数据轮询
│   │   │   └── useHistoryData.ts        # 历史数据获取
│   │   ├── types/
│   │   │   └── market.ts                # 所有数据类型定义
│   │   ├── lib/
│   │   │   ├── api.ts                   # API 请求封装
│   │   │   └── auth.ts                  # Token 管理
│   │   └── main.tsx
│   ├── index.html
│   ├── vite.config.ts
│   └── package.json
│
├── backend/                     # FastAPI + Python
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── api/
│   │   │   ├── market.py        # /api/market/* 路由
│   │   │   └── auth.py          # /api/auth/* 路由
│   │   ├── services/
│   │   │   ├── akshare_client.py  # akshare 调用封装
│   │   │   ├── fear_greed.py      # 恐贪指数计算逻辑
│   │   │   └── scheduler.py       # 后台定时任务（30秒刷新）
│   │   ├── cache/
│   │   │   └── memory_cache.py    # 内存缓存（TTL 管理）
│   │   ├── db/
│   │   │   ├── database.py        # SQLite 连接
│   │   │   └── history_repo.py    # 历史数据读写
│   │   └── auth/
│   │       └── jwt_handler.py     # JWT 生成与验证
│   ├── pyproject.toml
│   └── .env.example
│
├── docs/
│   └── superpowers/specs/
│       └── 2026-04-24-a-stock-sentiment-dashboard-design.md
├── scripts/
│   ├── start.sh                 # 一键启动前后端
│   └── dev.sh                   # 开发模式启动
└── logs/                        # 运行日志输出目录
```

---

## 四、UI 设计

### 视觉风格
- **主题**：暗黑科技风
- **背景色**：`#0a0f1e`（深海蓝黑）
- **主强调色**：`#00d4ff`（霓虹青）
- **上涨色**：`#ff6b35`（橙红，A股习惯红涨绿跌）
- **下跌色**：`#39d353`（霓虹绿）
- **辅助色**：`#a78bfa`（紫）、`#fb923c`（橙）、`#60a5fa`（蓝）
- **字体**：系统等宽字体（数字）+ 系统无衬线（标签）

### 页面结构

**登录页（`/login`）**
- 居中卡片，输入密码，POST `/api/auth/login`，成功后跳转 `/`

**仪表板页（`/`）**
- **顶部导航**：站名 + 实时时钟 + 刷新倒计时
- **Tab 栏**：`总览` / `资金流` / `技术面`
- **主视觉区**：恐贪指数大号数字 + 渐变进度条（极度恐惧 → 极度贪婪）+ 状态标签
- **指标网格**（2列）：各指标卡片，含当前值 + 迷你走势图
- **Tab: 总览**：指数涨跌、涨跌停、市场宽度、成交量
- **Tab: 资金流**：北向资金（沪/深/合计）走势、融资融券余额走势
- **Tab: 技术面**：RSI(14)走势、MACD信号、历史波动率HV20/HV60

---

## 五、数据层设计

### 后端 API

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/auth/login` | POST | 密码验证，返回 JWT |
| `/api/market/snapshot` | GET | 当前所有指标快照（含认证） |
| `/api/market/history` | GET | 历史数据，参数：`indicator`、`days` |

### 快照数据结构

```typescript
interface MarketSnapshot {
  timestamp: string                      // ISO 8601，如 "2026-04-24T14:32:05"
  stale: boolean                         // true 表示 akshare 抓取失败，返回缓存旧数据
  fear_greed: { value: number; label: string }
  indices: {
    sh: { current: number; change_pct: number }
    sz: { current: number; change_pct: number }
    cyb: { current: number; change_pct: number }
  }
  volume: { sh_vol: number; sz_vol: number; unit: string }
  limit_up_down: { limit_up: number; limit_down: number }
  north_flow: { sh: number; sz: number; total: number; unit: string }
  margin: { balance: number; change: number; unit: string }
  breadth: { advance: number; decline: number; ratio: number }
  technical: { rsi_14: number; macd_signal: string }
  volatility: { hv_20: number; hv_60: number }
}
```

### akshare 数据映射

| 指标 | akshare 函数 | 备注 |
|------|-------------|------|
| 上证/深证/创业板指数 | `ak.stock_zh_index_daily()` | |
| 涨跌停家数 | `ak.stock_limit_up_down()` | 交易时间内有效 |
| 北向资金净流入 | `ak.stock_hsgt_north_net_flow_in()` | |
| 融资融券余额 | `ak.stock_margin_detail()` | T+1 数据 |
| 市场涨跌家数 | `ak.stock_advance_decline()` | |
| 成交量 | 从指数行情中提取 | |
| 恐贪指数 | 复合计算 | 见下方 |

### 恐贪指数计算方式

综合以下 5 个子指标加权平均（各20%）：
1. 涨跌停比：`limit_up / (limit_up + limit_down) * 100`
2. 北向资金：近5日净流入标准化到0-100
3. 市场宽度：`advance / (advance + decline) * 100`
4. 成交量偏离：当日量/20日均量，标准化到0-100
5. RSI(14)：直接使用上证指数 RSI(14)

---

## 六、缓存与调度

- 后端启动时立即执行一次全量数据抓取
- APScheduler 每 30 秒触发一次全量刷新，结果写入内存缓存
- 历史数据每日收盘后写入 SQLite（每天一条记录）
- 前端通过 `setInterval` 每 30 秒 GET `/api/market/snapshot`
- akshare 请求失败时，返回缓存中的最后一条有效数据，并在响应中标注 `stale: true`

---

## 七、认证设计

- 后端读取环境变量 `DASHBOARD_PASSWORD`
- POST `/api/auth/login` 接收 `{ password: string }`，匹配后返回 JWT（24小时有效期）
- 前端将 Token 存入 `localStorage`，所有 API 请求带 `Authorization: Bearer <token>`
- Token 过期或无效时，前端跳转 `/login`

---

## 八、错误处理

- akshare 抓取失败：记录日志，返回缓存旧数据，快照中附带 `stale: true` 标志
- 前端轮询失败：显示"数据更新失败，上次更新时间：XX:XX"提示，不清空已有数据
- 认证失败：HTTP 401，前端跳转登录页
- 非交易时段：akshare 部分接口无数据，返回最近一个交易日数据

---

## 九、日志

- 后端所有服务使用 Python `logging` 模块
- 日志输出到 `logs/backend.log`（按日滚动）
- 前端构建产物中无 `console.log`

---

## 十、启动方式

```bash
# 开发模式（分别启动）
scripts/dev.sh

# 生产模式（一键启动）
scripts/start.sh
```

后端默认端口：`8000`，前端开发服务器端口：`5173`。

---

## 十一、待确认事项

无。所有设计决策均已在头脑风暴中与用户确认。
