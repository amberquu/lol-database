# League of Legends Match Database

A relational database system that models League of Legends ranked match data — including champions, players, items, and match statistics — with SQL-powered analytics and multi-panel visualisations.

![Analysis Preview](lol_analysis.png)

## Overview

This project demonstrates end-to-end database design and analytical querying using real-world gaming data. It covers schema design, data ingestion (real or synthetic), and visual analysis with Python.

**Tech Stack:** Python · SQLite · pandas · matplotlib · SQL

## Features

- Normalised 6-table schema: `champions`, `items`, `players`, `matches`, `match_participants`, `participant_items`
- Supports **real Kaggle dataset** or auto-generates **synthetic fallback data**
- Champion pick rate & win rate analysis by role
- Player performance (CS, gold earned) segmented by rank tier
- Item build patterns by champion role
- Match duration distribution

## Project Structure

```
lol-database/
├── generate_data.py   # Creates lol.db (real or synthetic data)
├── analysis.py        # Queries DB and generates visualisations
├── schema.sql         # Reference schema (MySQL-compatible)
├── lol_analysis.png   # Output chart (generated after running)
└── README.md
```

## Getting Started

### Option A — Real Data (Recommended)

1. Download the dataset from Kaggle:  
   [League of Legends Ranked Games](https://www.kaggle.com/datasets/datasnaek/league-of-legends)

2. Place `games.csv` in this folder.

3. Run:
   ```bash
   pip install pandas numpy matplotlib
   python generate_data.py
   python analysis.py
   ```

### Option B — Synthetic Data (No download needed)

Just run the scripts — if `games.csv` is not found, the script automatically generates 200 players and 500 matches.

```bash
pip install pandas numpy matplotlib
python generate_data.py
python analysis.py
```

## Database Schema

| Table | Key Columns |
|---|---|
| `champions` | champion_id, name, role, damage_type, difficulty |
| `items` | item_id, name, cost, category |
| `players` | player_id, summoner, rank_tier, rank_lp, region |
| `matches` | match_id, played_at, duration, patch, team kills |
| `match_participants` | kills, deaths, assists, cs, gold_earned, damage_dealt |
| `participant_items` | links participants to items with slot info |

## Sample Visualisations

- **Top 10 Champion Pick Rates** — horizontal bar with win rate labels
- **Win Rate by Role** — ADC / Jungle / Mid / Support / Top comparison
- **CS & Gold by Rank Tier** — dual-axis line chart (Iron → Master)
- **Match Duration Distribution** — histogram with mean marker

## Author

Caiyu Qu · [github.com/amberquu](https://github.com/amberquu)
