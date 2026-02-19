"""
============================================================
  LOS ANGELES CRIME DATA ANALYSIS (2020 – 2023)
  Author : Faraz Alam  |  kaalicoder@gmail.com
  GitHub : https://github.com/mohamedfarazalam
  LinkedIn: https://www.linkedin.com/in/alam-faraz/
============================================================
"""

# ── Standard & third-party imports ──────────────────────────────────────────
import warnings, os
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
import seaborn as sns
from scipy import stats

# ── Output directory ─────────────────────────────────────────────────────────
OUT = "c:/Users/faraz/Desktop/Data set/LA_crimes_data/visuals"
os.makedirs(OUT, exist_ok=True)

# ════════════════════════════════════════════════════════════════════════════
#  MCKINSEY-STYLE THEME
# ════════════════════════════════════════════════════════════════════════════
MCKINSEY_BLUE  = "#003366"   # deep navy
ACCENT_BLUE    = "#0066CC"   # mid blue
LIGHT_BLUE     = "#CCE5FF"   # pale blue fill
HIGHLIGHT      = "#E8283C"   # red accent (sparingly)
DARK_GRAY      = "#1A1A1A"
MID_GRAY       = "#555555"
LIGHT_GRAY     = "#EEEEEE"
WHITE          = "#FFFFFF"

BLUE_PALETTE   = [MCKINSEY_BLUE, ACCENT_BLUE, "#3399FF", "#66B2FF", LIGHT_BLUE,
                  "#99CCFF", "#B3D9FF", "#CCE5FF", "#E0F0FF"]
DIVERGING      = [HIGHLIGHT, WHITE, MCKINSEY_BLUE]

def mckinsey_style(ax, title="", subtitle="", xlabel="", ylabel="",
                   grid_axis="y", hide_top_right=True, fontsize_title=12):
    """Apply consistent McKinsey-style formatting to any Axes."""
    ax.set_facecolor(WHITE)
    ax.get_figure().patch.set_facecolor(WHITE)

    if title and subtitle:
        # Two-line title: bold main title + lighter subtitle on next line
        ax.set_title(f"{title}\n{subtitle}",
                     fontsize=fontsize_title, fontweight="bold",
                     color=DARK_GRAY, pad=6, loc="left",
                     linespacing=1.4)
        # Override subtitle color via rich text hack using two separate text calls
        # Instead just use two-line title — tight_layout will handle the space
    elif title:
        ax.set_title(title, fontsize=fontsize_title, fontweight="bold",
                     color=DARK_GRAY, pad=6, loc="left")

    if xlabel:
        ax.set_xlabel(xlabel, fontsize=9, color=MID_GRAY, labelpad=6)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9, color=MID_GRAY, labelpad=6)

    ax.tick_params(axis="both", labelsize=9, colors=MID_GRAY)
    for spine in ax.spines.values():
        spine.set_visible(False)
    if hide_top_right:
        ax.spines["bottom"].set_visible(True)
        ax.spines["bottom"].set_color(LIGHT_GRAY)
        ax.spines["left"].set_visible(True)
        ax.spines["left"].set_color(LIGHT_GRAY)

    if grid_axis == "y":
        ax.yaxis.grid(True, color=LIGHT_GRAY, linewidth=0.7, zorder=0)
        ax.set_axisbelow(True)
    elif grid_axis == "x":
        ax.xaxis.grid(True, color=LIGHT_GRAY, linewidth=0.7, zorder=0)
        ax.set_axisbelow(True)
    elif grid_axis == "both":
        ax.grid(True, color=LIGHT_GRAY, linewidth=0.7, zorder=0)
        ax.set_axisbelow(True)
    else:
        ax.grid(False)

def add_value_labels(ax, fmt="{:.0f}", fontsize=8, color=DARK_GRAY,
                     rotation=0, padding=3):
    """Annotate bar chart with value labels."""
    for p in ax.patches:
        h = p.get_height()
        if h > 0:
            ax.annotate(fmt.format(h),
                        (p.get_x() + p.get_width() / 2, h + padding),
                        ha="center", va="bottom", fontsize=fontsize,
                        color=color, rotation=rotation)

def save_fig(fig, name, dpi=150):
    path = f"{OUT}/{name}.png"
    fig.savefig(path, dpi=dpi, bbox_inches="tight",
                facecolor=WHITE, edgecolor="none")
    plt.close(fig)
    print(f"  OK  Saved: {path}")


# ════════════════════════════════════════════════════════════════════════════
#  1.  LOAD & CLEAN
# ════════════════════════════════════════════════════════════════════════════
print("\n[1/12] Loading data ...")
DATA_PATH = "c:/Users/faraz/Desktop/Data set/LA_crimes_data/Crime_Data_from_2020_to_Present.csv"
df = pd.read_csv(DATA_PATH, low_memory=False)

# ── Parse dates ─────────────────────────────────────────────────────────────
df["DATE OCC"]  = pd.to_datetime(df["DATE OCC"],  format="%m/%d/%Y %I:%M:%S %p", errors="coerce")
df["Date Rptd"] = pd.to_datetime(df["Date Rptd"], format="%m/%d/%Y %I:%M:%S %p", errors="coerce")

