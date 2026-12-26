# Working Outcome Milestones

## 262 rows all verified for each exported coding/labellijng

```
========================================================================
[1] Google Gemini / Antigravity (agy) -> READY (262 rows verified)
[2] Claude (Claude Code / Desktop)   -> READY (262 rows verified)
[3] GitHub Copilot (Agent / Edits Mode) -> READY (262 rows verified)
========================================================================
Commands: [1] Gemini prompt  [2] Claude prompt  [3] Copilot prompt  [c] Re-check  [q] Quit

Select option > 
```


# Working

Here are two interactive Python CLI scripts for Positron that manage your Human-in-the-Loop (HITL) multi-model workflow—the first dispatches tailored prompts and verifies saved CSV drafts from Gemini, Claude, and Copilot, and the second compares 2–3 drafts side-by-side so you can interactively inspect and resolve every disagreement.

### Script 1

#### Interactive Prompt Dispatcher & File Verifier (.scripts/01_hitl_prompt_dispatcher.py)

- Run python .scripts/01_hitl_prompt_dispatcher.py in Positron's terminal. It creates data/review/drafts/, copies the chosen agent's prompt straight to your clipboard, and validates each saved CSV's row count and required columns.


### Script 2
#### Interactive Multi-Model Consensus & Conflict Resolver (.scripts/02_hitl_consensus_resolver.py)

- Once at least 2 (and up to 3) model CSVs are saved in data/review/drafts/, run python .scripts/02_hitl_consensus_resolver.py.
  - It compares power_tier, agency_mechanism, and order_orientation across all loaded models, auto-approves unanimous rows, and gives you interactive commands (all, diff, next, rem, save) to inspect and resolve disagreements one by one:

---
## Summary How to Run in Positron

Note. To be done: A **GitHub Action update** so `index.qmd` renders directly from `data/review/middle_power_final.csv`

1. Run **classify** `python .scripts/01_hitl_prompt_dispatcher.py` to copy prompts for **Gemini**, **Claude**, and **Copilot** and verify that `classified_gemini.csv`, `classified_claude.csv`, and `classified_copilot.csv` are saved into `data/review/drafts/`.
2. Run **resolve** `python .scripts/02_hitl_consensus_resolver.py` to compare the drafts:
   * Type `diff` to view every country where the models disagreed.
   * Type `next` to step through disagreements one by one and pick `[1]`, `[2]`, `[3]`, or `[e]` (manual edit).
   * Type `rem` at any time to check remaining conflicts, and `save` to export `data/review/middle_power_final.csv` (which preserves your progress if you quit and resume later).
3. Run **merge** `scripts/03_merge_final_to_json.py`

(add description...)

(add code block)


Here is the complete Step 3 (scripts/03_merge_final_to_json.py) script along with the finished run guide and updated Quarto / GitHub Actions setup so your entire pipeline connects end-to-end.

1. Final Merge Script (scripts/03_merge_final_to_json.py)

Save this file as scripts/03_merge_final_to_json.py. It reads your resolved data/review/middle_power_final.csv, matches each row to its base JSON in data/harmonized/, appends the structured "Middle Power Profile" block (including full multi-model provenance), and writes the final enriched JSONs into data/enriched/:
python
import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

FINAL_CSV = Path("data/review/middle_power_final.csv")
HARMONIZED_DIR = Path("data/harmonized")
ENRICHED_DIR = Path("data/enriched")

def merge_final_to_json():
    if not FINAL_CSV.exists():
        raise FileNotFoundError(f"Resolved CSV not found: {FINAL_CSV}. Run 02_hitl_consensus_resolver.py first.")

    df = pd.read_csv(FINAL_CSV, dtype=str, keep_default_na=False)
    merged_count = 0
    pending_count = 0

    for _, row in df.iterrows():
        rel_path = row["rel_path"].replace("\\", "/").strip()
        if not rel_path:
            continue

        harm_path = HARMONIZED_DIR / rel_path
        if not harm_path.exists():
            print(f"Warning: Missing base JSON {harm_path}")
            continue

        data = json.loads(harm_path.read_text(encoding="utf-8"))

        status = row.get("resolution_status", "pending_conflict")
        if status == "pending_conflict":
            pending_count += 1

        # Collect side-by-side model votes for audit provenance
        model_votes = {}
        for col in df.columns:
            if col.endswith("_tier"):
                model_name = col[:-5]
                model_votes[model_name] = {
                    "power_tier": row.get(f"{model_name}_tier", ""),
                    "agency_mechanism": row.get(f"{model_name}_agency", ""),
                    "order_orientation": row.get(f"{model_name}_order", ""),
                }

        data["Middle Power Profile"] = {
            "codebook_version": "1.2.0",
            "last_synced_utc": datetime.now(timezone.utc).isoformat(),
            "resolution_status": status,
            "chosen_source": row.get("chosen_source", ""),
            "metrics": {
                "power_tier": row.get("power_tier", ""),
                "power_tier_zh": row.get("power_tier_zh", ""),
                "sub_category": row.get("sub_category", ""),
                "agency_mechanism": row.get("agency_mechanism", ""),
                "order_orientation": row.get("order_orientation", ""),
                "strategic_summary_en": row.get("strategic_summary_en", ""),
                "strategic_summary_zh": row.get("strategic_summary_zh", ""),
                "reviewer_notes": row.get("reviewer_notes", ""),
            },
            "model_provenance": model_votes,
        }

        out_path = ENRICHED_DIR / rel_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        merged_count += 1

    print(f"Merged {merged_count} resolved rows -> {ENRICHED_DIR}/")
    if pending_count:
        print(f"Note: {pending_count} rows still had 'pending_conflict' status.")

