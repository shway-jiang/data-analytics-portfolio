"""Build the findings charts for the Thunder Bay grocery price tracker.

Input : data/grocery_TB_2026-10-29_to_2026-12-03.csv (one row per store, item and day)
Output: charts/*.png and analysis/summary.csv

Run from the grocery-price-tracker folder:  python analysis/make_charts.py
"""
import re
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "grocery_TB_2026-10-29_to_2026-12-03.csv"
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)

# ---- style (light theme) -------------------------------------------------
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
STORE_COLOR = {  # fixed per store, never by rank
    "walmart": "#257de0", "superstore": "#f47230", "nofrills": "#00b894",
    "metro": "#f2a600", "safeway": "#ee7fac",
}
STORE_NAME = {"walmart": "Walmart", "superstore": "Superstore", "nofrills": "No Frills",
              "metro": "Metro", "safeway": "Safeway"}
plt.rcParams.update({
    "font.family": "Inter", "font.size": 11, "text.color": INK,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlesize": 14,
    "axes.titleweight": "semibold", "axes.titlelocation": "left",
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "savefig.dpi": 160, "figure.facecolor": "white",
})

def subtitle(ax, text):
    ax.text(0, 1.02, text, transform=ax.transAxes, color=INK2, fontsize=10, va="bottom")

def save(fig, name, note):
    fig.text(0.01, -0.04, note, color=INK2, fontsize=8.5, ha="left", va="top")
    fig.savefig(OUT / name, bbox_inches="tight")
    plt.close(fig)

# ---- data ------------------------------------------------------------------
df = pd.read_csv(DATA)
df["date"] = pd.to_datetime(df["date"])
ok = df[df["status"] == "ok"].copy()
# One known bad reading: Safeway beef on 2026-12-03 shows $51.10/kg (pack ~$11.99).
ok = ok[~((ok["store"] == "safeway") & (ok["item_id"] == "beef") & (ok["unit_price"] > 40))]

# Fixed-size packs: recompute the unit price from the shelf price and pack size.
# A few saved unit prices don't match the shelf price (e.g. Metro pasta from Nov 5),
# so price / size is the more reliable figure. By-weight items ("per kg") keep the
# per-kg unit price read from the page.
def pack_qty(size):
    m = re.match(r"([\d.]+)\s*(kg|g|L|mL|lb|ea)\b", str(size))
    if not m:
        return None
    v, u = float(m.group(1)), m.group(2)
    return {"kg": v, "g": v / 1000, "L": v, "mL": v / 1000, "lb": v * 0.45359, "ea": v}[u]

q = ok["size"].map(pack_qty)
fixed = q.notna()
ok.loc[fixed, "unit_price"] = (ok.loc[fixed, "price"] / q[fixed]).round(2)

# Standard basket: each item's unit price x a fixed quantity, so stores compare
# on the same amounts even though pack sizes differ.
QTY = {"milk": 4, "eggs": 12, "bread": 0.6, "bananas": 1, "chicken": 1, "beef": 1,
       "rice": 2, "pasta": 0.9, "butter": 0.454, "cheese": 0.4, "apples": 1.36,
       "potatoes": 4.54, "carrots": 0.907, "tomatoes": 0.796, "peanutbutter": 1}
ok["cost"] = ok["unit_price"] * ok["item_id"].map(QTY)
basket = ok.groupby(["date", "store"]).agg(cost=("cost", "sum"), n=("cost", "size")).reset_index()
basket = basket[basket["n"] == 15]  # only days where all 15 items were read

NOTE = ("Source: daily online prices, 5 Thunder Bay stores, Oct 29 - Dec 3, 2026. "
        "Each store's own fixed product per item.")

# ---- 1. average basket by store ------------------------------------------
avg = basket.groupby("store")["cost"].mean().sort_values()
fig, ax = plt.subplots(figsize=(8, 4.2))
y = range(len(avg))
ax.barh(y, avg.values, color=[STORE_COLOR[s] for s in avg.index], height=0.6)
ax.set_yticks(list(y), [STORE_NAME[s] for s in avg.index])
for i, v in enumerate(avg.values):
    ax.text(v + 1, i, f"${v:,.2f}", va="center", color=INK, fontsize=10.5)
