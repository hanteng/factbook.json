# Research Note

- conversation recorded archive: https://share.gemini.google/OSMUmMLITH15

```python
import pandas as pd
import os

print("Files in cwd:", os.listdir('.'))
df = pd.read_csv('country-code-factbook.csv')
print("Shape:", df.shape)
print("Columns:", list(df.columns))
print("\nentity_type value counts:")
if 'entity_type' in df.columns:
    print(df['entity_type'].value_counts(dropna=False))
print("\nis_independent value counts:")
if 'is_independent' in df.columns:
    print(df['is_independent'].value_counts(dropna=False))
print("\nFirst 5 rows:")
print(df.head(5).to_string())


```

```text
Files in cwd: ['country-code-factbook.csv', 'SKILL.md']
Shape: (262, 17)
Columns: ['gec_code', 'gec_lower', 'factbook_region', 'rel_path', 'factbook_name', 'match_status', 'ISO3166-1-Alpha-2', 'ISO3166-1-Alpha-3', 'ISO3166-1-numeric', 'M49', 'official_name_en', 'CLDR display name', 'Region Name', 'Sub-region Name', 'Intermediate Region Name', 'is_independent', 'wikidata_id']

entity_type value counts:

is_independent value counts:
is_independent
Yes                       196
NaN                        18
Territory of GB            12
Territory of FR             4
Territory of AU             4
In contention               3
Territory of NO             3
Territory of US             3
Part of NL                  3
Part of FR                  3
Crown dependency of GB      3
Commonwealth of US          2
Associated with NZ          2
Part of CN                  2
Part of DK                  2
International               1
Territory of NZ             1
Name: count, dtype: int64

First 5 rows:
  gec_code gec_lower factbook_region        rel_path factbook_name match_status ISO3166-1-Alpha-2 ISO3166-1-Alpha-3  ISO3166-1-numeric    M49 official_name_en CLDR display name Region Name     Sub-region Name Intermediate Region Name is_independent                         wikidata_id
0       AG        ag          africa  africa/ag.json       Algeria      matched                DZ               DZA               12.0   12.0          Algeria           Algeria      Africa     Northern Africa                      NaN            Yes  https://www.wikidata.org/wiki/Q262
1       AO        ao          africa  africa/ao.json        Angola      matched                AO               AGO               24.0   24.0           Angola            Angola      Africa  Sub-Saharan Africa            Middle Africa            Yes  https://www.wikidata.org/wiki/Q916
2       BC        bc          africa  africa/bc.json      Botswana      matched                BW               BWA               72.0   72.0         Botswana          Botswana      Africa  Sub-Saharan Africa          Southern Africa            Yes  https://www.wikidata.org/wiki/Q963
3       BN        bn          africa  africa/bn.json         Benin      matched                BJ               BEN              204.0  204.0            Benin             Benin      Africa  Sub-Saharan Africa           Western Africa            Yes  https://www.wikidata.org/wiki/Q962
4       BY        by          africa  africa/by.json       Burundi      matched                BI               BDI              108.0  108.0          Burundi           Burundi      Africa  Sub-Saharan Africa           Eastern Africa            Yes  https://www.wikidata.org/wiki/Q967


```

```python
print("factbook_region value counts:")
print(df['factbook_region'].value_counts(dropna=False))

print("\nRows where is_independent is NaN:")
print(df[df['is_independent'].isna()][['gec_code', 'factbook_region', 'factbook_name', 'ISO3166-1-Alpha-3', 'match_status', 'is_independent']].to_string())

print("\nRows where is_independent is 'In contention' or 'International':")
print(df[df['is_independent'].isin(['In contention', 'International'])][['gec_code', 'factbook_region', 'factbook_name', 'ISO3166-1-Alpha-3', 'match_status', 'is_independent']].to_string())


```