# ── Time features ────────────────────────────────────────────────────────────
df["Year"]      = df["DATE OCC"].dt.year
df["Month"]     = df["DATE OCC"].dt.month
df["Month_Name"]= df["DATE OCC"].dt.month_name()
df["DayOfWeek"] = df["DATE OCC"].dt.day_name()
df["Hour"]      = (df["TIME OCC"] // 100).clip(0, 23)
df["Quarter"]   = df["DATE OCC"].dt.quarter
df["YearMonth"] = df["DATE OCC"].dt.to_period("M")

# ── Reporting delay (days) ───────────────────────────────────────────────────
df["Report_Delay"] = (df["Date Rptd"] - df["DATE OCC"]).dt.days.clip(0, 365)

# ── Clean victim age (LAPD uses 0 for unknown) ───────────────────────────────
df["Vict Age Clean"] = df["Vict Age"].replace(0, np.nan)
df["Vict Age Clean"] = df["Vict Age Clean"].where(df["Vict Age Clean"].between(1, 110))

# ── Victim Sex – keep only M / F / X ────────────────────────────────────────
df["Vict Sex Clean"] = df["Vict Sex"].where(df["Vict Sex"].isin(["M","F","X"]))

# ── Descent labels ───────────────────────────────────────────────────────────
descent_map = {
    "H": "Hispanic/Latino", "W": "White", "B": "Black",
    "A": "Asian",           "O": "Other", "X": "Unknown",
    "K": "Korean",          "F": "Filipino", "C": "Chinese",
    "J": "Japanese",        "V": "Vietnamese", "I": "Am. Indian",
    "Z": "Asian Indian",    "P": "Pacific Islander", "U": "Hawaiian",
    "D": "Cambodian",       "L": "Laotian", "G": "Guamanian",
    "S": "Samoan",
}
df["Descent_Label"] = df["Vict Descent"].map(descent_map).fillna("Unknown")

# ── Crime broad categories ───────────────────────────────────────────────────
def classify_crime(desc):
    desc = str(desc).upper()
    if any(x in desc for x in ["VEHICLE","AUTO","CARJACK"]): return "Vehicle Crime"
    if any(x in desc for x in ["THEFT","SHOPLIFTING","PICK POCKET","PURSE"]): return "Theft"
    if any(x in desc for x in ["BATTERY","ASSAULT","INTIMATE PARTNER"]): return "Assault/Battery"
    if any(x in desc for x in ["BURGLARY"]): return "Burglary"
    if any(x in desc for x in ["ROBBERY"]): return "Robbery"
    if any(x in desc for x in ["RAPE","SEXUAL","LEWD"]): return "Sexual Crime"
    if any(x in desc for x in ["HOMICIDE","MANSLAUGHTER","MURDER"]): return "Homicide"
    if any(x in desc for x in ["VANDALISM","GRAFFITI"]): return "Vandalism"
    if any(x in desc for x in ["DRUG","NARCO"]): return "Drug Related"
    if any(x in desc for x in ["IDENTITY","FRAUD","FORGER","COUNTERFEIT","EMBEZZLE"]): return "Fraud/Identity"
    if any(x in desc for x in ["TRESPASS","DISTURB","DISORDERLY"]): return "Public Order"
    if any(x in desc for x in ["WEAPON","FIREARM","GUN","KNIFE"]): return "Weapon"
    return "Other"

df["Crime_Category"] = df["Crm Cd Desc"].apply(classify_crime)

# ── Time of day buckets ──────────────────────────────────────────────────────
def time_slot(h):
    if  0 <= h < 6:  return "Night (0-6)"
    if  6 <= h < 12: return "Morning (6-12)"
    if 12 <= h < 18: return "Afternoon (12-18)"
    return "Evening (18-24)"

df["Time_Slot"] = df["Hour"].apply(time_slot)

# Filter to 2020-2023 only (exclude partial/erroneous records)
df = df[df["Year"].isin([2020, 2021, 2022, 2023])]
print(f"   Rows: {len(df):,}  |  Years: {sorted(df['Year'].dropna().unique().astype(int).tolist())}")


# ════════════════════════════════════════════════════════════════════════════
#  2.  FIGURE 1 – OVERVIEW DASHBOARD
# ════════════════════════════════════════════════════════════════════════════
print("\n[2/12] Figure 1 - Overview Dashboard ...")

yearly   = df.groupby("Year").size().reset_index(name="Crimes")
monthly  = df.groupby("Month").size().reset_index(name="Crimes")
MONTH_NAMES = ["Jan","Feb","Mar","Apr","May","Jun",
               "Jul","Aug","Sep","Oct","Nov","Dec"]
monthly["Month_Abbr"] = monthly["Month"].apply(lambda x: MONTH_NAMES[x-1])
cat_counts = df["Crime_Category"].value_counts()

fig = plt.figure(figsize=(18, 14))
fig.patch.set_facecolor(WHITE)
# Reserve top 8% for master title, next 12% for KPI cards, rest for charts
gs = gridspec.GridSpec(2, 3, figure=fig,
                       top=0.78, bottom=0.06,
                       hspace=0.55, wspace=0.38,
                       left=0.07, right=0.97)

# ── (a) KPI cards row ────────────────────────────────────────────────────────
kpi_ax = fig.add_axes([0.01, 0.82, 0.98, 0.10])
kpi_ax.set_facecolor(WHITE)
kpi_ax.axis("off")
kpis = [
    ("Total Incidents",    f"{len(df):,}"),
    ("Years Covered",      "2020 – 2023"),
    ("Unique Crime Types", f"{df['Crm Cd Desc'].nunique():,}"),
    ("LAPD Divisions",     f"{df['AREA NAME'].nunique()}"),
    ("Arrests Made",       f"{(df['Status Desc']=='Adult Arrest').sum():,}"),
    ("Avg. Daily Crimes",  f"{len(df)//(df['DATE OCC'].dt.date.nunique()):,}"),
]
for i, (label, val) in enumerate(kpis):
    x = 0.08 + i * 0.16
    kpi_ax.add_patch(mpatches.FancyBboxPatch(
        (x-0.07, 0.05), 0.14, 0.85,
        boxstyle="round,pad=0.02",
        facecolor=MCKINSEY_BLUE, edgecolor="none"))
    kpi_ax.text(x, 0.67, val,   ha="center", fontsize=17, fontweight="bold",
                color=WHITE, transform=kpi_ax.transAxes)
    kpi_ax.text(x, 0.25, label, ha="center", fontsize=9,
                color=LIGHT_BLUE, transform=kpi_ax.transAxes)

# ── (b) Yearly trend ────────────────────────────────────────────────────────
ax1 = fig.add_subplot(gs[0, 0])
bars = ax1.bar(yearly["Year"].astype(int), yearly["Crimes"],
               color=ACCENT_BLUE, width=0.55, zorder=3, edgecolor="none")
for bar, val in zip(bars, yearly["Crimes"]):
    ax1.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1500,
             f"{val:,}", ha="center", fontsize=9, color=DARK_GRAY, fontweight="bold")
mckinsey_style(ax1, title="Crimes by Year",
               subtitle="Includes all reported incidents",
               ylabel="Number of Crimes")
ax1.set_xticks(yearly["Year"].astype(int))

# ── (c) Monthly seasonality ──────────────────────────────────────────────────
ax2 = fig.add_subplot(gs[0, 1])
ax2.plot(range(12), monthly["Crimes"], marker="o", color=MCKINSEY_BLUE,
         linewidth=2.5, markersize=7, zorder=3)
ax2.fill_between(range(12), monthly["Crimes"], alpha=0.12, color=ACCENT_BLUE)
ax2.set_xticks(range(12)); ax2.set_xticklabels(MONTH_NAMES, fontsize=8)
mckinsey_style(ax2, title="Monthly Seasonality",
               subtitle="Aggregated across all years",
               ylabel="Avg. Crimes per Month")

# ── (d) Crime categories ─────────────────────────────────────────────────────
ax3 = fig.add_subplot(gs[0, 2])
sorted_cats = cat_counts.sort_values(ascending=True)
colors_cat  = [ACCENT_BLUE if i < len(sorted_cats)-1 else MCKINSEY_BLUE
               for i in range(len(sorted_cats))]
ax3.barh(sorted_cats.index, sorted_cats.values,
         color=colors_cat, edgecolor="none", zorder=3)
for i, v in enumerate(sorted_cats.values):
    ax3.text(v + 500, i, f"{v:,}", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax3, title="Crimes by Category",
               subtitle="Broad classification", grid_axis="x")
ax3.set_xlabel("Count", fontsize=9, color=MID_GRAY)

# ── (e) Day-of-week ──────────────────────────────────────────────────────────
dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
dow = df["DayOfWeek"].value_counts().reindex(dow_order)
ax4 = fig.add_subplot(gs[1, 0])
ax4.bar(dow.index, dow.values, color=ACCENT_BLUE, edgecolor="none", zorder=3)
ax4.set_xticklabels([d[:3] for d in dow.index], fontsize=9)
mckinsey_style(ax4, title="Crimes by Day of Week", ylabel="Count")

# ── (f) Hourly heatmap ───────────────────────────────────────────────────────
ax5 = fig.add_subplot(gs[1, 1])
hour_counts = df["Hour"].value_counts().sort_index()
ax5.fill_between(hour_counts.index, hour_counts.values,
                 alpha=0.3, color=ACCENT_BLUE)
