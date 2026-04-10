"""
analysis.py — Query & visualise the LoL database
Run: python generate_data.py   (first)
     python analysis.py
"""
import sqlite3, os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

DB = "lol.db"
if not os.path.exists(DB):
    print("Run generate_data.py first.")
    exit()

conn = sqlite3.connect(DB)

# ── 1. Champion Pick Rate ───────────────────────────────────
pick_rate = pd.read_sql("""
    SELECT c.name, c.role,
           COUNT(*) AS picks,
           ROUND(AVG(mp.win)*100, 1) AS win_rate,
           ROUND(AVG(mp.kills), 2)   AS avg_kills,
           ROUND(AVG(mp.deaths), 2)  AS avg_deaths
    FROM match_participants mp
    JOIN champions c ON mp.champion_id = c.champion_id
    GROUP BY c.champion_id
    ORDER BY picks DESC
""", conn)

# ── 2. Most Common Items per Role ───────────────────────────
item_by_role = pd.read_sql("""
    SELECT c.role, i.name AS item, COUNT(*) AS times_built
    FROM participant_items pi
    JOIN match_participants mp ON pi.participant_id = mp.id
    JOIN champions c  ON mp.champion_id = c.champion_id
    JOIN items i      ON pi.item_id = i.item_id
    GROUP BY c.role, i.item_id
    ORDER BY c.role, times_built DESC
""", conn)

# ── 3. KDA by Rank ──────────────────────────────────────────
kda_by_rank = pd.read_sql("""
    SELECT p.rank_tier,
           ROUND(AVG(mp.kills + mp.assists * 0.5), 2)   AS avg_kda,
           ROUND(AVG(mp.cs), 1)                          AS avg_cs,
           ROUND(AVG(mp.gold_earned), 0)                 AS avg_gold
    FROM match_participants mp
    JOIN players p ON mp.player_id = p.player_id
    GROUP BY p.rank_tier
    ORDER BY avg_gold DESC
""", conn)

# ── 4. Match Duration Distribution ─────────────────────────
durations = pd.read_sql("SELECT duration/60.0 AS minutes FROM matches", conn)

conn.close()

# ── PLOT ────────────────────────────────────────────────────
plt.style.use("seaborn-v0_8-whitegrid")
fig = plt.figure(figsize=(16, 12))
fig.suptitle("League of Legends — Database Analysis", fontsize=16, fontweight="bold", y=0.98)
gs = gridspec.GridSpec(2, 2, hspace=0.45, wspace=0.35)

# (A) Top 10 pick rates
ax1 = fig.add_subplot(gs[0, 0])
top10 = pick_rate.head(10)
bars = ax1.barh(top10["name"], top10["picks"], color="#5B8FF9")
ax1.set_title("Top 10 Champion Pick Rates", fontweight="bold")
ax1.set_xlabel("Total Picks")
ax1.invert_yaxis()
for bar, wr in zip(bars, top10["win_rate"]):
    ax1.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
             f"{wr}% WR", va="center", fontsize=8, color="#666")

# (B) Win rate by role
ax2 = fig.add_subplot(gs[0, 1])
wr_role = pick_rate.groupby("role")["win_rate"].mean().sort_values(ascending=False)
ax2.bar(wr_role.index, wr_role.values, color=["#5B8FF9","#5AD8A6","#F6BD16","#E8684A","#9270CA"])
ax2.set_title("Average Win Rate by Role", fontweight="bold")
ax2.set_ylabel("Win Rate (%)")
ax2.set_ylim(0, 80)
for i, v in enumerate(wr_role.values):
    ax2.text(i, v+0.5, f"{v:.1f}%", ha="center", fontsize=9)

# (C) KDA & Gold by rank tier
ax3 = fig.add_subplot(gs[1, 0])
rank_order = ["Iron","Bronze","Silver","Gold","Platinum","Diamond","Master"]
kda_sorted = kda_by_rank.set_index("rank_tier").reindex(rank_order).dropna()
ax3.plot(kda_sorted.index, kda_sorted["avg_cs"], marker="o", color="#5B8FF9", label="Avg CS")
ax3b = ax3.twinx()
ax3b.plot(kda_sorted.index, kda_sorted["avg_gold"]/1000, marker="s", color="#E8684A", label="Avg Gold (k)")
ax3.set_title("CS & Gold Earned by Rank", fontweight="bold")
ax3.set_ylabel("Avg CS", color="#5B8FF9")
ax3b.set_ylabel("Avg Gold (k)", color="#E8684A")
ax3.tick_params(axis="x", rotation=30)
lines1, labels1 = ax3.get_legend_handles_labels()
lines2, labels2 = ax3b.get_legend_handles_labels()
ax3.legend(lines1+lines2, labels1+labels2, loc="upper left", fontsize=8)

# (D) Match duration histogram
ax4 = fig.add_subplot(gs[1, 1])
ax4.hist(durations["minutes"], bins=20, color="#5AD8A6", edgecolor="white")
ax4.set_title("Match Duration Distribution", fontweight="bold")
ax4.set_xlabel("Duration (minutes)")
ax4.set_ylabel("Number of Matches")
ax4.axvline(durations["minutes"].mean(), color="#E8684A", linestyle="--", label=f"Mean: {durations['minutes'].mean():.1f} min")
ax4.legend()

plt.savefig("lol_analysis.png", dpi=150, bbox_inches="tight")
print("Saved: lol_analysis.png")
plt.show()

# ── Print summary tables ────────────────────────────────────
print("\n── Top 5 Champions ──")
print(pick_rate[["name","role","picks","win_rate","avg_kills","avg_deaths"]].head())
print("\n── Performance by Rank ──")
print(kda_sorted)