```text
factbook_region value counts:
factbook_region
africa                         56
europe                         55
central-america-n-caribbean    33
australia-oceania              30
east-n-southeast-asia          22
middle-east                    16
south-america                  14
central-asia                    9
south-asia                      9
north-america                   7
oceans                          5
antarctica                      4
meta                            1
world                           1
Name: count, dtype: int64

Rows where is_independent is NaN:
       gec_code              factbook_region                                                                                             factbook_name ISO3166-1-Alpha-3 match_status is_independent
62           AT            australia-oceania                                                                               Ashmore and Cartier Islands               NaN    unmatched            NaN
66           CR            australia-oceania                                                                                         Coral Sea Islands               NaN    unmatched            NaN
86           UM            australia-oceania  Baker Island, Howland Island, Jarvis Island, Johnston Atoll, Kingman Reef, Midway Islands, Palmyra Atoll               NaN    unmatched            NaN
88           WQ            australia-oceania                                                                                               Wake Island               NaN    unmatched            NaN
96           BQ  central-america-n-caribbean                                                                                            Navassa Island               NaN    unmatched            NaN
145          PF        east-n-southeast-asia                                                                                           Paracel Islands               NaN    unmatched            NaN
146          PG        east-n-southeast-asia                                                                                           Spratly Islands               NaN    unmatched            NaN
157          AX                       europe                                                                                                  Akrotiri               NaN    unmatched            NaN
164          DX                       europe                                                                                                  Dhekelia               NaN    unmatched            NaN
165          EE                       europe                                                                                                        ee               NaN    unmatched            NaN
209  CATEGORIES                         meta                                                                                                categories               NaN    unmatched            NaN
229          IP                north-america                                                                                         Clipperton Island               NaN    unmatched            NaN
233          OO                       oceans                                                                                                        oo               NaN    unmatched            NaN
234          XO                       oceans                                                                                                        xo               NaN    unmatched            NaN
235          XQ                       oceans                                                                                                        xq               NaN    unmatched            NaN
236          ZH                       oceans                                                                                                        zh               NaN    unmatched            NaN
237          ZN                       oceans                                                                                                        zn               NaN    unmatched            NaN
261          XX                        world                                                                                                        xx               NaN    unmatched            NaN

Rows where is_independent is 'In contention' or 'International':
    gec_code factbook_region     factbook_name ISO3166-1-Alpha-3 match_status is_independent
52        WI          africa    Western Sahara               ESH      matched  In contention
56        AY      antarctica        Antarctica               ATA      matched  International
212       GZ     middle-east  Gaza, Gaza Strip               PSE      matched  In contention
224       WE     middle-east         West Bank               PSE      matched  In contention


```