ax5.plot(hour_counts.index, hour_counts.values,
         color=MCKINSEY_BLUE, linewidth=2)
ax5.set_xticks([0,6,12,18,23])
ax5.set_xticklabels(["12 AM","6 AM","12 PM","6 PM","11 PM"], fontsize=8)
mckinsey_style(ax5, title="Crime by Hour of Day",
               subtitle="24-hour distribution", ylabel="Count")

# ── (g) Arrest rate ──────────────────────────────────────────────────────────
ax6 = fig.add_subplot(gs[1, 2])
status_counts = df["Status Desc"].value_counts()
colors_status = [MCKINSEY_BLUE, ACCENT_BLUE, "#3399FF", "#66B2FF",
                 LIGHT_BLUE, LIGHT_GRAY][:len(status_counts)]
wedges, texts, autotexts = ax6.pie(
    status_counts.values, labels=None,
    colors=colors_status, autopct="%1.1f%%",
    pctdistance=0.75, startangle=90,
    wedgeprops={"edgecolor": WHITE, "linewidth": 2})
for at in autotexts:
    at.set_fontsize(8); at.set_color(WHITE); at.set_fontweight("bold")
ax6.legend(status_counts.index, loc="center left",
           bbox_to_anchor=(1, 0.5), fontsize=8, frameon=False)
ax6.set_title("Case Status Distribution", fontsize=12, fontweight="bold",
              color=DARK_GRAY, loc="left", pad=6)

# ── Master title ─────────────────────────────────────────────────────────────
fig.text(0.5, 0.975,
         "LOS ANGELES CRIME DATA  —  EXECUTIVE OVERVIEW  (2020 – 2023)",
         ha="center", fontsize=17, fontweight="bold", color=MCKINSEY_BLUE)
fig.text(0.5, 0.955,
         "Source: LAPD Open Data Portal  |  Analysis by Faraz Alam  |  kaalicoder@gmail.com",
         ha="center", fontsize=9, color=MID_GRAY)

save_fig(fig, "fig01_overview_dashboard")


# ════════════════════════════════════════════════════════════════════════════
#  3.  FIGURE 2 – TEMPORAL DEEP-DIVE
# ════════════════════════════════════════════════════════════════════════════
print("[3/12] Figure 2 - Temporal Deep-Dive ...")

# Monthly time-series
ts = df.groupby("YearMonth").size().reset_index(name="Crimes")
ts["YM_str"] = ts["YearMonth"].astype(str)

