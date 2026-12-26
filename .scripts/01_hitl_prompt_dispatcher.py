import platform
import subprocess
from pathlib import Path
import pandas as pd

MASTER_CSV = Path("data/external/country-code-factbook.csv")
SKILL_PATH = Path(".agents/skills/middle-power-classifier/SKILL.md")
DRAFTS_DIR = Path("data/review/drafts")

REQUIRED_COLS = [
    "gec_code",
    "gec_lower",
    "ISO3166-1-Alpha-3",
    "official_name_en",
    "factbook_name",
    "is_independent",
    "power_tier",
    "power_tier_zh",
    "sub_category",
    "agency_mechanism",
    "order_orientation",
    "strategic_summary_en",
    "strategic_summary_zh",
    "review_status",
]

AGENTS = {
    "1": {
        "key": "gemini",
        "name": "Google Gemini / Antigravity (agy)",
        "out_file": DRAFTS_DIR / "classified_gemini.csv",
        "prompt": """Follow the operational codebook in `SKILL.md` or @.agents/skills/middle-power-classifier/SKILL.md to classify every row in `country-code-factbook.csv` [link](https://github.com/hanteng/factbook.json/blob/master/data/external/country-code-factbook.csv) or @.agents/skills/middle-power-classifier/SKILL.md and then export (chat mode) or save (code agent mode) the completed table to `classified_gemini.csv` (chat mode) `data/review/drafts/classified_gemini.csv (code agent mode)`.

Instructions:
1. Read @.agents/skills/middle-power-classifier/SKILL.md and @data/external/country-code-factbook.csv.
2. Do NOT open individual JSON files—judge directly from `official_name_en`, `factbook_name`, `ISO3166-1-Alpha-3`, `gec_code`, `Region Name`, `Sub-region Name`, and `is_independent`.
3. Preserve all existing columns and append: `power_tier`, `power_tier_zh`, `sub_category`, `agency_mechanism`, `order_orientation`, `strategic_summary_en`, `strategic_summary_zh` (Traditional Chinese / 繁體中文 using `國策能力`, `海上交通線`, `供應鏈節點`), and `review_status` (`ai_draft` or `non_sovereign`).
4. Save the full table to `data/review/drafts/classified_gemini.csv` using UTF-8 with BOM (`utf-8-sig`).""",
    },
    "2": {
        "key": "claude",
        "name": "Claude (Claude Chat / Code)",
        "out_file": DRAFTS_DIR / "classified_claude.csv",
        "prompt": """Use your file tools to read `SKILL.md` / `.agents/skills/middle-power-classifier/SKILL.md` and `country-code-factbook.csv` / `data/external/country-code-factbook.csv`.

Classify all rows in `country-code-factbook.csv` directly into `classified_claude.csv` / `data/review/drafts/classified_claude.csv`.

Data Coding (Labeling) Rules:
1. Apply Steps 1–6 and the orthogonal dimensions (`agency_mechanism`, `order_orientation`) from `SKILL.md` using `official_name_en`, `factbook_name`, `ISO3166-1-Alpha-3`, `gec_code`, `Region Name`, `Sub-region Name`, and `is_independent`.
2. Preserve all original columns and append: `power_tier`, `power_tier_zh`, `sub_category`, `agency_mechanism`, `order_orientation`, `strategic_summary_en`, `strategic_summary_zh` (Traditional Chinese / 繁體中文), and `review_status`.
3. Export/Write the completed CSV to `classified_claude.csv` / `data/review/drafts/classified_claude.csv`.""",
    },
    "3": {
        "key": "copilot",
        "name": "Microsoft/GitHub Copilot (Agent / Edits Mode)",
        "out_file": DRAFTS_DIR / "classified_copilot.csv",
        "prompt": """Follow the classification codebook in  `SKILL.md`  [link](https://github.com/hanteng/factbook.json/blob/master/.agents/skills/middle-power-classifier/SKILL.md) to classify every row in  `country-code-factbook.csv` [link](https://github.com/hanteng/factbook.json/blob/master/data/external/country-code-factbook.csv)and save the result directly to `data/review/drafts/classified_copilot.csv`.

Constraints:
- Work strictly from the CSV columns (`gec_code`, `gec_lower`, `ISO3166-1-Alpha-3`, `official_name_en`, `factbook_name`, `Region Name`, `Sub-region Name`, `is_independent`) and `SKILL.md`. Do NOT read JSON files or generate Python scripts.
- Preserve all original columns and append: `power_tier`, `power_tier_zh`, `sub_category`, `agency_mechanism`, `order_orientation`, `strategic_summary_en`, `strategic_summary_zh` (Traditional Chinese), and `review_status`.
- Export the complete data here (suggested filename `classified_copilot.csv`) if Chat Mode or save it to `data/review/drafts/classified_copilot.csv` if Agent / Edits Mode.""",
    },
}

def copy_to_clipboard(text: str) -> bool:
    try:
        system = platform.system()
        if system == "Windows":
            subprocess.run(["clip"], input=text.encode("utf-16le"), check=True)
            return True
        elif system == "Darwin":
            subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
            return True
        else:
            subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode("utf-8"), check=True)
            return True
    except Exception:
        return False

def check_status(expected_rows: int):
    print("\n" + "=" * 72)
    print("HITL MULTI-MODEL CLASSIFICATION STATUS")
    print("=" * 72)
    for idx, info in AGENTS.items():
        path = info["out_file"]
        if not path.exists():
            print(f"[{idx}] {info['name']:<32} -> MISSING ({path.as_posix()})")
            continue
        try:
            df = pd.read_csv(path, dtype=str, keep_default_na=False)
            missing_cols = [c for c in REQUIRED_COLS if c not in df.columns]
            if missing_cols:
                print(f"[{idx}] {info['name']:<32} -> INVALID SCHEMA (missing: {missing_cols})")
            elif len(df) != expected_rows:
                print(f"[{idx}] {info['name']:<32} -> ROW MISMATCH ({len(df)}/{expected_rows} rows)")
            else:
                print(f"[{idx}] {info['name']:<32} -> READY ({len(df)} rows verified)")
        except Exception as e:
            print(f"[{idx}] {info['name']:<32} -> READ ERROR ({e})")
    print("=" * 72)

def main():
    if not MASTER_CSV.exists():
        raise FileNotFoundError(f"Master table not found: {MASTER_CSV}")
    DRAFTS_DIR.mkdir(parents=True, exist_ok=True)
    expected_rows = len(pd.read_csv(MASTER_CSV, dtype=str, keep_default_na=False))

    while True:
        check_status(expected_rows)
        print("Commands: [1] Gemini prompt  [2] Claude prompt  [3] Copilot prompt  [c] Re-check  [q] Quit")
        choice = input("\nSelect option > ").strip().lower()

        if choice in {"q", "quit", "exit"}:
            break
        elif choice in {"c", "check"}:
            continue
        elif choice in AGENTS:
            agent = AGENTS[choice]
            print("\n" + "-" * 72)
            print(f"PROMPT FOR: {agent['name']}")
            print(f"SAVE OUTPUT TO: {agent['out_file'].as_posix()}")
            print("-" * 72)
            print(agent["prompt"])
            print("-" * 72)
            if copy_to_clipboard(agent["prompt"]):
                print("Copied prompt to clipboard! Paste into the agent, let it save the CSV, then press Enter.")
            else:
                print("Copy the prompt above manually, let the agent save the CSV, then press Enter.")
            input("Press Enter to refresh status...")
        else:
            print("Invalid command. Enter 1, 2, 3, c, or q.")

if __name__ == "__main__":
    main()