"""
generate_data.py — Populate the LoL database with real or synthetic data
Author: Caiyu Qu | github.com/amberquu

━━ Real Dataset (recommended) ━━━━━━━━━━━━━━━━━━━━━━━━
Download from Kaggle:
  https://www.kaggle.com/datasets/datasnaek/league-of-legends
Place "games.csv" in the same folder, then run:
  python generate_data.py

━━ No dataset? ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
The script auto-generates synthetic data as a fallback.
"""
import random, datetime, sqlite3, os
import pandas as pd
import numpy as np

random.seed(42)
np.random.seed(42)

DB = "lol.db"
if os.path.exists(DB):
    os.remove(DB)

# ── Champion & Item reference data ─────────────────────────
CHAMPIONS = [
    ("Jinx","ADC","Physical",6), ("Thresh","Support","Magic",7),
    ("Lee Sin","Jungle","Physical",9), ("Ahri","Mid","Magic",5),
    ("Garen","Top","Physical",2), ("Zed","Mid","Physical",8),
    ("Lux","Support","Magic",4), ("Vi","Jungle","Physical",4),
    ("Caitlyn","ADC","Physical",5), ("Yasuo","Mid","Physical",10),
    ("Darius","Top","Physical",4), ("Soraka","Support","Magic",3),
    ("Ezreal","ADC","Mixed",7), ("Nautilus","Support","Magic",4),
    ("Akali","Mid","Magic",8),
]
ITEMS = [
    ("Infinity Edge",3400,"Damage"), ("Trinity Force",3333,"Damage"),
    ("Rabadon's Deathcap",3600,"Damage"), ("Sunfire Aegis",2900,"Tank"),
    ("Locket of the Iron Solari",2500,"Support"), ("Kraken Slayer",3400,"Damage"),
    ("Lich Bane",3000,"Damage"), ("Warmog's Armor",3100,"Tank"),
    ("Moonstone Renewer",2500,"Support"), ("Stalker's Blade",1000,"Jungle"),
    ("Sorcerer's Shoes",1100,"Boot"), ("Plated Steelcaps",1100,"Boot"),
    ("Zhonya's Hourglass",2600,"Damage"), ("Bloodthirster",3400,"Damage"),
    ("Redemption",2300,"Support"),
]
RANKS   = ["Iron","Bronze","Silver","Gold","Platinum","Diamond","Master"]
REGIONS = ["KR","EUW","NA","CN"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS champions (
    champion_id INTEGER PRIMARY KEY, name TEXT, role TEXT,
    damage_type TEXT, difficulty INTEGER
);
CREATE TABLE IF NOT EXISTS items (
    item_id INTEGER PRIMARY KEY, name TEXT, cost INTEGER, category TEXT
);
CREATE TABLE IF NOT EXISTS players (
    player_id INTEGER PRIMARY KEY, summoner TEXT UNIQUE,
    rank_tier TEXT, rank_lp INTEGER, region TEXT
);
CREATE TABLE IF NOT EXISTS matches (
    match_id INTEGER PRIMARY KEY, played_at TEXT,
    duration INTEGER, patch TEXT,
    team1_kills INTEGER, team2_kills INTEGER,
    first_blood INTEGER, first_tower INTEGER
);
CREATE TABLE IF NOT EXISTS match_participants (
    id INTEGER PRIMARY KEY, match_id INTEGER, player_id INTEGER,
    champion_id INTEGER, team INTEGER, win INTEGER,
    kills INTEGER, deaths INTEGER, assists INTEGER,
    cs INTEGER, gold_earned INTEGER, damage_dealt INTEGER
);
CREATE TABLE IF NOT EXISTS participant_items (
    id INTEGER PRIMARY KEY, participant_id INTEGER,
    item_id INTEGER, slot INTEGER
);
"""

conn = sqlite3.connect(DB)
conn.executescript(SCHEMA)
cur = conn.cursor()

# Insert champion & item reference
for i,(name,role,dtype,diff) in enumerate(CHAMPIONS,1):
    cur.execute("INSERT OR IGNORE INTO champions VALUES(?,?,?,?,?)",(i,name,role,dtype,diff))
for i,(name,cost,cat) in enumerate(ITEMS,1):
    cur.execute("INSERT OR IGNORE INTO items VALUES(?,?,?,?)",(i,name,cost,cat))
conn.commit()

KAGGLE_FILE = "games.csv"

# ══════════════════════════════════════════════════════════
#  REAL DATA MODE — Kaggle "League of Legends Ranked Games"
# ══════════════════════════════════════════════════════════
if os.path.exists(KAGGLE_FILE):
    print(f"[Real data] Loading {KAGGLE_FILE} ...")
    games = pd.read_csv(KAGGLE_FILE).dropna(subset=["gameDuration","winner"]).head(500)

    # Insert synthetic players (dataset has no player info)
    for i in range(1, 201):
        cur.execute("INSERT OR IGNORE INTO players VALUES(?,?,?,?,?)",
            (i, f"Summoner{i:04d}", random.choice(RANKS), random.randint(0,99), random.choice(REGIONS)))
    conn.commit()
    player_ids = list(range(1, 201))

    part_counter = 0
    for idx, row in games.reset_index().iterrows():
        mid = idx + 1
        ts  = datetime.datetime(2024,1,1) + datetime.timedelta(seconds=int(row.get("gameCreation",0)//1000 % 31536000))
        dur = int(row["gameDuration"])
        t1k = int(row.get("t1_championsKills", random.randint(5,30)))
        t2k = int(row.get("t2_championsKills", random.randint(5,30)))
        fb  = int(row.get("firstBlood", random.randint(1,2)))
        ft  = int(row.get("firstTower", random.randint(1,2)))
        cur.execute("INSERT OR IGNORE INTO matches VALUES(?,?,?,?,?,?,?,?)",
            (mid, ts.isoformat(), dur, "14.x", t1k, t2k, fb, ft))

        winner = int(row["winner"])
        pids = random.sample(player_ids, 10)
        for pidx, pid in enumerate(pids):
            part_counter += 1
            team = 1 if pidx < 5 else 2
            win  = 1 if team == winner else 0
            cid  = random.randint(1, len(CHAMPIONS))
            k,d,a = random.randint(0,15), random.randint(0,12), random.randint(0,20)
            cs    = random.randint(50,300)
            gold  = cs*3+k*300+a*150+random.randint(500,2000)
            dmg   = random.randint(5000,60000)
            cur.execute("INSERT INTO match_participants VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (part_counter,mid,pid,cid,team,win,k,d,a,cs,gold,dmg))
            for slot,iid in enumerate(random.sample(range(1,len(ITEMS)+1),6),1):
                cur.execute("INSERT INTO participant_items VALUES(NULL,?,?,?)",(part_counter,iid,slot))

    conn.commit()
    print(f"[Real data] Loaded {len(games)} matches from Kaggle dataset.")

# ══════════════════════════════════════════════════════════
#  SYNTHETIC FALLBACK
# ══════════════════════════════════════════════════════════
else:
    print("[Synthetic] games.csv not found — generating synthetic data.")
    print("  → Download real data: https://www.kaggle.com/datasets/datasnaek/league-of-legends\n")

    for i in range(1, 201):
        cur.execute("INSERT OR IGNORE INTO players VALUES(?,?,?,?,?)",
            (i, f"Summoner{i:04d}", random.choice(RANKS), random.randint(0,99), random.choice(REGIONS)))
    conn.commit()

    PATCHES = ["14.1","14.2","14.3","14.4","14.5"]
    part_counter = 0
    for m in range(1, 501):
        ts  = datetime.datetime(2024, random.randint(1,12), random.randint(1,28),
                                random.randint(0,23), random.randint(0,59))
        cur.execute("INSERT OR IGNORE INTO matches VALUES(?,?,?,?,?,?,?,?)",
            (m, ts.isoformat(), random.randint(1200,3000), random.choice(PATCHES),
             random.randint(5,30), random.randint(5,30), random.randint(1,2), random.randint(1,2)))

        pids = random.sample(range(1,201), 10)
        winning_team = random.randint(1,2)
        for pidx, pid in enumerate(pids):
            part_counter += 1
            team = 1 if pidx < 5 else 2
            win  = 1 if team == winning_team else 0
            cid  = random.randint(1, len(CHAMPIONS))
            k,d,a = random.randint(0,15), random.randint(0,12), random.randint(0,20)
            cs    = random.randint(50,300)
            gold  = cs*3+k*300+a*150+random.randint(500,2000)
            dmg   = random.randint(5000,60000)
            cur.execute("INSERT INTO match_participants VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (part_counter,m,pid,cid,team,win,k,d,a,cs,gold,dmg))
            for slot,iid in enumerate(random.sample(range(1,len(ITEMS)+1),6),1):
                cur.execute("INSERT INTO participant_items VALUES(NULL,?,?,?)",(part_counter,iid,slot))

    conn.commit()
    print(f"[Synthetic] 200 players, 500 matches, {part_counter} participants created.")

conn.close()
print(f"Done! Database saved to: {DB}")
print("Next step: python analysis.py")
