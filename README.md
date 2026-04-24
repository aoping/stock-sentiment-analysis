# 股票情绪分析仪表盘

## 项目概述
这是一个全栈股票市场情绪分析仪表盘项目，提供实时市场数据可视化、情绪指标分析和历史数据查询功能。

## 技术栈
### 前端
- React + TypeScript
- Vite
- Tailwind CSS
- ECharts 数据可视化

### 后端
- Python FastAPI
- AkShare 数据接口
- JWT 认证
- SQLite 数据库

## 安装指南
1. 克隆仓库：
```bash
git clone https://github.com/your-repo/stock-sentiment-dashboard.git
```

2. 安装前端依赖：
```bash
cd frontend
npm install
```

3. 安装后端依赖：
```bash
cd backend
pip install -r requirements.txt
```

## 运行项目
### 开发模式
1. 启动后端服务：
```bash
cd backend
python main.py
```

2. 启动前端开发服务器：
```bash
cd frontend
npm run dev
```

3. 同时启动后端和前端服务：
```bash
 bash scripts/dev.sh
```


## 项目结构
```
stock-sentiment-dashboard/
├── backend/            # 后端服务
│   ├── app/            # 应用核心
│   ├── tests/          # 单元测试
│   ├── main.py         # 入口文件
│   └── pyproject.toml  # 依赖管理
├── frontend/           # 前端应用
│   ├── src/            # 源代码
│   │   ├── components/ # 可复用组件
│   │   ├── pages/      # 页面组件
│   │   └── lib/        # 工具库
│   └── vite.config.ts  # 构建配置
└── docs/               # 设计文档
```

## API文档
后端API文档可通过Swagger UI访问：
```
http://localhost:8000/docs
```

## 开发指南
1. 前端开发：
- 组件放在`src/components`目录
- 页面放在`src/pages`目录
- 自定义hooks放在`src/hooks`目录

2. 后端开发：
- API路由放在`app/api`目录
- 服务层放在`app/services`目录
- 数据库操作放在`app/db`目录

## 贡献
欢迎提交Pull Request，请确保：
- 代码符合现有风格
- 包含必要的测试
- 更新相关文档