```python
import pandas as pd

df = pd.read_csv('country-code-factbook.csv')

# Check TWN and key entities
print("Check TWN:", df[df['ISO3166-1-Alpha-3'] == 'TWN'][['gec_code', 'factbook_name', 'is_independent']].to_dict('records'))

TIER_ZH = {
    'SP': '超級強權',
    'MP1_MAJOR': '中「上」強權',
    'MP2_PRINCIPAL': '中「地」強權',
    'MP3_CRITICAL': '中「關」強權',
    'ROW_SOVEREIGN': '一般主權國家',
    'TERRITORY': '非獨立領土',
    'AGGREGATE': '聚合體',
}

# Sets from SKILL.md v1.2
AGGREGATE_GECS = {'EE', 'XX', 'CATEGORIES', 'OO', 'XO', 'XQ', 'ZH', 'ZN'}
SP_SET = {'USA', 'CHN'}
MP1_P5 = {'GBR', 'FRA', 'RUS'}
MP1_NON_P5 = {'DEU', 'JPN'}
MP2_G20 = {'ARG', 'AUS', 'BRA', 'CAN', 'IND', 'IDN', 'ITA', 'KOR', 'MEX', 'SAU', 'ZAF', 'TUR'}
MP2_PEER = {'POL', 'ESP'}
MP3_FRONTLINE = {'TWN', 'ISR', 'UKR', 'PRK', 'IRN'}
MP3_CHOKEPOINT = {'SGP', 'NLD', 'IRL', 'SWE', 'NOR', 'FIN', 'ARE', 'QAT', 'EGY', 'CHE', 'DNK'}
MP3_EMERGING = {'VNM', 'PHL', 'NGA', 'KEN', 'COL', 'KAZ'}
WATCHLIST = {'PAK', 'THA', 'MYS', 'UZB', 'CHL', 'DZA', 'OMN'}

# Agency mechanisms (Dimension A)
AGENCY_AUTONOMOUS_BROKER = {'SGP', 'NOR', 'QAT', 'CHE', 'AUS', 'CAN', 'BRA', 'SWE', 'FIN'}
AGENCY_CHOKEPOINT = {'TWN', 'NLD', 'SAU', 'ARE', 'EGY', 'KAZ', 'DNK'}
AGENCY_FRONTLINE = {'UKR', 'PRK', 'ISR', 'IRN'}
AGENCY_PASSIVE_DOMICILE = {'IRL'}

# Order orientation (Dimension B)
STATUS_QUO_CORE = {
    'USA', 'GBR', 'FRA', 'DEU', 'JPN', 'CAN', 'AUS', 'ITA', 'KOR', 'POL', 'ESP',
    'NLD', 'SWE', 'NOR', 'FIN', 'DNK', 'CHE', 'IRL', 'TWN', 'ISR', 'UKR', 'PHL', 'COL'
}
HEDGING_BRIDGE = {
    'SGP', 'IND', 'IDN', 'BRA', 'ZAF', 'TUR', 'SAU', 'ARE', 'QAT', 'EGY',
    'VNM', 'KAZ', 'NGA', 'KEN', 'MEX', 'ARG'
}
REVISIONIST_CONTESTER = {'CHN', 'RUS', 'IRN', 'PRK'}

def classify_row(row):
    gec = str(row['gec_code']).strip() if pd.notna(row['gec_code']) else ''
    iso3 = str(row['ISO3166-1-Alpha-3']).strip() if pd.notna(row['ISO3166-1-Alpha-3']) else ''
    region = str(row['factbook_region']).strip() if pd.notna(row['factbook_region']) else ''
    is_ind = str(row['is_independent']).strip() if pd.notna(row['is_independent']) else ''
    name = str(row['official_name_en']).strip() if pd.notna(row['official_name_en']) else str(row['factbook_name']).strip()

    # Step 1: Non-Country & Sovereignty Gate
    if gec in AGGREGATE_GECS or region in {'oceans', 'world', 'meta'}:
        tier = 'AGGREGATE'
        sub = 'Aggregate / Supranational / Ocean' if gec != 'CATEGORIES' else 'Metadata'
        agency = 'Non_Applicable'
        order = 'Non_Applicable'
        sum_en = f"{name} is a non-state aggregate, ocean, supranational body, or metadata record excluded from sovereign tiering."
        sum_zh = f"{name} 為非國家聚合體、海洋、超國家組織或中繼資料，不納入主權國家分級。"
        status = 'non_sovereign'
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, status])

    if is_ind != 'Yes':
        tier = 'TERRITORY'
        sub = 'Dependent Territory'
        agency = 'Non_Applicable'
        order = 'Non_Applicable'
        parent_note = f" ({is_ind})" if is_ind else ""
        if iso3 in {'GIB', 'GUM', 'GRL'}:
            sum_en = f"{name}{parent_note} is a non-sovereign territory with strategic overseas basing or maritime utility for its administering power."
            sum_zh = f"{name} 為非獨立領土，具戰略海外基地或海上交通線節點價值，由其管轄強權行使國策能力。"
        else:
            sum_en = f"{name}{parent_note} is a non-sovereign or disputed territory classified under Step 1 sovereignty gate."
            sum_zh = f"{name} 為非獨立或主權爭議領土，依步驟一主權門檻歸類為非獨立領土。"
        status = 'non_sovereign'
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, status])

    # Step 2: Super Powers
    if iso3 in SP_SET:
        tier = 'SP'
        sub = 'Super Power'
        agency = 'Autonomous_Broker'
        order = 'Status_Quo_Core' if iso3 == 'USA' else 'Revisionist_Contester'
        if iso3 == 'USA':
            sum_en = "United States holds comprehensive bipolar systemic dominance across global GDP (>15% share), nuclear triad, power projection, and rule-making."
            sum_zh = "美國具全球總體經濟、核三位一體與規則制定之全面兩極體系主導地位。"
        else:
            sum_en = "China holds comprehensive bipolar systemic dominance across global GDP (>15% share), strategic military capabilities, and global supply chains."
            sum_zh = "中國具全球總體經濟、戰略軍力與全球供應鏈節點之全面兩極體系主導地位。"
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, 'ai_draft'])

    # Step 3: Major Powers
    if iso3 in MP1_P5:
        tier = 'MP1_MAJOR'
        sub = 'P5 Major'
        agency = 'Autonomous_Broker'
        order = 'Revisionist_Contester' if iso3 == 'RUS' else 'Status_Quo_Core'
        sum_en = f"{name} is a traditional great power acting as a systemic pillar via UNSC P5 status and nuclear deterrence."
        sum_zh = f"{name} 為傳統強權，透過聯合國安理會常任理事國地位與核威懾作為體系支柱。"
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, 'ai_draft'])

    if iso3 in MP1_NON_P5:
        tier = 'MP1_MAJOR'
        sub = 'Non-P5 Major'
        agency = 'Autonomous_Broker'
        order = 'Status_Quo_Core'
        sum_en = f"{name} is a top-tier G7 industrial, financial, and normative major power below superpower scale."
        sum_zh = f"{name} 為非安理會常任之 G7 頂級工業、金融與規範性大國，具備強大國策能力。"
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, 'ai_draft'])

    # Step 4: Principal Regional & Domain Powers
    if iso3 in MP2_G20 or iso3 in MP2_PEER:
        tier = 'MP2_PRINCIPAL'
        sub = 'G20 Sovereign Anchor' if iso3 in MP2_G20 else 'Regional + Domain'
        agency = 'Autonomous_Broker' if iso3 in AGENCY_AUTONOMOUS_BROKER else ('Chokepoint_Gatekeeper' if iso3 in AGENCY_CHOKEPOINT else 'Regional_Standard')
        order = 'Status_Quo_Core' if iso3 in STATUS_QUO_CORE else ('Hedging_Bridge' if iso3 in HEDGING_BRIDGE else 'Status_Quo_Core')
        sum_en = f"{name} serves as a principal regional and domain power anchored by {'G20 sovereign membership' if iso3 in MP2_G20 else 'top-25 global GDP scale and regional anchor role'}."
        sum_zh = f"{name} 為重要區域與領域強權，具備{'G20 主權成員' if iso3 in MP2_G20 else '全球前25大經濟規模與區域支柱'}之國策能力。"
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, 'ai_draft'])

    # Step 5: Critical Substantive Middle Powers
    if iso3 in MP3_FRONTLINE:
        tier = 'MP3_CRITICAL'
        sub = 'Frontline & Tech Chokepoint' if iso3 == 'TWN' else 'Frontline_Flashpoint'
        agency = 'Chokepoint_Gatekeeper' if iso3 == 'TWN' else 'Frontline_Flashpoint'
        order = 'Status_Quo_Core' if iso3 in STATUS_QUO_CORE else 'Revisionist_Contester'
        if iso3 == 'TWN':
            sum_en = "Taiwan is both a frontline geopolitical flashpoint and an indispensable global chokepoint in advanced semiconductor manufacturing."
            sum_zh = "台灣兼具前線地緣政治熱點與先進半導體供應鏈節點之關鍵扼制地位。"
        else:
            sum_en = f"{name} is a frontline flashpoint state whose security and regime dynamics directly shape superpower intervention or systemic crisis."
            sum_zh = f"{name} 為前線地緣政治熱點國家，其安全局勢直接牽動大國干預與體系危機。"
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, 'ai_draft'])

    if iso3 in MP3_CHOKEPOINT:
        tier = 'MP3_CRITICAL'
        sub = 'SLOC & Finance Hub'
        agency = 'Passive_Domicile' if iso3 in AGENCY_PASSIVE_DOMICILE else ('Autonomous_Broker' if iso3 in AGENCY_AUTONOMOUS_BROKER else 'Chokepoint_Gatekeeper')
        order = 'Status_Quo_Core' if iso3 in STATUS_QUO_CORE else 'Hedging_Bridge'
        sum_en = f"{name} punches above its size through gatekeeper control over critical supply chains, SLOCs, financial/data routing, or sovereign wealth."
        sum_zh = f"{name} 憑藉關鍵供應鏈節點、海上交通線、金融數據路由或主權財富基金展現高於體量之國策能力。"
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, 'ai_draft'])

    if iso3 in MP3_EMERGING:
        tier = 'MP3_CRITICAL'
        sub = 'Emerging Node'
        agency = 'Chokepoint_Gatekeeper' if iso3 == 'KAZ' else 'Regional_Standard'
        order = 'Status_Quo_Core' if iso3 in STATUS_QUO_CORE else 'Hedging_Bridge'
        sum_en = f"{name} is an emerging strategic and supply-chain node reshaping regional manufacturing or continental transit corridors."
        sum_zh = f"{name} 為新興戰略與供應鏈節點國家，正重塑區域製造或大陸過境走廊。"
        return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, 'ai_draft'])

    # Step 6: Other Sovereign States
    tier = 'ROW_SOVEREIGN'
    sub = 'MP3_Watchlist' if iso3 in WATCHLIST else 'None'
    agency = 'Regional_Standard'
    order = 'Hedging_Bridge' if iso3 in WATCHLIST else 'Status_Quo_Core'
    if iso3 in WATCHLIST:
        sum_en = f"{name} is a sovereign state on the MP3 watchlist; it exhibits notable regional weight but lacks an exclusive global chokepoint or flashpoint trigger."
        sum_zh = f"{name} 為一般主權國家並列入中「關」強權觀察名單，具區域影響力但尚未形成獨占性全球供應鏈節點或海上交通線扼制。"
    else:
        sum_en = f"{name} is a sovereign state exercising standard regional statecraft without meeting SP, MP1, MP2, or MP3 structural criteria."
        sum_zh = f"{name} 為一般主權國家，行使常規區域國策能力，未達更高層級結構性門檻。"
    return pd.Series([tier, TIER_ZH[tier], sub, agency, order, sum_en, sum_zh, 'ai_draft'])

new_cols = [
    'power_tier', 'power_tier_zh', 'sub_category', 'agency_mechanism',
    'order_orientation', 'strategic_summary_en', 'strategic_summary_zh', 'review_status'
]
df[new_cols] = df.apply(classify_row, axis=1)

# Export CSV
output_path = 'classified_gemini.csv'
df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f"Saved {len(df)} rows to {output_path}\n")
print("Tier Distribution:")
print(df['power_tier'].value_counts())
print("\nMP3_Watchlist count:", (df['sub_category'] == 'MP3_Watchlist').sum())


```

