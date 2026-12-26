---
name: middle-power-classifier
description: Operational codebook (v1.2) for classifying countries and territories into the 6-tier Middle Power Framework (SP, MP1_MAJOR, MP2_PRINCIPAL, MP3_CRITICAL, ROW_SOVEREIGN, TERRITORY) with IR-grounded agency and order-orientation dimensions.
---

# Middle Power Classification Codebook (`v1.2`)

## 1. Purpose & Theoretical Grounding
This codebook classifies all ~261 entities in the harmonized CIA World Factbook dataset (`data/external/country-code-factbook.csv`) into **one primary structural tier** plus **orthogonal behavioral and relational dimensions**. It reconciles positional/geoeconomic metrics (Farrell & Newman's weaponized interdependence; SLOCs) with behavioral middle-power theory (Cooper, Higgott & Nossal's niche diplomacy; Jordaan's traditional vs. emerging middle-power divide).

---

## 2. Step-by-Step Primary Tier Decision Tree

Evaluate every entity strictly in order from **Step 1 to Step 6**. Stop at the first matching rule:

### Step 1: Non-Country & Sovereignty Gate (Deterministic)
1. **Is `entity_type` in `{"ocean", "aggregate", "supranational"}`?** (e.g., `World`, `European Union`, oceans)
   - **YES** → Assign **`AGGREGATE`**.
2. **Is `is_independent == "Yes"`?**
   - **NO** (e.g., `Part of FR`, `Territory of US`, `SAR of CN`, disputed non-sovereign territories) → Assign **`TERRITORY`**.
   - **YES** → Proceed to Step 2.

### Step 2: Super Powers (`SP` / 超級強權)
- **Rule:** Does the state possess comprehensive bipolar systemic dominance across global nominal/PPP GDP (>15% world share), strategic nuclear triad/power projection, and global rule-making?
  - **YES** → Assign **`SP`** (`USA`, `CHN`).

### Step 3: Major Powers (`MP1_MAJOR` / 中「上」強權)
- **Rule:** Is the state a traditional great power below superpower scale that acts as a systemic pillar via **UNSC P5 nuclear deterrence** (`GBR`, `FRA`, `RUS`) OR **top-tier G7 industrial/financial/normative statecraft** (`DEU`, `JPN`)?
  - **YES** → Assign **`MP1_MAJOR`**.
  - *Boundary Note:* Exclude `ITA` (classify in `MP2_PRINCIPAL` due to primarily European/Mediterranean regional scope and absence of nuclear/top-3 systemic scale).

### Step 4: Principal Regional & Domain Powers (`MP2_PRINCIPAL` / 中「地」強權)
- **Rule (Quantitative + Institutional Guardrail):** Outside `SP` and `MP1`, does the sovereign state meet **either** of the following criteria?
  1. **G20 Sovereign Anchor:** Formal sovereign member of the G20 (`ARG`, `AUS`, `BRA`, `CAN`, `IND`, `IDN`, `ITA`, `KOR`, `MEX`, `SAU`, `ZAF`, `TUR`).
  2. **Top-20 Scale & Regional Anchor Peer:** Ranks within the **global top 25 in nominal or PPP GDP** AND acts as a primary regional military/industrial anchor or permanent G20-level participant (`POL`, `ESP`).
  - **YES** → Assign **`MP2_PRINCIPAL`**.

### Step 5: Critical Substantive Middle Powers (`MP3_CRITICAL` / 中「關」強權)
- **Rule:** For sovereign states not meeting Steps 2–4, does the state punch significantly above its aggregate size by meeting **at least one** of the following three functional mechanisms?
  1. **`Frontline_Flashpoint`:** Frontline geopolitical state whose security or regime fate directly triggers superpower intervention or systemic crisis (`TWN`, `ISR`, `UKR`, `PRK`, `IRN`).
  2. **`Critical Domain / SLOC Chokepoint Hub`:** Exercises monopolistic or gatekeeper control over critical global supply chains (e.g., advanced semiconductors, ASML lithography), maritime straits/canals (Malacca, Suez, Danish Straits), global financial/data routing, or mega-sovereign wealth funds (`SGP`, `NLD`, `IRL`, `SWE`, `NOR`, `FIN`, `ARE`, `QAT`, `EGY`, `CHE`, `DNK`).
  3. **`Emerging Strategic / Supply-Chain Node`:** High-growth demographic or resource anchor actively reshaping regional supply chains or continental transit corridors (`VNM`, `PHL`, `NGA`, `KEN`, `COL`, `KAZ`).
  - **YES** → Assign **`MP3_CRITICAL`**.

### Step 6: Other Sovereign States (`ROW_SOVEREIGN` / 一般主權國家)
- **Rule:** All remaining sovereign states (`is_independent == "Yes"`) that do not meet Steps 2–5.
  - **YES** → Assign **`ROW_SOVEREIGN`**.
  - *Watchlist Tagging:* For near-misses to `MP3` (e.g., `PAK`, `THA`, `MYS`, `UZB`, `CHL`, `DZA`, `OMN`), set `sub_category = "MP3_Watchlist"` and document the limiting factor in `reviewer_notes`.

---

## 3. Orthogonal Analytical Dimensions (Required for All Sovereign States)

To prevent conflating passive geopolitical salience with active diplomatic agency—or mixing status-quo and revisionist states—assign **both** dimensions below:

### Dimension A: `agency_mechanism` (How Power Is Exercised)
* **`Autonomous_Broker`**: Exercises proactive diplomatic mediation, multilateral coalition-building, or niche norm entrepreneurship (e.g., `SGP`, `NOR`, `QAT`, `CHE`, `AUS`, `CAN`, `BRA`).
* **`Chokepoint_Gatekeeper`**: Derives structural leverage from governing critical technology monopolies, energy supplies, sovereign wealth, or maritime/land transit corridors (e.g., `TWN`, `NLD`, `SAU`, `ARE`, `EGY`, `KAZ`, `DNK`).
* **`Frontline_Flashpoint`**: Systemic salience is driven primarily by acute existential security, military deterrence, or active conflict dynamics (e.g., `UKR`, `PRK`, `ISR`, `IRN`).
* **`Passive_Domicile`**: Serves as a corporate, tax, or regulatory hub for multinational flows without commensurate autonomous geopolitical projection (e.g., `IRL`).
* **`Regional_Standard`**: Standard regional or local statecraft without systemic chokepoint or brokerage leverage (default for `ROW_SOVEREIGN`).

### Dimension B: `order_orientation` (Jordaan Traditional vs. Emerging Divide)
* **`Status_Quo_Core`**: Core-aligned defenders of existing Western/OECD/G7 liberal institutional rules (e.g., `GBR`, `FRA`, `DEU`, `JPN`, `CAN`, `AUS`, `ITA`, `KOR`, `POL`, `ESP`, `NLD`, `SWE`, `NOR`, `FIN`, `DNK`, `CHE`, `IRL`, `TWN`, `ISR`, `UKR`, `PHL`, `COL`).
* **`Hedging_Bridge`**: Multi-aligned middle powers actively balancing relations across competing poles (`USA` vs. `CHN`/`RUS`) or advocating incremental global governance reform (e.g., `SGP`, `IND`, `IDN`, `BRA`, `ZAF`, `TUR`, `SAU`, `ARE`, `QAT`, `EGY`, `VNM`, `KAZ`, `NGA`, `KEN`, `MEX`, `ARG`).
* **`Revisionist_Contester`**: States actively contesting or operating outside the US-led international order via sanctions-evasion, nuclear defiance, or revisionist alignment (e.g., `CHN`, `RUS`, `IRN`, `PRK`).
* **`Non_Applicable`**: Used for `TERRITORY` and `AGGREGATE`.

---

## 4. Required CSV / JSON Output Columns
When generating or reviewing classifications via `.scripts/01_hitl_prompt_dispatcher.py`, `.scripts/02_hitl_consensus_resolver.py`, and `.scripts/03_merge_final_to_json.py`, populate:

| Field Name | Allowed Values / Type | Description |
| :--- | :--- | :--- |
| `power_tier` | `SP`, `MP1_MAJOR`, `MP2_PRINCIPAL`, `MP3_CRITICAL`, `ROW_SOVEREIGN`, `TERRITORY`, `AGGREGATE` | Primary 6-tier classification (+ aggregate). |
| `power_tier_zh` | `超級強權`, `中「上」強權`, `中「地」強權`, `中「關」強權`, `一般主權國家`, `非獨立領土`, `聚合體` | Traditional Chinese tier label. |
| `sub_category` | String | e.g., `P5 Major`, `Non-P5 Major`, `Regional + Domain`, `Frontline & Tech Chokepoint`, `SLOC & Finance Hub`, `Emerging Node`, `MP3_Watchlist`, `Dependent Territory`, `None`. |
| `agency_mechanism` | `Autonomous_Broker`, `Chokepoint_Gatekeeper`, `Frontline_Flashpoint`, `Passive_Domicile`, `Regional_Standard`, `Non_Applicable` | Primary power/salience mechanism. |
| `order_orientation` | `Status_Quo_Core`, `Hedging_Bridge`, `Revisionist_Contester`, `Non_Applicable` | Orientation toward the international order. |
| `strategic_summary_en` | String (1–2 sentences) | Concise English justification grounded in codebook criteria. |
| `strategic_summary_zh` | String (1–2 sentences) | Traditional Chinese (繁體中文) summary using project terminology (`國策能力`, `海上交通線`, `供應鏈節點`). |
| `review_status` | `ai_draft`, `non_sovereign`, `unanimous`, `human_resolved` | Human-in-the-loop tracking status. |

---

## 5. Guardrails for AI & Human Reviewers
1. **Sovereignty First:** Never override `TERRITORY` or `AGGREGATE`. Strategic overseas bases/territories (`GIB`, `GUM`, `GRL`) remain `TERRITORY`; note their parent power's strategic use in `strategic_summary_en`.
2. **CSV-First Consistency:** Base classification judgments on `official_name_en`, `factbook_name`, `ISO3166-1-Alpha-3`, `gec_code`, `Region Name`, `Sub-region Name`, and `is_independent` in `data/external/country-code-factbook.csv` alongside established IR facts.
3. **Conservative `MP3` Promotion:** Do not promote non-seed states to `MP3_CRITICAL` without an explicit global chokepoint, flashpoint, or emerging supply-chain node mechanism.
