# Research Note

- conversation recorded archive: https://claude.ai/share/344808a9-ac9b-471e-a525-e3261c030bf3

I'll start by inspecting the factbook CSV to see its columns and row count.

The CSV has 262 rows and no `entity_type` column, which the codebook's Step 1 relies on. I'll look at the non-sovereign and blank-status rows to see how to handle that.

The CSV has no `entity_type` column, so Step 1's aggregate gate can't fire from a field. I'll check whether any aggregates are present by name. Next I'll list all 196 `Yes` rows so I can apply the tier criteria.

The data is clear enough to classify. Three things need handling before I write the file:

- **No `entity_type` column**, so Step 1's aggregate gate can't fire from a field. No aggregates like World or the EU are in the file anyway.
- **Data quirks**: Serbia appears twice (KV, RI), Svalbard and Jan Mayen share an ISO code, and the Palestine rows are duplicated. There are also 8 placeholder rows (`EE`, `OO`, `XX`, `CATEGORIES`, etc.) and 10 real territories with blank names.
- **Borderline cases**: the codebook seeds some states into MP3 (TWN, NLD, SWE, FIN) that a strict Step 4 reading might push up, and some non-seeded chokepoint states (PAN, DJI) that the conservative promotion rule holds on the watchlist.

I'll generate the file with a script so every row gets a consistent, traceable decision.

The script stopped on a missing Chinese name for San Marino (SMR). I'll add it and rerun.

All 262 rows are classified with no empty summaries. I'll reopen the output to confirm the encoding, column order, and a few key rows.

The `IndexError` came from my spot-check using the wrong code for Panama (its GEC code is `PM`, not `PAN`), not from the output. I'll rerun the check with the correct code.

The output checks out. I'll share the file.

I classified all 262 rows and wrote them to `classified_claude.csv`. The repo path you gave (`data/review/drafts/`) doesn't exist in my environment, so the file is in the outputs folder instead. Move it into place when you're ready.

**Tier counts**

| Tier | Count | Notes |
|---|---|---|
| SP | 2 | USA, CHN |
| MP1_MAJOR | 5 | GBR, FRA, RUS, DEU, JPN |
| MP2_PRINCIPAL | 14 | 12 G20 members plus POL and ESP |
| MP3_CRITICAL | 22 | Codebook seed list |
| ROW_SOVEREIGN | 153 | Includes 9 `MP3_Watchlist` near-misses |
| TERRITORY | 66 | 48 with `non_sovereign` status, 18 flagged for review |

No rows were classified as AGGREGATE, because the file has no `entity_type` column and no aggregate entities.

**Decisions that need your review**

- **Non-seeded chokepoints kept on the watchlist.** Panama (Panama Canal) and Djibouti (Bab-el-Mandeb) meet a Step 5 mechanism but aren't in the seed list. I applied the conservative-promotion guardrail and held them at `MP3_Watchlist`. Promoting either is a one-line change if you disagree.
- **Borderline MP3 seeds.** Taiwan's GDP sits near the Step 4 top-25 threshold, so a strict reading could place it in MP2. I followed the codebook's Step 5 seed. Sweden and Finland are seeded as critical-domain nodes, but their agency mechanism has weak evidence, so I noted that in their summaries.
- **Italy** is MP2 per the codebook's boundary note.
- **Territory status.** The gate sends every non-"Yes" row to TERRITORY, including Western Sahara, Gaza and the West Bank (`In contention`). Antarctica is also TERRITORY, since its status is `International`.

**Data problems in the source CSV**

- **Placeholder rows.** Eight rows (`EE`, `OO`, `XO`, `XQ`, `ZH`, `ZN`, `XX`, `CATEGORIES`) have no real entity. They're classified as TERRITORY with `sub_category = Placeholder_Row` and flagged `ai_draft`. I'd remove them before use.
- **Duplicates.** Serbia appears twice (KV and RI). Svalbard and Jan Mayen share an ISO code (SJM), and Gaza and the West Bank share PSE. Each row is classified independently.
- **Blank names.** Ten real territories (Paracel, Spratly, Akrotiri, Clipperton, etc.) have no `official_name_en`. I used the factbook name where possible and flagged them.

**Other notes**

- Every sovereign row is `ai_draft` pending human review. Summaries are in English and Traditional Chinese, and the Chinese summaries use the project terms `國策能力`, `海上交通線` and `供應鏈節點`.
- The 2 seeded states without fuller evidence (Sweden and Finland) and the Taiwan boundary case are the ones I'd check first.
- Several order-orientation calls for ROW states, such as Cuba, Nicaragua, Venezuela, Myanmar and Yemen as revisionist, and Syria as hedging, are judgment calls. Syria's status is especially uncertain after 2024.