ax.set_xlim(0, avg.max() * 1.15)
ax.invert_yaxis(); ax.grid(axis="y", visible=False)
ax.set_xlabel("Average cost of the 15-item basket (CAD)")
ax.set_title("Walmart had the cheapest basket; Safeway cost about 30% more", pad=24)
subtitle(ax, "Average over days when all 15 items were read")
save(fig, "1_basket_by_store.png", NOTE)

# ---- 2. basket over time ---------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.8))
for s in avg.index[::-1]:
    d = basket[basket["store"] == s].set_index("date")["cost"]
    d = d.reindex(pd.date_range(df["date"].min(), df["date"].max()))  # gaps stay gaps
    ax.plot(d.index, d.values, color=STORE_COLOR[s], linewidth=2, label=STORE_NAME[s])
    last = d.dropna()
    nudge = {"superstore": -1.6, "nofrills": 1.6}.get(s, 0)
    ax.text(last.index[-1] + pd.Timedelta(days=0.6), last.iloc[-1] + nudge, STORE_NAME[s],
            color=INK, fontsize=9.5, va="center")
ax.set_xlim(df["date"].min(), df["date"].max() + pd.Timedelta(days=5))
ax.set_ylabel("Basket cost (CAD)")
ax.legend(loc="upper left", ncols=5, frameon=False, fontsize=9, bbox_to_anchor=(0, 1.0))
ax.set_ylim(70, 115)
ax.set_title("Walmart's basket barely moved; the others rose and fell with sales", pad=24)
subtitle(ax, "Daily cost of the 15-item basket; gaps are days with failed reads")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.TH))
save(fig, "2_basket_over_time.png", NOTE)

# ---- 3. price changes by weekday --------------------------------------------
ok = ok.sort_values("date")
ok["prev"] = ok.groupby(["store", "item_id"])["unit_price"].shift()
chg = ok[ok["prev"].notna() & ((ok["unit_price"] - ok["prev"]).abs() / ok["prev"] > 0.02)]
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
wk = chg["date"].dt.day_name().value_counts().reindex(days, fill_value=0)
fig, ax = plt.subplots(figsize=(8, 4.2))
colors = ["#257de0" if d == "Thursday" else "#b6d5f8" for d in days]
ax.bar([d[:3] for d in days], wk.values, color=colors, width=0.6)
for i, v in enumerate(wk.values):
    ax.text(i, v + 1, str(v), ha="center", color=INK, fontsize=10.5)
ax.grid(axis="x", visible=False); ax.set_ylim(0, wk.max() * 1.18)
ax.set_ylabel("Price changes (more than 2%)")
ax.set_title(f"{wk['Thursday']} of {wk.sum()} price changes happened on a Thursday", pad=24)
subtitle(ax, "Weekly grocery flyers run Thursday to Wednesday")
save(fig, "3_price_changes_by_weekday.png", NOTE)

# ---- 4. meat price swings ---------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
for ax, item, label in [(axes[0], "chicken", "Chicken breast"), (axes[1], "beef", "Lean ground beef")]:
    for s in avg.index[::-1]:
        d = ok[(ok["store"] == s) & (ok["item_id"] == item)].set_index("date")["unit_price"]
        d = d.reindex(pd.date_range(df["date"].min(), df["date"].max()))
        ax.plot(d.index, d.values, color=STORE_COLOR[s], linewidth=2, label=STORE_NAME[s])
    ax.set_title(label, fontsize=12)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.TH))
axes[0].set_ylabel("Price per kg (CAD)")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper left", ncols=5, frameon=False, fontsize=9.5, bbox_to_anchor=(0.01, 0.9))
fig.suptitle("Sales cut meat prices by up to half, then prices went back up",
             x=0.01, ha="left", fontsize=14, fontweight="semibold", color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.86))
save(fig, "4_meat_price_swings.png", NOTE)

