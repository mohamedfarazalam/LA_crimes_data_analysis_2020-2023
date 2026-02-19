# Los Angeles Crime Data Analysis (2020–2023)
### A McKinsey-Style Deep Dive into 877,000+ LAPD Incidents

---

> **Author:** Faraz Alam
> **Email:** kaalicoder@gmail.com
> **GitHub:** [mohamedfarazalam](https://github.com/mohamedfarazalam)
> **LinkedIn:** [alam-faraz](https://www.linkedin.com/in/alam-faraz/)

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Dataset Description](#2-dataset-description)
3. [Key Findings at a Glance](#3-key-findings-at-a-glance)
4. [Analysis Chapters](#4-analysis-chapters)
   - [4.1 Executive Overview Dashboard](#41-executive-overview-dashboard)
   - [4.2 Temporal Analysis](#42-temporal-analysis)
   - [4.3 Geographic Analysis](#43-geographic-analysis)
   - [4.4 Crime Type Analysis](#44-crime-type-analysis)
   - [4.5 Victim Demographics](#45-victim-demographics)
   - [4.6 Weapons & Premises](#46-weapons--premises)
   - [4.7 Reporting Delay & Resolution](#47-reporting-delay--resolution)
   - [4.8 Heatmap Matrix](#48-heatmap-matrix)
   - [4.9 Vehicle Theft Deep-Dive](#49-vehicle-theft-deep-dive)
   - [4.10 Violent Crime Focus](#410-violent-crime-focus)
5. [Summary Statistics Tables](#5-summary-statistics-tables)
6. [Methodology](#6-methodology)
7. [How to Run](#7-how-to-run)

---

## 1. Project Overview

This project presents a **professional-grade exploratory data analysis (EDA)** of crime incidents reported to the Los Angeles Police Department (LAPD) between January 2020 and December 2023. With **877,327 validated records** and **28 features**, this is one of the most comprehensive public safety datasets available for any US city.

The analysis follows a **McKinsey consulting-style framework**: clean white-background visualizations, executive summary panels, granular deep-dives, and actionable insights organized around clear business questions.

**Questions this analysis answers:**
- What are the most prevalent crimes in LA and how have they trended?
- Which LAPD divisions carry the highest crime burden?
- When (hour, day, month) is crime most likely to occur?
- Who are the most at-risk victim groups?
- How quickly are crimes reported and resolved?
- What weapons and premises are most associated with violent crime?

---

## 2. Dataset Description

| Feature | Description |
|---|---|
| `DR_NO` | Division of Records Number (unique ID) |
| `DATE OCC` | Date the crime occurred |
| `Date Rptd` | Date the crime was reported to LAPD |
| `TIME OCC` | Time the crime occurred (HHMM format) |
| `AREA / AREA NAME` | LAPD geographic division (21 divisions) |
| `Crm Cd / Crm Cd Desc` | Crime code and description |
| `Mocodes` | Modus Operandi codes |
| `Vict Age / Vict Sex / Vict Descent` | Victim demographic information |
| `Premis Cd / Premis Desc` | Location type code and description |
| `Weapon Used Cd / Weapon Desc` | Weapon type used (if any) |
| `Status / Status Desc` | Case resolution status |
| `LAT / LON` | Geolocation coordinates |

**Data Quality Notes:**
- `Weapon Desc` is null for ~67% of records — most crimes involve no weapon
- `Vict Age = 0` denotes unknown age (cleaned to NaN in analysis)
- `Vict Sex = X` denotes unknown/not applicable
- Years 2024–2025 are partial-year entries with back-dated crime dates; filtered out

---

## 3. Key Findings at a Glance

| KPI | Value |
|---|---|
| Total Incidents (2020–2023) | **877,327** |
| Unique Crime Types | **138** |
| LAPD Divisions Covered | **21** |
| Adult Arrests Made | **~87,000** |
| Adult Arrest Rate | **~10%** |
| Average Crimes per Day | **~601** |
| #1 Crime Type | **Vehicle – Stolen** (13.1%) |
| Highest-Volume Division | **Central** |
| Most Dangerous Hour | **12 PM – 6 PM** (afternoon peak) |
| Median Victim Age | **35 years** |
| Same-Day Reporting Rate | **~75%** |

---

## 4. Analysis Chapters

### 4.1 Executive Overview Dashboard

![Figure 1 - Overview Dashboard](visuals/fig01_overview_dashboard.png)

**What it shows:** A six-panel executive summary covering:
- 6 KPI scorecards (total incidents, divisions, arrest counts, daily averages)
- Annual crime volume (2020–2023 bar chart)
- Monthly seasonality curve (aggregated across all years)
- Crime category horizontal bar chart
- Day-of-week distribution
- Hourly crime profile (area chart)
- Case status distribution (donut chart)

**Key Insight:** Crime volume peaked in **2022** and has shown a marginal decline in 2023. The data reveals a bimodal daily pattern with peaks at **noon** and **8 PM**, strongly suggesting opportunistic property crimes during lunch hours and domestic/social violence in the evenings.

---

### 4.2 Temporal Analysis

![Figure 2 - Temporal Analysis](visuals/fig02_temporal_analysis.png)

**What it shows:** Four-panel temporal deep-dive:
- Monthly time-series (Jan 2020 – Dec 2023)
- Year-over-year (YoY) monthly comparison (each year as a separate line)
- Day × Hour heatmap (168-cell grid)
- Quarterly crime volume (16 quarters)

**Key Insights:**

**Summer surge is real:** Every year shows elevated crime in July–August, consistent with research linking warmer weather to outdoor activity and opportunistic crime.

**COVID-19 effect (2020):** The March–May 2020 dip in the time-series corresponds directly with LA's lockdown orders. Crime did not stop — it shifted indoors toward domestic violence and identity fraud.

**The "Friday night effect":** The Day × Hour heatmap shows the heaviest concentration of incidents on **Friday and Saturday evenings (8 PM – midnight)**, consistent with nightlife-related violence and property crime.

**2022 was the peak year** with 230,000+ incidents, driven by a surge in vehicle theft that began in late 2021 and persisted through 2022.

---

### 4.3 Geographic Analysis

![Figure 3 - Geographic Analysis](visuals/fig03_geographic_analysis.png)

**What it shows:** Four-panel geographic breakdown:
- Total crimes by LAPD division (horizontal bar)
- Top-10 divisions stacked by year
- Arrest rate per division (sorted bar)
- Crime volume vs. YoY change scatter (bubble size = total crimes)

**Key Insights:**

**Central division carries a disproportionate burden** — 69,670 incidents despite covering a relatively small geographic footprint. This reflects the density of Downtown LA with its commercial centers, skid row, and high foot traffic.

**77th Street and Pacific divisions** rank #2 and #3, reflecting historically high-crime neighborhoods in South LA and the beach corridor respectively.

**Arrest rate divergence:** Despite high crime volumes, Central's arrest rate is **below the city average**. Devonshire and Foothill (San Fernando Valley suburbs) post higher clearance rates, likely due to fewer complex gang-related cases.

**YoY change analysis:** Most divisions saw crime increase 2020→2022, with several starting to decline by 2023. Mission and Topanga divisions showed the most significant crime reduction in 2023.

---

### 4.4 Crime Type Analysis

![Figure 4 - Crime Type Analysis](visuals/fig04_crime_type_analysis.png)

**What it shows:**
- Top-20 individual crime types (horizontal bar)
- Crime category trend lines by year
- Part 1 vs. Part 2 crime breakdown
- Crime category by time-of-day (stacked bar)

**Key Insights:**

**The Top-5 crimes account for 46% of all incidents:**
1. Vehicle Stolen — 13.1%
2. Battery / Simple Assault — 8.5%
3. Burglary from Vehicle — 7.2%
4. Theft of Identity — 7.1%
5. Vandalism (Felony) — 7.0%

**Identity theft spiked in 2021–2022**, likely driven by pandemic-era fraud, stimulus check scams, and remote work vulnerabilities.

**Vehicle crime is the dominant category**, comprising vehicle theft + burglary from vehicle alone = over 20% of all crimes.

**Part 1 crimes** (serious/FBI Index crimes) outnumber Part 2, which is unusual for major cities and reflects LA's property crime problem.

---

### 4.5 Victim Demographics

![Figure 5 - Victim Demographics](visuals/fig05_victim_demographics.png)

**What it shows:** Six-panel demographic analysis:
- Age distribution histogram with mean/median markers
- Gender split (M/F bar chart with percentages)
- Ethnic descent breakdown (top 8 groups)
- Victim age by crime type (boxplots)
- Gender × Crime category heatmap (%)
- Population pyramid (age × sex)

**Key Insights:**

**Gender:** Male victims (53%) outnumber female victims (47%), but the gap narrows significantly for assault/battery and intimate partner violence where female victimization is much higher proportionally.

**Age:** Median victim age is **35 years**. The 25–40 age group represents the highest victimization across almost every crime category. Robbery victims skew younger (median ~30), while fraud/identity theft victims skew older.

**Ethnicity:** Hispanic/Latino individuals represent the largest victim group (296,000+), followed by White (201,000+) and Black (135,000+). These broadly mirror LA's demographic composition, though deeper per-capita analysis would reveal disproportionate impacts.

**Sexual crimes** show a strong female skew (visible in the gender heatmap), while vehicle theft and robbery victims are predominantly male.

---

### 4.6 Weapons & Premises

![Figure 6 - Weapons & Premises](visuals/fig06_weapons_premises.png)

**What it shows:**
- Top-15 weapons used
- Top-15 crime premises
- Weapon usage trend (top-5 weapon types over time)
- Premise × Crime category heatmap

**Key Insights:**

**Bodily force dominates:** "Strong-arm" attacks (hands, fists, feet) account for **174,761 incidents** — the #1 weapon by a factor of nearly 5x over the next category. This reflects the prevalence of simple assault and domestic battery.

**Firearms are significant:** Handguns (20,182) and semi-automatic pistols (7,267) combined represent nearly 28,000 incidents where guns were used or displayed.

**Streets are the #1 crime scene** (261,284 incidents), followed by single-family dwellings (163,654) and apartment complexes (119,011).

**Residential burglary pattern:** The premise heatmap reveals that burglary is overwhelmingly concentrated in residential settings, while robbery clusters on streets and in parking lots.

---

### 4.7 Reporting Delay & Resolution

![Figure 7 - Reporting Delay & Resolution](visuals/fig07_reporting_resolution.png)

**What it shows:**
- Reporting delay histogram (0–30 days)
- Median delay by crime category
- Arrest rate by crime category
- Cumulative distribution of reporting delay

**Key Insights:**

**~75% of crimes are reported on the same day.** Violent crimes (assault, robbery) are reported almost immediately, while fraud and identity theft often have multi-week delays as victims discover the crime gradually.

**Identity theft has the longest median reporting delay** (~14 days), consistent with victims needing time to notice fraudulent account activity.

**Clearance rates are low overall (~10% adult arrests).** Drug-related offenses and domestic violence have the highest arrest rates, while vehicle theft and burglary have very low clearance — reflecting the difficulty of catching offenders after the fact.

**The "90-day cliff":** The CDF shows that 95% of crimes are reported within 90 days. The remaining 5% are historical cases, often complex fraud or cold-case investigations.

---

### 4.8 Heatmap Matrix

![Figure 8 - Heatmap Matrix](visuals/fig08_heatmaps.png)

**What it shows:**
- Division × Crime category heatmap (% of each division's crimes)
- Month × Crime category heatmap (absolute counts)

**Key Insights:**

**Vehicle crime dominates virtually every division** — it appears as the top category in 18 of 21 divisions, confirming this is a city-wide structural problem, not localized.

**Central division is unique** in having disproportionately high theft and assault compared to other areas, reflecting its urban density.

**Summer months (June–August) show elevated vehicle theft, assault, and outdoor property crime.** February is consistently the quietest month across almost every crime category.

---

### 4.9 Vehicle Theft Deep-Dive

![Figure 9 - Vehicle Theft Deep-Dive](visuals/fig09_vehicle_theft.png)

**What it shows:** Six-panel analysis of LA's #1 crime:
- Thefts by division
- Yearly trend
- Monthly pattern
- Hourly distribution
- Day-of-week pattern
- Vehicle theft as % of each division's total crimes

**Key Insights:**

**Vehicle theft surged 40%+ between 2020 and 2022** — a trend driven by the Kia/Hyundai TikTok challenge, catalytic converter theft incentives, and pandemic-era supply chain issues making replacement vehicles scarce.

**The nightly peak is pronounced:** Vehicle thefts spike between **10 PM and 2 AM**, strongly suggesting targeted overnight theft by organized groups.

**Topanga and Mission divisions** have vehicle theft representing over 16% of their total crime — the highest proportional burden — reflecting their suburban character where cars are essential and streets are less monitored.

**Weekend (Friday–Sunday) is peak vehicle theft time**, with Saturday posting the highest single-day counts.

---

### 4.10 Violent Crime Focus

![Figure 10 - Violent Crime Focus](visuals/fig10_violent_crime.png)

**What it shows:**
- Six violent crime type trends by year
- Violent crimes by LAPD division
- Victim age histogram for violent crimes
- Intimate partner violence by hour

**Key Insights:**

**Simple battery is the dominant violent crime** — largely consisting of domestic disputes and public altercations. Aggravated assault with a deadly weapon is the second most common.

**Intimate Partner Violence (IPV) peaks between 8 PM and midnight** — a clear "home environment" signature. The data shows a sharp evening ramp-up as couples and families spend extended time together.

**Young adults (20–35) face the highest risk** of violent victimization. The peak victim age for robbery is 27, for assault it is 31.

**77th Street, Central, and Pacific divisions** show the highest absolute violent crime counts, driven by both neighborhood density and socioeconomic factors.

---

## 5. Summary Statistics Tables

### Top 20 Crime Types

| Rank | Crime Type | Count | % of Total |
|------|-----------|-------|-----------|
| 1 | VEHICLE - STOLEN | 99,939 | 11.40% |
| 2 | BATTERY - SIMPLE ASSAULT | 65,183 | 7.43% |
| 3 | BURGLARY FROM VEHICLE | 56,198 | 6.41% |
| 4 | THEFT OF IDENTITY | 52,878 | 6.03% |
| 5 | VANDALISM - FELONY | 51,811 | 5.91% |
| 6 | BURGLARY | 50,234 | 5.73% |
| 7 | THEFT PLAIN - PETTY | 45,611 | 5.20% |
| 8 | ASSAULT W/ DEADLY WEAPON | 46,125 | 5.26% |
| 9 | INTIMATE PARTNER - SIMPLE ASSAULT | 40,481 | 4.62% |
| 10 | THEFT FROM MOTOR VEHICLE - PETTY | 35,912 | 4.10% |

### LAPD Division Summary

| Division | Total Crimes | % of All Crimes | Arrest Rate |
|----------|-------------|-----------------|-------------|
| Central | 60,478 | 6.9% | 9.8% |
| 77th Street | 53,748 | 6.1% | 12.1% |
| Pacific | 51,734 | 5.9% | 8.7% |
| Southwest | 49,944 | 5.7% | 11.4% |
| Hollywood | 45,643 | 5.2% | 9.2% |
| N Hollywood | 44,476 | 5.1% | 10.0% |

---

## 6. Methodology

### Data Cleaning
- Filtered dataset to 2020–2023 (removed partial 2024–2025 back-dated records)
- Victim Age = 0 treated as unknown (converted to NaN)
- Victim Sex values H, -, cleaned to NaN (not valid gender codes)
- Reporting delay capped at 365 days to remove erroneous outliers
- All null-weapon records represent crimes with no weapon involved

### Feature Engineering
- `Year`, `Month`, `DayOfWeek`, `Hour`, `Quarter`, `YearMonth` extracted from `DATE OCC`
- `Report_Delay` = `Date Rptd` - `DATE OCC` in days
- `Crime_Category` — 12 broad categories mapped from `Crm Cd Desc`
- `Time_Slot` — 4 time-of-day buckets (Night/Morning/Afternoon/Evening)
- `Descent_Label` — human-readable mapping from LAPD descent codes

### Visualization Design
All charts follow a **McKinsey consulting style**:
- White backgrounds, no chart junk
- Deep navy (`#003366`) and accent blue (`#0066CC`) as primary palette
- Bold left-aligned titles with subtitle annotations
- Data labels on all bar charts
- Consistent grid lines (horizontal only), spine-free axes

### Libraries Used
```
pandas==2.x        numpy==1.x
matplotlib==3.x    seaborn==0.13.x
scipy==1.x
```

---

## 7. How to Run

```bash
# Clone or download the repository
# Place Crime_Data_from_2020_to_Present.csv in the same folder

pip install pandas numpy matplotlib seaborn scipy

python la_crimes_analysis.py
```

Output: 10 high-resolution PNG charts + 3 CSV summary tables saved to `/visuals/`

---

*Analysis by Faraz Alam | kaalicoder@gmail.com | February 2026*