if __name__ == "__main__":
    merge_final_to_json()
Use code with caution.

2. Complete End-to-End Run Guide in Positron

1. Harmonize (00_harmonize_codes.py)
Run python scripts/00_harmonize_codes.py to join root Factbook JSONs with datasets/country-codes, writing data/harmonized/**/*.json and the master table data/external/country-code-factbook.csv.
2. Classify (01_hitl_prompt_dispatcher.py)
Run python scripts/01_hitl_prompt_dispatcher.py to copy prompts for Gemini, Claude, and Copilot, paste them into each AI tool, and verify that classified_gemini.csv, classified_claude.csv, and classified_copilot.csv are saved in data/review/drafts/.
3. Resolve (02_hitl_consensus_resolver.py)
Run python scripts/02_hitl_consensus_resolver.py to compare the 2–3 model drafts:
	• Type diff to view every country where the models disagreed.
	• Type next to step through disagreements one by one and pick [1], [2], [3], or [e] (manual edit).
	• Type rem at any time to check remaining conflicts, and save to export data/review/middle_power_final.csv (which preserves your progress if you quit and resume later).
4. Merge (03_merge_final_to_json.py)
Run python scripts/03_merge_final_to_json.py to inject the resolved classifications, bilingual summaries, and multi-model audit logs from data/review/middle_power_final.csv back into data/enriched/**/*.json so both the flat CSV and individual country JSON files stay synchronized.
5. Preview & Publish (quarto preview / GitHub Pages)
Run quarto preview in Positron to inspect the updated table and JSON records locally, then commit and push to main to trigger GitHub Pages deployment.

3. Quarto Explorer & GitHub Actions Update (index.qmd & deploy-pages.yml)


Update index.qmd to Read data/review/middle_power_final.csv

Replace the data-loading block at the top of index.qmd so your web explorer displays your resolved middle_power_final.csv (falling back automatically to country-code-factbook.csv if middle_power_final.csv does not exist yet):
javascript
//| echo: false
dataset = {
  try {
    const rows = await d3.csv("data/review/middle_power_final.csv");
    if (rows && rows.length > 0) return rows;
  } catch (e) {}
  const base = await d3.csv("data/external/country-code-factbook.csv");
  return base.map(m => ({
    ...m,
    power_tier: "Pending",
    agency_mechanism: "-",
    order_orientation: "-",
    resolution_status: "unclassified"
  }));
}
Use code with caution.
(Update joined in your Inputs.search(dataset, ...) and Inputs.table(...) cells to reference dataset, and include "power_tier", "agency_mechanism", "order_orientation", and "resolution_status" in the table columns array.)

Update .github/workflows/deploy-pages.yml

Add workflow_run or path triggers so GitHub Pages automatically rebuilds whenever you push updated data/review/middle_power_final.csv or data/enriched/** files to main:
yaml
name: Publish Quarto Explorer to GitHub Pages

on:
  push:
    branches: [main]
    paths:
      - "index.qmd"
      - "_quarto.yml"
      - "data/review/middle_power_final.csv"
      - "data/external/country-code-factbook.csv"
      - "data/enriched/**"
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  build-deploy:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Quarto
        uses: quarto-dev/quarto-actions/setup@v2

      - name: Render Quarto Site
        run: quarto render

      - name: Upload artifact
        uses: actions/upload-pages-artifact@v3
        with:
          path: _site

      - name: Deploy to GitHub Pages
        uses: actions/deploy-pages@v4
Use code with caution.
Once you run a test pass through Steps 1–4 in Positron, let me know if you encounter any traceback or formatting quirks in the CLI prompts or Quarto preview so we can fine-tune them right away.