```text
Check TWN: [{'gec_code': 'TW', 'factbook_name': 'Taiwan', 'is_independent': 'Yes'}]
Saved 262 rows to classified_gemini.csv

Tier Distribution:
power_tier
ROW_SOVEREIGN    153
TERRITORY         58
MP3_CRITICAL      22
MP2_PRINCIPAL     14
AGGREGATE          8
MP1_MAJOR          5
SP                 2
Name: count, dtype: int64

MP3_Watchlist count: 7


```

Your CSV file is ready


All **262 rows** of `country-code-factbook.csv` have been classified following the operational codebook in `SKILL.md` (v1.2) and exported to `classified_gemini.csv` with all required columns (`power_tier`, `power_tier_zh`, `sub_category`, `agency_mechanism`, `order_orientation`, `strategic_summary_en`, `strategic_summary_zh`, `review_status`).

### Tier Distribution Summary

| `power_tier` | `power_tier_zh` | Count | Notes |
| --- | --- | --- | --- |
| **`SP`** | 超級強權 | 2 | `USA`, `CHN` |
| **`MP1_MAJOR`** | 中「上」強權 | 5 | P5 (`GBR`, `FRA`, `RUS`) + Non-P5 G7 (`DEU`, `JPN`) |
| **`MP2_PRINCIPAL`** | 中「地」強權 | 14 | 12 G20 sovereign anchors + `POL`, `ESP` |
| **`MP3_CRITICAL`** | 中「關」強權 | 22 | 5 Frontline Flashpoints (incl. `TWN`), 11 SLOC/Finance Hubs, 6 Emerging Nodes |
| **`ROW_SOVEREIGN`** | 一般主權國家 | 153 | Includes **7** `MP3_Watchlist` states (`PAK`, `THA`, `MYS`, `UZB`, `CHL`, `DZA`, `OMN`) |
| **`TERRITORY`** | 非獨立領土 | 58 | Non-independent, disputed, or international territories (`is_independent != "Yes"`) |
| **`AGGREGATE`** | 聚合體 | 8 | Oceans (`OO`, `XO`, `XQ`, `ZH`, `ZN`), World (`XX`), EU (`EE`), and `CATEGORIES` metadata |

*Total rows: **262**.*

### Key Implementation Notes

* **Sovereignty First (Step 1):** Entities in `oceans`, `world`, `meta`, and `EE` (European Union) are assigned `AGGREGATE` with `review_status = "non_sovereign"`. All remaining non-`Yes` `is_independent` rows (including `GIB`, `GUM`, `GRL`, `ATA`, `ESH`, `GZ`, `WE`) are assigned `TERRITORY`.
* **Encoding & Schema:** Exported in UTF-8 with BOM (`utf-8-sig`) so Traditional Chinese (`繁體中文`) fields render properly in Excel and downstream HITL scripts.