# ---- 5. gap to cheapest store by item -----------------------------------------
med = ok.groupby(["item_id", "store"])["unit_price"].median().unstack()
pct = (med.div(med.min(axis=1), axis=0) - 1) * 100
order = ["walmart", "superstore", "nofrills", "metro", "safeway"]
pct = pct[order].sort_values("safeway")
fig, ax = plt.subplots(figsize=(9, 6))
im = ax.imshow(pct.values, cmap="Blues", vmin=0, vmax=max(100, pct.values.max()), aspect="auto")
ax.set_xticks(range(5), [STORE_NAME[s] for s in order])
ax.set_yticks(range(len(pct)), [i.replace("peanutbutter", "peanut butter") for i in pct.index])
ax.grid(False)
for r in range(pct.shape[0]):
    for c in range(pct.shape[1]):
        v = pct.values[r, c]
        txt = "cheapest" if v < 0.5 else f"+{v:.0f}%"
        ax.text(c, r, txt, ha="center", va="center", fontsize=9,
                color="white" if v > 60 else INK)
ax.set_title("How much more each store charged than the cheapest one", pad=24)
subtitle(ax, "Median unit price per item; milk, eggs and butter were within 7%, potatoes, carrots and meat were not")
for sp in ax.spines.values(): sp.set_visible(False)
save(fig, "5_gap_to_cheapest_by_item.png",
     NOTE + " Safeway bananas are organic (no regular bananas sold online).")

# ---- summary table -------------------------------------------------------------
summary = pd.DataFrame({
    "avg_basket_cad": basket.groupby("store")["cost"].mean().round(2),
    "full_days": basket.groupby("store").size(),
    "price_changes": chg.groupby("store").size(),
    "sale_rate_pct": (ok.groupby("store")["on_sale"].mean() * 100).round(1),
}).loc[avg.index]
summary.to_csv(ROOT / "analysis" / "summary.csv")
print(summary)
print("weekday changes:", wk.to_dict())

# ---- numbers quoted in the README ------------------------------------------------
wide = basket.pivot(index="date", columns="store", values="cost")
cheapest_day = wide.idxmin(axis=1)
pick = ok.pivot_table(index=["date", "item_id"], columns="store", values="cost").min(axis=1)
pick = pick.groupby("date").agg(["sum", "count"])
sales = ok[ok["on_sale"] & (ok["regular_price"] > ok["price"])]
depth = ((1 - sales["price"] / sales["regular_price"]) * 100).groupby(sales["store"]).mean()
print("walmart cheapest on", (cheapest_day == "walmart").sum(), "of", len(wide), "days")
print(wide[cheapest_day != "walmart"].round(2))
print("cherry-pick basket:", round(pick[pick["count"] == 15]["sum"].mean(), 2))
print("sale depth %:", depth.round(1).to_dict())
print("price changes total:", len(chg), "thursday:", int(wk["Thursday"]))
print(med.round(2).loc[["milk", "eggs", "butter", "potatoes"]])
print(pct.round(0).loc[["milk", "eggs", "butter"]])

# ---- shopping tip: items at least 5% cheaper than Walmart on the same day -------------
wm = ok[ok["store"] == "walmart"][["date", "item_id", "unit_price"]].rename(columns={"unit_price": "walmart"})
other = ok[ok["store"] != "walmart"].merge(wm, on=["date", "item_id"])
other["saving_pct"] = (1 - other["unit_price"] / other["walmart"]) * 100
tip = (other[other["saving_pct"] >= 5]
       .groupby(["item_id", "store"])
       .agg(days_cheaper=("date", "nunique"), avg_saving_pct=("saving_pct", "mean"),
            share_on_sale=("on_sale", "mean"))
       .join(other.groupby(["item_id", "store"])["date"].nunique().rename("days_read"))
       .round(1))
tip.to_csv(ROOT / "analysis" / "cheaper_than_walmart.csv")
print(tip)
best = ok.groupby(["store", "item_id"])["cost"].min().groupby("store").sum().round(2)
print("every item at its lowest price:", best.to_dict())
print("cheapest real day:", basket.groupby("store")["cost"].min().round(2).to_dict())
