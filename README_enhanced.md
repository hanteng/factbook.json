# Integration of datasets/country-codes

Because datasets/country-codes rebuilds on the 1st of every month at 00:00 UTC, `GitHub Action` is designed to run on the 2nd of every month.

Instead of blindly overwriting `main`, the workflow should open an automated Pull Request whenever country-codes.csv changes. That allows the review of diffs in Positron or GitHub before merging and protects any human-reviewed labels from accidental overwrites.

```cmd
curl -fsSL "https://raw.githubusercontent.com/datasets/country-codes/refs/heads/main/data/country-codes.csv" -o data/external/country-codes.csv
pip install pandas pydantic google-genai
```

# Step 1: Deterministic Code Harmonization

python .scripts/00_harmonize_codes.py


Note. generating  `country-code-factbook.csv` [link](https://github.com/hanteng/factbook.json/blob/master/data/external/country-code-factbook.csv)as a single flat master crosswalk table —it gives Python, R, and human reviewers one canonical lookup file without scanning 260+ JSONs.

This audit table is super revealing—every single one of the 26 discrepancy rows (18 factbook_only + 8 iso_only) makes complete geopolitical and structural sense.
Even better: Kosovo (kv) and West Bank (we) already matched cleanly via your comma-separated FIPS splitter (SRB has "RI,KV" and PSE has "GZ,WE"). What remains are just three distinct buckets:
1. 1 Metadata File to Exclude (meta/categories.json). This is a schema lookup file inside factbook.json, not a country or territory—exclude meta from find_factbook_jsons() so your dataset drops from 262 to 261 true geographic entities.
2. 8 Non-Country Geographic Aggregates (world/xx.json, oceans/*.json, europe/ee.json). These are World, the 5 oceans (oo, xo, xq, zh, zn), and the European Union (ee). Keep them in country-code-factbook.csv tagged as aggregate or supranational so your Gemini enrichment script knows not to score them as individual middle-power states.
3. 9 Small/Disputed Territories (UM, WQ, BQ, AT, CR, AX, DX, IP, PF, PG). Notably, UM, WQ, and BQ in Factbook map directly to UMI (United States Minor Outlying Islands), which showed up as iso_only because country-codes.csv lists a lowercase "a" in its FIPS column for UMI!

Ready-to-Use data/external/gec_overrides.csv

Save this file as data/external/gec_overrides.csv. It maps the remaining Factbook territories to their exact ISO/Wikidata parents and tags aggregates (EE, XX, oceans) so your downstream scripts handle every row cleanly:

```csv
gec_code,entity_type,ISO3166-1-Alpha-2,ISO3166-1-Alpha-3,ISO3166-1-numeric,M49,official_name_en,CLDR display name,Region Name,Sub-region Name,Intermediate Region Name,is_independent,wikidata_id
UM,territory,UM,UMI,581,581,United States Minor Outlying Islands,U.S. Outlying Islands,Oceania,Micronesia,,Territories of US,https://www.wikidata.org/wiki/Q16645
WQ,territory,UM,UMI,581,581,Wake Island (U.S. Minor Outlying Islands),Wake Island,Oceania,Micronesia,,Territories of US,https://wikidata.org
BQ,territory,UM,UMI,581,581,Navassa Island (U.S. Minor Outlying Islands),Navassa Island,Americas,Latin America and the Caribbean,Caribbean,Territories of US,https://wikidata.org
AT,territory,AU,AUS,036,036,Ashmore and Cartier Islands,Ashmore & Cartier Islands,Oceania,Australia and New Zealand,,Territory of AU,https://wikidata.org
CR,territory,AU,AUS,036,036,Coral Sea Islands,Coral Sea Islands,Oceania,Australia and New Zealand,,Territory of AU,https://wikidata.org
IP,territory,FR,FRA,250,250,Clipperton Island,Clipperton Island,Americas,Latin America and the Caribbean,Central America,Territory of FR,https://wikidata.org
AX,territory,CY,CYP,196,196,Akrotiri Sovereign Base Area,Akrotiri,Asia,Western Asia,,Territory of GB,https://wikidata.org
DX,territory,CY,CYP,196,196,Dhekelia Sovereign Base Area,Dhekelia,Asia,Western Asia,,Territory of GB,https://wikidata.org
PF,disputed_territory,,,000,000,Paracel Islands,Paracel Islands,Asia,South-eastern Asia,,In contention,https://wikidata.org
PG,disputed_territory,,,000,000,Spratly Islands,Spratly Islands,Asia,South-eastern Asia,,In contention,https://wikidata.org
EE,supranational,EU,EUR,999,999,European Union,European Union,Europe,,,Supranational,https://wikidata.org
XX,aggregate,,,001,001,World,World,,,,Aggregate,https://wikidata.org
OO,ocean,,,000,000,Southern Ocean,Southern Ocean,,,,Ocean,https://wikidata.org
XO,ocean,,,000,000,Indian Ocean,Indian Ocean,,,,Ocean,https://wikidata.org
XQ,ocean,,,000,000,Arctic Ocean,Arctic Ocean,,,,Ocean,https://wikidata.org
ZH,ocean,,,000,000,Atlantic Ocean,Atlantic Ocean,,,,Ocean,https://wikidata.org
ZN,ocean,,,000,000,Pacific Ocean,Pacific Ocean,,,,Ocean,https://wikidata.org
```

Two Small Updates for scripts/00_harmonize_codes.py

1. Add "meta" to EXCLUDED_DIRS:python
EXCLUDED_DIRS = {"data", "scripts", "meta", ".git", ".github", ".agents", "__pycache__", ".venv", "venv"}
Use code with caution.
This prevents meta/categories.json from being treated as a country.
2. Filter your Gemini enrichment loop (01_enrich_gemini.py) using is_independent:
When you run Gemini enrichment across your 261 harmonized entities, filter to sovereign states (is_independent == "Yes")—which gives you the ~195 independent countries—and skip Ocean, Aggregate, Supranational (unless you want an EU profile), and tiny uninhabited territories. That saves API tokens and keeps your middle-power comparison group clean.

Why the Remaining 7 iso_only Rows Are Fine As-Is

• Åland Islands (ALA) is an autonomous region of Finland (covered under europe/fi.json).
• Caribbean Netherlands (BES) is a special municipality grouping of the Netherlands (europe/nl.json).
• French Guiana (GUF), Guadeloupe (GLP), Martinique (MTQ), Mayotte (MYT), and Réunion (REU) are integral overseas departments of France (europe/fr.json).
• U.S. Minor Outlying Islands (UMI) is now mapped via UM, WQ, and BQ in gec_overrides.csv above. [1] (https://www.wikidata.org/wiki/Q5689), [2] (https://www.wikidata.org/wiki/Q27561), [3] (https://www.wikidata.org/wiki/Q3769), [4] (https://www.wikidata.org/wiki/Q17012), [5] (https://www.wikidata.org/wiki/Q17054), [6] (https://www.wikidata.org/wiki/Q17063), [7] (https://www.wikidata.org/wiki/Q17070), [8] (https://www.wikidata.org/wiki/Q16645)
If you'd like, I can share:
The complete, final scripts/00_harmonize_codes.py incorporating "meta" exclusion, gec_overrides.csv (entity_type), and both CSV outputsAn updated scripts/01_enrich_gemini.py pre-filtered to sovereign states (is_independent == "Yes") so you only enrich actual countries


## Interactive Explorer Page (index.qmd)

---
title: "Factbook Explorer"
format:
  html:
    page-layout: full
    theme: cosmo
---

Explore the harmonized CIA World Factbook dataset and AI/human-reviewed Middle Power classifications.

```{ojs}
//| echo: false
master = FileAttachment("data/external/country-code-factbook.csv").csv()
review = FileAttachment("data/review/middle_power_review.csv").csv()

// Join master crosswalk with review labels on gec_lower
joined = master.map(m => {
  const rev = review.find(r => r.gec_code === m.gec_lower) || {};
  return { ...m, ...rev };
})

viewof search = Inputs.search(joined, {
  placeholder: "Search by country, ISO3, GEC, or region..."
})

viewof statusFilter = Inputs.select(
  ["All", "Yes", "No", "Territory"],
  { label: "Sovereign Status (is_independent):", value: "Yes" }
)

filtered = search.filter(d =>
  statusFilter === "All" ? true : d.is_independent === statusFilter
)

viewof selectedRow = Inputs.table(filtered, {
  columns: [
    "gec_code",
    "ISO3166-1-Alpha-3",
    "official_name_en",
    "Sub-region Name",
    "middle_power_tier",
    "review_status"
  ],
  header: {
    gec_code: "GEC",
    "ISO3166-1-Alpha-3": "ISO3",
    official_name_en: "Country",
    "Sub-region Name": "Sub-region",
    middle_power_tier: "Middle Power Tier",
    review_status: "Review Status"
  },
  multiple: false,
  rows: 15
})
```

### Selected Country JSON Inspector

```{ojs}
//| echo: false
html`<div>
  \${selectedRow
    ? html`<p>Viewing: <strong>${selectedRow.official_name_en}</strong> (<code>data/enriched/${selectedRow.rel_path}</code>)</p>`
    : html`<p><em>Click any row in the table above to inspect its full enriched JSON record.</em></p>`}
</div>`

selectedJson = {
  if (!selectedRow || !selectedRow.rel_path) return null;
  const resp = await fetch(`data/enriched/\${selectedRow.rel_path}`);
  if (!resp.ok) return { note: "Enriched JSON not generated yet for this entity.", path: selectedRow.rel_path };
  return await resp.json();
}

// Render interactive collapsible JSON tree
selectedJson ? Inputs.textarea({
  value: JSON.stringify(selectedJson, null, 2),
  rows: 22,
  disabled: true
}) : ""
```

## Minimal _quarto.yml & GitHub Actions Deployment

_quarto.yml

```
project:
  type: website
  resources:
    - "data/enriched/**"
    - "data/external/*.csv"
    - "data/review/*.csv"

website:
  title: "Middle Power Factbook"
  navbar:
    left:
      - href: index.qmd
        text: Data Explorer
    right:
      - icon: github
        href: https://github.com<your-username>/factbook.json

format:
  html:
    toc: false
```