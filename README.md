# League of Legends Database System

**[English](#-english) | [中文](#-中文)**

---

## English

### Overview

A relational database system built to simulate the core mechanics of League of Legends. This project covers everything from schema design and ER modelling to writing complex analytical queries and visualising the results — treating the game as a data engineering problem.

### Features

- Full ER diagram modelling player accounts, champions, items, matches and match-participant records
- Normalised MySQL schema with foreign key constraints and indexing for query performance
- Advanced SQL queries covering:
  - Champion pick/ban rates across patches
  - Popular item build paths and win-rate correlations
  - Per-player KDA trends, gold efficiency and role performance
- Python ETL pipeline for data cleaning, bulk import and validation
- Data visualisation with pandas and matplotlib (pick-rate heatmaps, item network graphs, performance distributions)

### Tech Stack

| Layer | Tools |
|-------|-------|
| Database | MySQL |
| Query | SQL (CTEs, window functions, aggregations) |
| Data Processing | Python, pandas |
| Visualisation | matplotlib |

### Getting Started

```bash
# Clone the repo
git clone https://github.com/<your-username>/lol-database.git
cd lol-database

# Install Python dependencies
pip install -r requirements.txt

# Set up the database
mysql -u root -p < schema/create_tables.sql
mysql -u root -p lol_db < data/seed_data.sql

# Run the ETL pipeline
python scripts/import_data.py

# Execute sample analytics queries
python scripts/run_analysis.py
```

### Project Structure

```
lol-database/
├── schema/
│   ├── er_diagram.png        # Entity-relationship diagram
│   └── create_tables.sql     # DDL for all tables
├── queries/
│   ├── pick_rates.sql
│   ├── item_builds.sql
│   └── player_performance.sql
├── scripts/
│   ├── import_data.py        # ETL pipeline
│   └── run_analysis.py       # Analytics runner
├── data/
│   └── seed_data.sql
└── notebooks/
    └── visualisation.ipynb   # Charts and plots
```

### Key Queries

**Champion pick rate by patch**
```sql
SELECT
    patch,
    champion_name,
    COUNT(*) AS picks,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY patch), 2) AS pick_rate_pct
FROM match_participants
JOIN champions USING (champion_id)
GROUP BY patch, champion_name
ORDER BY patch, pick_rate_pct DESC;
```

### Skills Demonstrated

- Relational database design (normalisation, ER modelling)
- Writing performant SQL with window functions and CTEs
- Python-based data cleaning and bulk loading
- Translating game domain knowledge into a structured data model

---

## 中文

### 项目简介

这个项目把《英雄联盟》的核心游戏机制"翻译"成了一套关系型数据库。从 ER 图建模、MySQL 建表，到写复杂分析查询、再用 Python 可视化结果，完整走了一遍数据工程的流程。

### 功能亮点

- 完整的 ER 图，覆盖玩家账号、英雄、装备、对局及参与记录等核心实体
- 规范化的 MySQL 表结构，合理设置外键约束和索引
- 进阶 SQL 查询，包括：
  - 各版本英雄选取率 / 禁用率统计
  - 热门出装路线与胜率关联分析
  - 玩家 KDA 趋势、经济效率和位置表现
- Python ETL 脚本，负责数据清洗、批量导入和校验
- 用 pandas + matplotlib 制作可视化图表（选取率热图、装备关联网络图、表现分布图）

### 技术栈

| 层级 | 工具 |
|------|------|
| 数据库 | MySQL |
| 查询 | SQL（CTE、窗口函数、聚合） |
| 数据处理 | Python、pandas |
| 可视化 | matplotlib |

### 快速上手

```bash
# 克隆仓库
git clone https://github.com/<your-username>/lol-database.git
cd lol-database

# 安装 Python 依赖
pip install -r requirements.txt

# 初始化数据库
mysql -u root -p < schema/create_tables.sql
mysql -u root -p lol_db < data/seed_data.sql

# 运行 ETL 管道
python scripts/import_data.py

# 跑分析查询
python scripts/run_analysis.py
```

### 目录结构

```
lol-database/
├── schema/
│   ├── er_diagram.png        # 实体关系图
│   └── create_tables.sql     # 建表 DDL
├── queries/
│   ├── pick_rates.sql        # 英雄选取率
│   ├── item_builds.sql       # 出装路线
│   └── player_performance.sql # 玩家表现
├── scripts/
│   ├── import_data.py        # ETL 流程
│   └── run_analysis.py       # 分析入口
├── data/
│   └── seed_data.sql
└── notebooks/
    └── visualisation.ipynb   # 图表笔记本
```

### 核心查询示例

**按版本统计英雄选取率**
```sql
SELECT
    patch,
    champion_name,
    COUNT(*) AS picks,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (PARTITION BY patch), 2) AS pick_rate_pct
FROM match_participants
JOIN champions USING (champion_id)
GROUP BY patch, champion_name
ORDER BY patch, pick_rate_pct DESC;
```

### 项目收获

- 关系型数据库设计（范式化、ER 建模）
- 用窗口函数和 CTE 写高性能 SQL
- Python 数据清洗与批量入库
- 把游戏业务逻辑转化为结构化数据模型