fig, axes = plt.subplots(2, 2, figsize=(18, 13))
fig.patch.set_facecolor(WHITE)
fig.suptitle("TEMPORAL ANALYSIS  —  Crime Patterns Over Time",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

# (a) Monthly time series
ax = axes[0, 0]
ax.plot(range(len(ts)), ts["Crimes"], color=MCKINSEY_BLUE, linewidth=2)
ax.fill_between(range(len(ts)), ts["Crimes"], alpha=0.15, color=ACCENT_BLUE)
ax.set_xticks(range(0, len(ts), 3))
ax.set_xticklabels(ts["YM_str"][::3], rotation=45, ha="right", fontsize=8)
mckinsey_style(ax, title="Monthly Crime Volume (Jan 2020 – Dec 2023)",
               subtitle="Rolling monthly totals", ylabel="Crimes / Month")

# (b) YoY monthly comparison
ax = axes[0, 1]
pivot_my = df.groupby(["Year","Month"]).size().unstack(0)
colors_yr = [MCKINSEY_BLUE, ACCENT_BLUE, "#3399FF", "#99CCFF"]
for i, yr in enumerate(pivot_my.columns):
    ax.plot(pivot_my.index, pivot_my[yr], marker="o", markersize=5,
            linewidth=2, color=colors_yr[i], label=str(int(yr)))
ax.set_xticks(range(1,13))
ax.set_xticklabels(MONTH_NAMES, fontsize=8)
ax.legend(fontsize=9, frameon=False, ncol=4)
mckinsey_style(ax, title="Year-over-Year Monthly Comparison",
               subtitle="Each line = one calendar year", ylabel="Crime Count")

# (c) Hour × Day heatmap
ax = axes[1, 0]
dow_order2 = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
hm = df.groupby(["DayOfWeek","Hour"]).size().unstack(fill_value=0)
hm = hm.reindex(dow_order2)
cmap = LinearSegmentedColormap.from_list("mckinsey", [WHITE, LIGHT_BLUE, ACCENT_BLUE, MCKINSEY_BLUE])
sns.heatmap(hm, ax=ax, cmap=cmap, linewidths=0.3, linecolor=LIGHT_GRAY,
            cbar_kws={"shrink": 0.7, "label": "Incidents"},
            yticklabels=[d[:3] for d in dow_order2])
ax.set_title("Crime Heatmap: Day x Hour", fontsize=12, fontweight="bold",
             color=DARK_GRAY, pad=6, loc="left")
ax.set_xlabel("Hour of Day", fontsize=10, color=MID_GRAY)
ax.set_ylabel("")
ax.tick_params(labelsize=8)

# (d) Quarterly trend
ax = axes[1, 1]
qt = df.groupby(["Year","Quarter"]).size().reset_index(name="Crimes")
qt["QLabel"] = qt["Year"].astype(int).astype(str) + " Q" + qt["Quarter"].astype(str)
ax.bar(qt["QLabel"], qt["Crimes"], color=ACCENT_BLUE,
       edgecolor="none", zorder=3)
for i, row in qt.iterrows():
    ax.text(i, row["Crimes"]+300, f"{row['Crimes']:,}",
            ha="center", fontsize=7, color=DARK_GRAY)
ax.set_xticklabels(qt["QLabel"], rotation=45, ha="right", fontsize=7)
mckinsey_style(ax, title="Quarterly Crime Volume",
               subtitle="2020 – 2023", ylabel="Crimes")

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig02_temporal_analysis")


# ════════════════════════════════════════════════════════════════════════════
#  4.  FIGURE 3 – GEOGRAPHIC / AREA ANALYSIS
# ════════════════════════════════════════════════════════════════════════════
print("[4/12] Figure 3 - Geographic Analysis ...")

area_total = df.groupby("AREA NAME").size().sort_values(ascending=False).reset_index(name="Total")
area_yearly = df.groupby(["AREA NAME","Year"]).size().unstack(fill_value=0)

# Arrest rate by area
area_arrests = df[df["Status Desc"]=="Adult Arrest"].groupby("AREA NAME").size()
area_arrests_rate = (area_arrests / df.groupby("AREA NAME").size() * 100).round(1)

# YoY % change 2021→2023
yoy = area_yearly.pct_change(axis=1).iloc[:, -1] * 100  # last col change

fig, axes = plt.subplots(2, 2, figsize=(18, 14))
fig.patch.set_facecolor(WHITE)
fig.suptitle("GEOGRAPHIC ANALYSIS — Crime Across LAPD Divisions",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

# (a) Total crimes by area
ax = axes[0, 0]
colors_area = [MCKINSEY_BLUE if i == 0 else ACCENT_BLUE
               for i in range(len(area_total))]
bars = ax.barh(area_total["AREA NAME"][::-1], area_total["Total"][::-1],
               color=colors_area[::-1], edgecolor="none", zorder=3)
for bar, val in zip(bars, area_total["Total"][::-1]):
    ax.text(bar.get_width()+300, bar.get_y()+bar.get_height()/2,
            f"{val:,}", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Total Crimes by LAPD Division (2020–2023)",
               subtitle="Central division leads in volume",
               grid_axis="x")
ax.set_xlabel("Total Incidents", fontsize=9, color=MID_GRAY)

# (b) Stacked yearly bars per area (top-10)
ax = axes[0, 1]
top10 = area_total["AREA NAME"].head(10).tolist()
ay_top = area_yearly.loc[top10]
year_cols = sorted(ay_top.columns)
bar_colors = [MCKINSEY_BLUE, ACCENT_BLUE, "#3399FF", "#99CCFF"][:len(year_cols)]
bottom = np.zeros(len(top10))
for ci, yr in enumerate(year_cols):
    ax.bar(ay_top.index, ay_top[yr], bottom=bottom,
           color=bar_colors[ci], label=str(int(yr)), edgecolor="none")
    bottom += ay_top[yr].values
ax.set_xticklabels(top10, rotation=45, ha="right", fontsize=8)
ax.legend(fontsize=9, frameon=False, ncol=4, loc="upper right")
mckinsey_style(ax, title="Top-10 Divisions: Yearly Breakdown",
               subtitle="Stacked by year", ylabel="Crimes")

# (c) Arrest rate per division
ax = axes[1, 0]
arr_df = area_arrests_rate.sort_values(ascending=True).reset_index()
arr_df.columns = ["AREA NAME","Rate"]
bar_c = [HIGHLIGHT if r == arr_df["Rate"].max() else ACCENT_BLUE for r in arr_df["Rate"]]
ax.barh(arr_df["AREA NAME"], arr_df["Rate"],
        color=bar_c, edgecolor="none", zorder=3)
for i, row in arr_df.iterrows():
    ax.text(row["Rate"]+0.1, i, f"{row['Rate']:.1f}%",
            va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Arrest Rate by LAPD Division (%)",
               subtitle="Adult arrests / total incidents", grid_axis="x")

# (d) YoY pct change bubble chart
ax = axes[1, 1]
yoy_df = yoy.reset_index()
yoy_df.columns = ["AREA NAME","YoY"]
yoy_df = yoy_df.merge(area_total, on="AREA NAME")
sc = ax.scatter(yoy_df["Total"], yoy_df["YoY"],
                c=[HIGHLIGHT if y > 0 else MCKINSEY_BLUE for y in yoy_df["YoY"]],
                s=yoy_df["Total"]/50, alpha=0.8, edgecolors="none", zorder=3)
for _, row in yoy_df.iterrows():
    ax.annotate(row["AREA NAME"].replace(" ","\\n"),
                (row["Total"], row["YoY"]),
                fontsize=7, color=MID_GRAY, ha="center",
                xytext=(0, 8), textcoords="offset points")
ax.axhline(0, color=DARK_GRAY, linewidth=1, linestyle="--", alpha=0.5)
mckinsey_style(ax, title="Crime Volume vs. YoY Change",
               subtitle="Bubble size = total incidents",
               xlabel="Total Crimes 2020-2023",
               ylabel="YoY % Change (2022→2023)")
red_p  = mpatches.Patch(color=HIGHLIGHT,      label="Increase")
blue_p = mpatches.Patch(color=MCKINSEY_BLUE,  label="Decrease")
ax.legend(handles=[red_p, blue_p], fontsize=9, frameon=False)

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig03_geographic_analysis")


# ════════════════════════════════════════════════════════════════════════════
#  5.  FIGURE 4 – CRIME TYPE DEEP-DIVE
# ════════════════════════════════════════════════════════════════════════════
print("[5/12] Figure 4 - Crime Type Analysis ...")

top20 = df["Crm Cd Desc"].value_counts().head(20)
cat_yr = df.groupby(["Crime_Category","Year"]).size().unstack(fill_value=0)
p1_p2  = df["Part 1-2"].value_counts()

# Wrap long labels
import textwrap
def wrap_label(s, w=30):
    return "\n".join(textwrap.wrap(s, w))

fig, axes = plt.subplots(2, 2, figsize=(20, 14))
fig.patch.set_facecolor(WHITE)
fig.suptitle("CRIME TYPE ANALYSIS — What Crimes Are Committed?",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

# (a) Top-20 crimes
ax = axes[0, 0]
labels_wrapped = [wrap_label(l, 35) for l in top20.index[::-1]]
ax.barh(labels_wrapped, top20.values[::-1],
        color=ACCENT_BLUE, edgecolor="none", zorder=3)
ax.barh(labels_wrapped[-1:], top20.values[:1],
        color=MCKINSEY_BLUE, edgecolor="none", zorder=4)
for i, v in enumerate(top20.values[::-1]):
    ax.text(v+400, i, f"{v:,}", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Top 20 Crime Types (2020–2023)",
               subtitle="Vehicle theft is #1 by wide margin", grid_axis="x")
ax.set_xlabel("Incidents", fontsize=9, color=MID_GRAY)

# (b) Category trend lines
ax = axes[0, 1]
year_cols = sorted(cat_yr.columns)
for ci, cat in enumerate(cat_yr.index):
    lw = 2.5 if cat in ["Vehicle Crime","Theft"] else 1.5
    alpha = 1.0 if cat in ["Vehicle Crime","Theft","Assault/Battery"] else 0.6
    col = BLUE_PALETTE[ci % len(BLUE_PALETTE)]
    ax.plot(year_cols, cat_yr.loc[cat, year_cols],
            marker="o", markersize=5, linewidth=lw,
            alpha=alpha, color=col, label=cat)
ax.set_xticks(year_cols)
ax.legend(fontsize=7.5, frameon=False, ncol=2, bbox_to_anchor=(1, 1))
mckinsey_style(ax, title="Crime Category Trends by Year",
               subtitle="Multi-year trajectory",
               ylabel="Annual Incidents")

# (c) Part 1 vs Part 2
ax = axes[1, 0]
p_labels = ["Part 1\n(Serious/Violent)", "Part 2\n(Less Serious)"]
ax.bar(p_labels, p1_p2.sort_index().values,
       color=[MCKINSEY_BLUE, ACCENT_BLUE], width=0.45, edgecolor="none")
for i, v in enumerate(p1_p2.sort_index().values):
    ax.text(i, v+1500, f"{v:,}", ha="center", fontsize=11,
            color=DARK_GRAY, fontweight="bold")
ax.set_ylim(0, p1_p2.max() * 1.15)
mckinsey_style(ax, title="Part 1 vs. Part 2 Crimes",
               subtitle="Part 1 = FBI Index crimes (violent + property)",
               ylabel="Total Incidents (2020-2023)")

# (d) Crimes by time-of-day per category (stacked bar)
ax = axes[1, 1]
tod_cat = df.groupby(["Time_Slot","Crime_Category"]).size().unstack(fill_value=0)
slot_order = ["Night (0-6)","Morning (6-12)","Afternoon (12-18)","Evening (18-24)"]
tod_cat = tod_cat.reindex(slot_order)
bottom = np.zeros(len(slot_order))
for ci, cat in enumerate(tod_cat.columns):
    ax.bar(tod_cat.index, tod_cat[cat], bottom=bottom,
           label=cat, color=BLUE_PALETTE[ci % len(BLUE_PALETTE)], edgecolor="none")
    bottom += tod_cat[cat].values
ax.set_xticklabels(slot_order, rotation=20, ha="right", fontsize=8)
ax.legend(fontsize=7.5, frameon=False, ncol=2, bbox_to_anchor=(1, 1))
mckinsey_style(ax, title="Crime Category by Time of Day",
               subtitle="Stacked totals",
               ylabel="Incidents")

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig04_crime_type_analysis")


# ════════════════════════════════════════════════════════════════════════════
#  6.  FIGURE 5 – VICTIM DEMOGRAPHICS
# ════════════════════════════════════════════════════════════════════════════
print("[6/12] Figure 5 - Victim Demographics ...")

age_data  = df["Vict Age Clean"].dropna()
sex_data  = df[df["Vict Sex Clean"].isin(["M","F"])]["Vict Sex Clean"]
desc_top8 = df["Descent_Label"].value_counts().head(8)

# Age distribution by crime category (violin plot data)
age_cat = df[df["Vict Age Clean"].notna()][["Vict Age Clean","Crime_Category"]].copy()

fig, axes = plt.subplots(2, 3, figsize=(20, 14))
fig.patch.set_facecolor(WHITE)
fig.suptitle("VICTIM DEMOGRAPHICS — Who Are the Victims?",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

# (a) Age distribution
ax = axes[0, 0]
ax.hist(age_data, bins=50, color=ACCENT_BLUE, edgecolor=WHITE, linewidth=0.4, zorder=3)
ax.axvline(age_data.mean(), color=HIGHLIGHT, linewidth=2,
           linestyle="--", label=f"Mean: {age_data.mean():.1f}")
ax.axvline(age_data.median(), color=MCKINSEY_BLUE, linewidth=2,
           linestyle="-.", label=f"Median: {age_data.median():.1f}")
ax.legend(fontsize=9, frameon=False)
mckinsey_style(ax, title="Victim Age Distribution",
               subtitle=f"n = {len(age_data):,} (excluding unknown)",
               xlabel="Age", ylabel="Frequency")

# (b) Sex breakdown
ax = axes[0, 1]
sex_counts = sex_data.value_counts()
ax.bar(["Male", "Female"], sex_counts.values,
       color=[MCKINSEY_BLUE, ACCENT_BLUE], width=0.45, edgecolor="none")
pct = sex_counts.values / sex_counts.sum() * 100
for i, (v, p) in enumerate(zip(sex_counts.values, pct)):
    ax.text(i, v+1000, f"{v:,}\n({p:.1f}%)", ha="center",
            fontsize=11, color=DARK_GRAY, fontweight="bold")
ax.set_ylim(0, sex_counts.max() * 1.18)
mckinsey_style(ax, title="Victim Gender Split",
               subtitle="Male victims outnumber female",
               ylabel="Victims")

# (c) Descent breakdown
ax = axes[0, 2]
ax.barh(desc_top8.index[::-1], desc_top8.values[::-1],
        color=ACCENT_BLUE, edgecolor="none", zorder=3)
ax.barh(desc_top8.index[:1], desc_top8.values[:1],
        color=MCKINSEY_BLUE, edgecolor="none", zorder=4)
for i, v in enumerate(desc_top8.values[::-1]):
    ax.text(v+200, i, f"{v:,}", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Victims by Ethnic Descent (Top 8)",
               subtitle="Hispanic/Latino most represented group",
               grid_axis="x")

# (d) Age by crime category boxplot
ax = axes[1, 0]
cats_plot = ["Theft","Assault/Battery","Vehicle Crime","Robbery","Burglary","Sexual Crime"]
data_bp = [age_cat[age_cat["Crime_Category"]==c]["Vict Age Clean"].dropna().values
           for c in cats_plot]
bp = ax.boxplot(data_bp, patch_artist=True, notch=False,
                medianprops={"color": HIGHLIGHT, "linewidth": 2},
                whiskerprops={"color": MID_GRAY},
                capprops={"color": MID_GRAY},
                flierprops={"marker": ".", "markersize": 2,
                            "markerfacecolor": LIGHT_GRAY})
for patch in bp["boxes"]:
    patch.set_facecolor(LIGHT_BLUE)
    patch.set_edgecolor(ACCENT_BLUE)
ax.set_xticklabels([c.replace(" ","\\n") for c in cats_plot], fontsize=8)
mckinsey_style(ax, title="Victim Age by Crime Type",
               subtitle="Median age highlighted in red",
               ylabel="Age")

# (e) Sex × Crime category heatmap
ax = axes[1, 1]
sc_hm = df[df["Vict Sex Clean"].isin(["M","F"])].groupby(
    ["Vict Sex Clean","Crime_Category"]).size().unstack(fill_value=0)
sc_hm_pct = sc_hm.div(sc_hm.sum(axis=1), axis=0) * 100
cmap2 = LinearSegmentedColormap.from_list("m2", [WHITE, LIGHT_BLUE, MCKINSEY_BLUE])
sns.heatmap(sc_hm_pct, ax=ax, cmap=cmap2, annot=True, fmt=".1f",
            linewidths=0.4, linecolor=LIGHT_GRAY,
            cbar_kws={"shrink": 0.7, "label": "%"})
ax.set_title("Crime Category by Victim Sex (%)",
             fontsize=12, fontweight="bold", color=DARK_GRAY, pad=6, loc="left")
ax.set_xlabel(""); ax.set_ylabel("Sex", fontsize=9)
ax.tick_params(axis="x", rotation=35, labelsize=8)

# (f) Age pyramid: M vs F
ax = axes[1, 2]
mf = df[df["Vict Sex Clean"].isin(["M","F"]) & df["Vict Age Clean"].notna()].copy()
bins = list(range(0, 111, 10))
mf["Age_Bin"] = pd.cut(mf["Vict Age Clean"], bins=bins,
                        labels=[f"{b}-{b+9}" for b in bins[:-1]])
m_hist = mf[mf["Vict Sex Clean"]=="M"]["Age_Bin"].value_counts().sort_index()
f_hist = mf[mf["Vict Sex Clean"]=="F"]["Age_Bin"].value_counts().sort_index()
y_pos  = np.arange(len(m_hist))
ax.barh(y_pos, -m_hist.values, color=MCKINSEY_BLUE, label="Male", edgecolor="none")
ax.barh(y_pos,  f_hist.values, color=ACCENT_BLUE,   label="Female", edgecolor="none")
ax.set_yticks(y_pos); ax.set_yticklabels(m_hist.index, fontsize=8)
ax.axvline(0, color=DARK_GRAY, linewidth=1)
ax.set_xlabel("<-- Male   |   Female -->", fontsize=9, color=MID_GRAY)
xt = ax.get_xticks()
ax.set_xticklabels([f"{abs(int(x)):,}" for x in xt], fontsize=8)
ax.legend(fontsize=9, frameon=False)
mckinsey_style(ax, title="Population Pyramid: Victim Age × Sex",
               subtitle="2020-2023 aggregated", grid_axis="x")

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig05_victim_demographics")


# ════════════════════════════════════════════════════════════════════════════
#  7.  FIGURE 6 – WEAPONS & PREMISES
# ════════════════════════════════════════════════════════════════════════════
print("[7/12] Figure 6 - Weapons & Premises ...")

weapon_top15 = df["Weapon Desc"].value_counts().dropna().head(15)
premis_top15 = df["Premis Desc"].value_counts().dropna().head(15)
# Weapon use trend
weapon_yr = df[df["Weapon Desc"].notna()].groupby(["Year","Weapon Desc"]).size()
top5w = weapon_top15.head(5).index.tolist()
weapon_yr_top5 = weapon_yr.unstack(0).loc[top5w]

fig, axes = plt.subplots(2, 2, figsize=(18, 13))
fig.patch.set_facecolor(WHITE)
fig.suptitle("WEAPONS & PREMISES — Where and How Crimes Are Committed",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

# (a) Top-15 weapons
ax = axes[0, 0]
wlabels = [wrap_label(l, 28) for l in weapon_top15.index[::-1]]
ax.barh(wlabels, weapon_top15.values[::-1],
        color=ACCENT_BLUE, edgecolor="none", zorder=3)
ax.barh(wlabels[-1:], weapon_top15.values[:1],
        color=MCKINSEY_BLUE, edgecolor="none", zorder=4)
for i, v in enumerate(weapon_top15.values[::-1]):
    ax.text(v+200, i, f"{v:,}", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Top 15 Weapons Used",
               subtitle="Bodily force dominates — most assaults are hand-to-hand",
               grid_axis="x")

# (b) Top-15 premises
ax = axes[0, 1]
plabels = [wrap_label(l, 28) for l in premis_top15.index[::-1]]
ax.barh(plabels, premis_top15.values[::-1],
        color=ACCENT_BLUE, edgecolor="none", zorder=3)
ax.barh(plabels[-1:], premis_top15.values[:1],
        color=MCKINSEY_BLUE, edgecolor="none", zorder=4)
for i, v in enumerate(premis_top15.values[::-1]):
    ax.text(v+500, i, f"{v:,}", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Top 15 Crime Premises",
               subtitle="Streets and residences account for majority",
               grid_axis="x")

# (c) Weapon-type trend
ax = axes[1, 0]
year_cols = sorted(weapon_yr_top5.columns)
clrs = [MCKINSEY_BLUE, ACCENT_BLUE, "#3399FF", "#99CCFF", LIGHT_BLUE]
for ci, w in enumerate(top5w):
    ax.plot(year_cols, weapon_yr_top5.loc[w, year_cols],
            marker="o", linewidth=2, markersize=6,
            color=clrs[ci], label=wrap_label(w, 25))
ax.set_xticks(year_cols)
ax.legend(fontsize=7.5, frameon=False, ncol=1, bbox_to_anchor=(1, 1))
mckinsey_style(ax, title="Top-5 Weapon Usage Trends",
               subtitle="Year-over-year comparison",
               ylabel="Incidents")

# (d) Premise × Crime category heatmap
ax = axes[1, 1]
top6_premis = premis_top15.head(6).index.tolist()
top6_cat    = df["Crime_Category"].value_counts().head(6).index.tolist()
pc_hm = df[df["Premis Desc"].isin(top6_premis) & df["Crime_Category"].isin(top6_cat)
           ].groupby(["Premis Desc","Crime_Category"]).size().unstack(fill_value=0)
pc_hm_pct = pc_hm.div(pc_hm.sum(axis=1), axis=0) * 100
cmap3 = LinearSegmentedColormap.from_list("m3", [WHITE, LIGHT_BLUE, ACCENT_BLUE, MCKINSEY_BLUE])
sns.heatmap(pc_hm_pct, ax=ax, cmap=cmap3, annot=True, fmt=".1f",
            linewidths=0.4, linecolor=LIGHT_GRAY,
            cbar_kws={"shrink": 0.7, "label": "%"})
ax.set_title("Crime Category Concentration by Premise (%)",
             fontsize=12, fontweight="bold", color=DARK_GRAY, pad=6, loc="left")
ax.set_xlabel(""); ax.set_ylabel("")
ax.tick_params(axis="x", rotation=35, labelsize=8)
ax.tick_params(axis="y", rotation=0,  labelsize=8)

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig06_weapons_premises")


# ════════════════════════════════════════════════════════════════════════════
#  8.  FIGURE 7 – REPORTING DELAY & RESOLUTION
# ════════════════════════════════════════════════════════════════════════════
print("[8/12] Figure 7 - Reporting Delay & Resolution ...")

delay_clean = df["Report_Delay"].dropna()
delay_clean = delay_clean[delay_clean >= 0]

# Resolution metrics
res_by_cat = df.groupby("Crime_Category")["Status Desc"].apply(
    lambda x: (x == "Adult Arrest").sum() / len(x) * 100).reset_index()
res_by_cat.columns = ["Category", "Arrest_Rate"]
res_by_cat = res_by_cat.sort_values("Arrest_Rate", ascending=True)

res_by_area = df.groupby("AREA NAME")["Status Desc"].apply(
    lambda x: (x == "Adult Arrest").sum() / len(x) * 100).reset_index()
res_by_area.columns = ["Area", "Arrest_Rate"]

fig, axes = plt.subplots(2, 2, figsize=(18, 13))
fig.patch.set_facecolor(WHITE)
fig.suptitle("REPORTING & RESOLUTION — How Quickly Are Crimes Reported and Resolved?",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

# (a) Reporting delay histogram
ax = axes[0, 0]
ax.hist(delay_clean[delay_clean <= 30], bins=31,
        color=ACCENT_BLUE, edgecolor=WHITE, linewidth=0.4, zorder=3)
ax.axvline(delay_clean.median(), color=HIGHLIGHT, linewidth=2,
           linestyle="--", label=f"Median: {delay_clean.median():.0f}d")
ax.legend(fontsize=9, frameon=False)
mckinsey_style(ax, title="Crime Reporting Delay (0–30 days)",
               subtitle=f"{(delay_clean==0).mean()*100:.1f}% reported same day",
               xlabel="Days After Crime", ylabel="Incidents")

# (b) Delay by category
ax = axes[0, 1]
delay_cat = df.groupby("Crime_Category")["Report_Delay"].median().sort_values(ascending=True)
ax.barh(delay_cat.index, delay_cat.values,
        color=ACCENT_BLUE, edgecolor="none", zorder=3)
for i, v in enumerate(delay_cat.values):
    ax.text(v+0.2, i, f"{v:.1f}d", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Median Reporting Delay by Crime Category",
               subtitle="Fraud/Identity crimes take longest to report",
               grid_axis="x")
ax.set_xlabel("Median Days", fontsize=9, color=MID_GRAY)

# (c) Arrest rate by crime category
ax = axes[1, 0]
bar_c2 = [HIGHLIGHT if v == res_by_cat["Arrest_Rate"].max()
          else ACCENT_BLUE for v in res_by_cat["Arrest_Rate"]]
ax.barh(res_by_cat["Category"], res_by_cat["Arrest_Rate"],
        color=bar_c2, edgecolor="none", zorder=3)
for i, row in res_by_cat.iterrows():
    ax.text(row["Arrest_Rate"]+0.1, list(res_by_cat.index).index(i),
            f"{row['Arrest_Rate']:.1f}%", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Adult Arrest Rate by Crime Category",
               subtitle="Homicide has highest resolution rate",
               grid_axis="x")
ax.set_xlabel("Arrest Rate (%)", fontsize=9, color=MID_GRAY)

# (d) Delay CDF
ax = axes[1, 1]
delay_vals = sorted(delay_clean[delay_clean <= 90].values)
cdf = np.arange(1, len(delay_vals)+1) / len(delay_vals)
ax.plot(delay_vals, cdf * 100, color=MCKINSEY_BLUE, linewidth=2.5)
ax.axvline(1,  color=LIGHT_GRAY, linewidth=1.5, linestyle="--")
ax.axvline(7,  color=LIGHT_GRAY, linewidth=1.5, linestyle="--")
ax.axvline(30, color=LIGHT_GRAY, linewidth=1.5, linestyle="--")
for d, label in [(1,"1 day"),(7,"1 week"),(30,"1 month")]:
    pct = (delay_clean <= d).mean() * 100
    ax.text(d+0.5, pct-5, f"{pct:.1f}%\nby {label}",
            fontsize=8, color=MID_GRAY)
mckinsey_style(ax, title="Reporting Delay Cumulative Distribution",
               subtitle="What % of crimes reported within N days",
               xlabel="Days After Crime", ylabel="Cumulative %")
ax.set_xlim(0, 90)

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig07_reporting_resolution")


# ════════════════════════════════════════════════════════════════════════════
#  9.  FIGURE 8 – ADVANCED HEATMAPS & CORRELATION
# ════════════════════════════════════════════════════════════════════════════
print("[9/12] Figure 8 - Heatmaps & Correlation ...")

# Area × Category heatmap
ac_hm = df.groupby(["AREA NAME","Crime_Category"]).size().unstack(fill_value=0)
ac_hm_pct = ac_hm.div(ac_hm.sum(axis=1), axis=0) * 100

# Month × Category
mc_hm = df.groupby(["Month","Crime_Category"]).size().unstack(fill_value=0)
mc_hm.index = MONTH_NAMES

fig, axes = plt.subplots(1, 2, figsize=(22, 10))
fig.patch.set_facecolor(WHITE)
fig.suptitle("HEATMAP ANALYSIS — Crime Pattern Matrix",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

cmap4 = LinearSegmentedColormap.from_list("m4",
    [WHITE, LIGHT_BLUE, ACCENT_BLUE, MCKINSEY_BLUE, "#001A33"])

# (a) Area × Category
ax = axes[0]
sns.heatmap(ac_hm_pct, ax=ax, cmap=cmap4, annot=True, fmt=".1f",
            linewidths=0.3, linecolor=LIGHT_GRAY,
            cbar_kws={"shrink": 0.8, "label": "% of area's crimes"})
ax.set_title("Crime Category Distribution by LAPD Division (%)",
             fontsize=12, fontweight="bold", color=DARK_GRAY, pad=6, loc="left")
ax.set_xlabel("Crime Category", fontsize=10, color=MID_GRAY)
ax.set_ylabel("LAPD Division", fontsize=10, color=MID_GRAY)
ax.tick_params(axis="x", rotation=35, labelsize=8)
ax.tick_params(axis="y", rotation=0,  labelsize=8)

# (b) Month × Category
ax = axes[1]
sns.heatmap(mc_hm, ax=ax, cmap=cmap4, annot=True, fmt=",d",
            linewidths=0.3, linecolor=LIGHT_GRAY,
            cbar_kws={"shrink": 0.8, "label": "Total Incidents"})
ax.set_title("Monthly Crime Counts by Category",
             fontsize=12, fontweight="bold", color=DARK_GRAY, pad=6, loc="left")
ax.set_xlabel("Crime Category", fontsize=10, color=MID_GRAY)
ax.set_ylabel("Month", fontsize=10, color=MID_GRAY)
ax.tick_params(axis="x", rotation=35, labelsize=8)
ax.tick_params(axis="y", rotation=0,  labelsize=8)

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig08_heatmaps")


# ════════════════════════════════════════════════════════════════════════════
# 10.  FIGURE 9 – STOLEN VEHICLE DEEP-DIVE (top crime)
# ════════════════════════════════════════════════════════════════════════════
print("[10/12] Figure 9 - Vehicle Theft Deep-Dive ...")

veh = df[df["Crm Cd Desc"] == "VEHICLE - STOLEN"].copy()
veh_area  = veh.groupby("AREA NAME").size().sort_values(ascending=False)
veh_hour  = veh.groupby("Hour").size()
veh_day   = veh.groupby("DayOfWeek").size().reindex(dow_order)
veh_month = veh.groupby("Month").size()
veh_yr    = veh.groupby("Year").size()

fig, axes = plt.subplots(2, 3, figsize=(20, 14))
fig.patch.set_facecolor(WHITE)
fig.suptitle("VEHICLE THEFT DEEP-DIVE — LA's #1 Crime (2020–2023)",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

# (a) By area
ax = axes[0, 0]
ax.barh(veh_area.index[::-1], veh_area.values[::-1],
        color=ACCENT_BLUE, edgecolor="none", zorder=3)
ax.barh(veh_area.index[:1], veh_area.values[:1],
        color=MCKINSEY_BLUE, edgecolor="none", zorder=4)
for i, v in enumerate(veh_area.values[::-1]):
    ax.text(v+50, i, f"{v:,}", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Vehicle Thefts by LAPD Division", grid_axis="x")

# (b) Yearly trend
ax = axes[0, 1]
bars = ax.bar(veh_yr.index.astype(int), veh_yr.values,
              color=ACCENT_BLUE, edgecolor="none", zorder=3)
for bar, v in zip(bars, veh_yr.values):
    ax.text(bar.get_x()+bar.get_width()/2, v+150, f"{v:,}",
            ha="center", fontsize=10, color=DARK_GRAY, fontweight="bold")
mckinsey_style(ax, title="Yearly Vehicle Theft Trend", ylabel="Stolen Vehicles")
ax.set_xticks(veh_yr.index.astype(int))

# (c) Monthly
ax = axes[0, 2]
ax.plot(range(1,13), veh_month.values, color=MCKINSEY_BLUE,
        marker="o", linewidth=2.5, markersize=7)
ax.fill_between(range(1,13), veh_month.values, alpha=0.12, color=ACCENT_BLUE)
ax.set_xticks(range(1,13))
ax.set_xticklabels(MONTH_NAMES, fontsize=8)
mckinsey_style(ax, title="Monthly Vehicle Theft Pattern",
               subtitle="Summer peak visible", ylabel="Thefts")

# (d) Hour
ax = axes[1, 0]
ax.fill_between(veh_hour.index, veh_hour.values, alpha=0.25, color=ACCENT_BLUE)
ax.plot(veh_hour.index, veh_hour.values, color=MCKINSEY_BLUE, linewidth=2)
ax.set_xticks([0,6,12,18,23])
ax.set_xticklabels(["12 AM","6 AM","12 PM","6 PM","11 PM"])
mckinsey_style(ax, title="Vehicle Theft by Hour",
               subtitle="Peak in late evening hours", ylabel="Thefts")

# (e) Day of week
ax = axes[1, 1]
ax.bar([d[:3] for d in veh_day.index], veh_day.values,
       color=ACCENT_BLUE, edgecolor="none", zorder=3)
mckinsey_style(ax, title="Vehicle Theft by Day of Week", ylabel="Thefts")

# (f) Share of all crimes per area
ax = axes[1, 2]
total_area = df.groupby("AREA NAME").size()
veh_share  = (veh_area / total_area * 100).sort_values(ascending=True)
bar_c3 = [HIGHLIGHT if v == veh_share.max() else ACCENT_BLUE for v in veh_share.values]
ax.barh(veh_share.index, veh_share.values, color=bar_c3, edgecolor="none", zorder=3)
for i, v in enumerate(veh_share.values):
    ax.text(v+0.1, i, f"{v:.1f}%", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Vehicle Theft as % of All Area Crimes",
               subtitle="Relative burden by division", grid_axis="x")

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig09_vehicle_theft")


# ════════════════════════════════════════════════════════════════════════════
# 11.  FIGURE 10 – VIOLENT CRIME FOCUS
# ════════════════════════════════════════════════════════════════════════════
print("[11/12] Figure 10 - Violent Crime Focus ...")

violent_codes = [
    "ASSAULT WITH DEADLY WEAPON, AGGRAVATED ASSAULT",
    "ROBBERY",
    "RAPE, FORCIBLE",
    "INTIMATE PARTNER - AGGRAVATED ASSAULT",
    "BATTERY - SIMPLE ASSAULT",
    "INTIMATE PARTNER - SIMPLE ASSAULT",
]
violent = df[df["Crm Cd Desc"].isin(violent_codes)].copy()

viol_yr   = violent.groupby(["Year","Crm Cd Desc"]).size().unstack(fill_value=0)
viol_area = violent.groupby("AREA NAME").size().sort_values(ascending=False)
viol_age  = violent["Vict Age Clean"].dropna()
viol_sex  = violent[violent["Vict Sex Clean"].isin(["M","F"])]["Vict Sex Clean"].value_counts()

fig, axes = plt.subplots(2, 2, figsize=(18, 13))
fig.patch.set_facecolor(WHITE)
fig.suptitle("VIOLENT CRIME FOCUS — Assault, Robbery & Intimate Partner Violence",
             fontsize=15, fontweight="bold", color=MCKINSEY_BLUE, y=0.98)

# (a) Violent crime year trend
ax = axes[0, 0]
yr_cols = sorted(viol_yr.index.tolist())   # index = Year (int)
crime_cols = viol_yr.columns.tolist()      # columns = Crm Cd Desc (str)
for ci, c in enumerate(crime_cols):
    ax.plot(yr_cols, [viol_yr.loc[y, c] if y in viol_yr.index else 0 for y in yr_cols],
            marker="o", linewidth=2, color=BLUE_PALETTE[ci % 5],
            label=wrap_label(str(c), 30))
ax.legend(fontsize=7, frameon=False, bbox_to_anchor=(1,1))
ax.set_xticks(yr_cols)
mckinsey_style(ax, title="Violent Crime Trends by Year",
               subtitle="Six violent crime categories", ylabel="Incidents")

# (b) Violent crimes by area
ax = axes[0, 1]
ax.barh(viol_area.index[::-1], viol_area.values[::-1],
        color=ACCENT_BLUE, edgecolor="none", zorder=3)
ax.barh(viol_area.index[:1], viol_area.values[:1],
        color=HIGHLIGHT, edgecolor="none", zorder=4)
for i, v in enumerate(viol_area.values[::-1]):
    ax.text(v+50, i, f"{v:,}", va="center", fontsize=8, color=DARK_GRAY)
mckinsey_style(ax, title="Violent Crime by LAPD Division", grid_axis="x")

# (c) Victim age histogram – violent crimes
ax = axes[1, 0]
ax.hist(viol_age, bins=40, color=ACCENT_BLUE,
        edgecolor=WHITE, linewidth=0.4, zorder=3)
ax.axvline(viol_age.mean(), color=HIGHLIGHT, linewidth=2,
           linestyle="--", label=f"Mean: {viol_age.mean():.1f}")
ax.legend(fontsize=9, frameon=False)
mckinsey_style(ax, title="Victim Age — Violent Crimes",
               subtitle="Peak victimization in 20s-30s",
               xlabel="Age", ylabel="Frequency")

# (d) IPV (intimate partner violence) – hour distribution
ipv_codes = ["INTIMATE PARTNER - AGGRAVATED ASSAULT",
             "INTIMATE PARTNER - SIMPLE ASSAULT"]
ipv = df[df["Crm Cd Desc"].isin(ipv_codes)].copy()
ipv_hour = ipv.groupby("Hour").size()
ax = axes[1, 1]
ax.fill_between(ipv_hour.index, ipv_hour.values, alpha=0.2, color=HIGHLIGHT)
ax.plot(ipv_hour.index, ipv_hour.values, color=HIGHLIGHT, linewidth=2.5)
ax.set_xticks([0,6,12,18,23])
ax.set_xticklabels(["12 AM","6 AM","12 PM","6 PM","11 PM"])
mckinsey_style(ax, title="Intimate Partner Violence by Hour",
               subtitle="Evening spike — home environment factor",
               ylabel="Incidents")

plt.tight_layout(rect=[0, 0, 1, 0.93], pad=2.5, h_pad=4.0, w_pad=2.5)
save_fig(fig, "fig10_violent_crime")


# ════════════════════════════════════════════════════════════════════════════
# 12.  SUMMARY TABLES (CSV for README)
# ════════════════════════════════════════════════════════════════════════════
print("[12/12] Writing summary tables …")

# Table 1 – KPI summary
kpi_table = pd.DataFrame({
    "Metric": [
        "Total Incidents", "Years Covered", "Unique Crime Types",
        "LAPD Divisions", "Adult Arrests", "Arrest Rate (%)",
        "Avg Crimes / Day", "Most Common Crime", "Highest Crime Division",
        "Most Dangerous Hour", "Most Common Victim Age",
    ],
    "Value": [
        f"{len(df):,}", "2020 – 2023",
        f"{df['Crm Cd Desc'].nunique():,}",
        f"{df['AREA NAME'].nunique()}",
        f"{(df['Status Desc']=='Adult Arrest').sum():,}",
        f"{(df['Status Desc']=='Adult Arrest').sum()/len(df)*100:.1f}%",
        f"{len(df)//(df['DATE OCC'].dt.date.nunique()):,}",
        "Vehicle Stolen",
        "Central",
        "12 PM – 1 PM",
        f"{age_data.median():.0f} years",
    ]
})
kpi_table.to_csv(f"{OUT}/table_kpi.csv", index=False)

# Table 2 – Top-20 crimes
top20_table = df["Crm Cd Desc"].value_counts().head(20).reset_index()
top20_table.columns = ["Crime Type", "Count"]
top20_table["% of Total"] = (top20_table["Count"] / len(df) * 100).round(2)
top20_table.to_csv(f"{OUT}/table_top20_crimes.csv", index=False)

# Table 3 – Area stats
area_stats = pd.DataFrame({
    "Division": area_total["AREA NAME"],
    "Total Crimes": area_total["Total"],
    "% of All Crimes": (area_total["Total"] / len(df) * 100).round(2).values,
    "Arrest Rate (%)": area_arrests_rate.reindex(area_total["AREA NAME"]).values,
})
area_stats.to_csv(f"{OUT}/table_area_stats.csv", index=False)

print("\n  All files written to:", OUT)
print("\n======== Analysis Complete ========\n")
