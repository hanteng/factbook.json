import json
import urllib.request
from pathlib import Path
import pandas as pd

MASTER_CSV = Path("data/external/country-code-factbook.csv")

OUTER_CSV = Path("data/external/country-code-factbook-full-outerjoin.csv")

def write_full_outer_join(master_rows: list[dict]):
    """Generate a full outer join CSV for auditing discrepancies between Factbook and country-codes."""
    df_codes = pd.read_csv(CODES_CSV, dtype=str, keep_default_na=False)
    df_codes = df_codes.apply(lambda col: col.str.replace("\u00a0", "", regex=False).str.strip())

    # Track all ISO3 codes and FIPS codes already matched in the 262 Factbook rows
    matched_iso3 = {r["ISO3166-1-Alpha-3"] for r in master_rows if r.get("ISO3166-1-Alpha-3")}

    outer_rows = []
    for r in master_rows:
        row_copy = dict(r)
        if row_copy["match_status"] == "unmatched":
            row_copy["match_status"] = "factbook_only"
        outer_rows.append(row_copy)

    for _, row in df_codes.iterrows():
        iso3 = row.get("ISO3166-1-Alpha-3", "")
        if iso3 not in matched_iso3:
            fips = row.get("FIPS", "")
            outer_rows.append({
                "gec_code": fips,
                "gec_lower": fips.lower(),
                "factbook_region": "",
                "rel_path": "",
                "factbook_name": "",
                "match_status": "iso_only",
                **{col: row.get(col, "") for col in KEEP_COLS},
            })

    df_outer = pd.DataFrame(outer_rows)
    df_outer.to_csv(OUTER_CSV, index=False, encoding="utf-8-sig")
    print(f"Full outer join audit table -> {OUTER_CSV} ({df_outer.shape[0]}x{df_outer.shape[1]})")
    print("Breakdown:", df_outer["match_status"].value_counts().to_dict())


def extract_factbook_name(data: dict, fallback: str) -> str:
    """Safely extract the conventional short name from a Factbook JSON object."""
    gov = data.get("Government", {})
    cname = gov.get("Country name", {})
    for key in ("conventional short form", "conventional long form", "local short form"):
        val = cname.get(key, {})
        if isinstance(val, dict) and val.get("text"):
            return val["text"].strip()
    return fallback


REPO_ROOT = Path(".")
HARMONIZED_DIR = Path("data/harmonized")
CODES_CSV = Path("data/external/country-codes.csv")
OVERRIDES_CSV = Path("data/external/gec_overrides.csv")

CODES_URL = "https://githubusercontent.com"

# Folders in your fork that are NOT Factbook region directories
EXCLUDED_DIRS = {"data", "scripts", ".git", ".github", ".agents", "__pycache__", ".venv", "venv"}

KEEP_COLS = [
    "ISO3166-1-Alpha-2",
    "ISO3166-1-Alpha-3",
    "ISO3166-1-numeric",
    "M49",
    "official_name_en",
    "CLDR display name",
    "Region Name",
    "Sub-region Name",
    "Intermediate Region Name",
    "is_independent",
    "wikidata_id",
]

def ensure_country_codes(force_refresh: bool = False):
    """Download country-codes.csv automatically if missing or when refreshing."""
    if not CODES_CSV.exists() or force_refresh:
        CODES_CSV.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {CODES_URL} -> {CODES_CSV}...")
        urllib.request.urlretrieve(CODES_URL, CODES_CSV)

def build_fips_lookup() -> dict[str, dict]:
    ensure_country_codes()
    df = pd.read_csv(CODES_CSV, dtype=str, keep_default_na=False)
    df = df.apply(lambda col: col.str.replace("\u00a0", "", regex=False).str.strip())

    lookup = {}
    for _, row in df.iterrows():
        fips_raw = row.get("FIPS", "")
        if not fips_raw:
            continue
        record = {col: row[col] for col in KEEP_COLS if col in row}
        for code in [c.strip().upper() for c in fips_raw.split(",") if c.strip()]:
            lookup[code] = record

    if OVERRIDES_CSV.exists():
        ov = pd.read_csv(OVERRIDES_CSV, dtype=str, keep_default_na=False)
        for _, row in ov.iterrows():
            lookup[row["gec_code"].strip().upper()] = {
                col: row.get(col, "") for col in KEEP_COLS
            }
    return lookup

def find_factbook_jsons() -> list[Path]:
    """Find all country JSON files inside root region directories of the fork."""
    files = []
    for item in sorted(REPO_ROOT.iterdir()):
        if item.is_dir() and item.name not in EXCLUDED_DIRS and not item.name.startswith("."):
            files.extend(sorted(item.rglob("*.json")))
    return files

def harmonize_all():
    lookup = build_fips_lookup()
    raw_files = find_factbook_jsons()

    if not raw_files:
        raise RuntimeError("No Factbook region JSON files found. Run this script from the repository root.")

    master_rows = []
    unmatched = []

    for raw_path in raw_files:
        gec = raw_path.stem.upper()
        data = json.loads(raw_path.read_text(encoding="utf-8"))
        fb_name = extract_factbook_name(data, raw_path.stem)

        identifiers = lookup.get(gec, {})
        match_status = "matched" if identifiers else "unmatched"
        if not identifiers:
            unmatched.append(raw_path.as_posix())

        data["Identifiers"] = {
            "gec_code": gec,
            "factbook_region": raw_path.parent.name,
            "factbook_name": fb_name,
            "match_status": match_status,
            **identifiers,
        }

        # 1. Write individual harmonized JSON
        out_path = HARMONIZED_DIR / raw_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

        # 2. Collect row for the master CSV table
        master_rows.append({
            "gec_code": gec,
            "gec_lower": raw_path.stem.lower(),
            "factbook_region": raw_path.parent.name,
            "rel_path": raw_path.as_posix(),
            "factbook_name": fb_name,
            "match_status": match_status,
            **{col: identifiers.get(col, "") for col in KEEP_COLS},
        })

    # Write master crosswalk CSV (utf-8-sig opens cleanly in Excel & Positron)
    MASTER_CSV.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(master_rows).to_csv(MASTER_CSV, index=False, encoding="utf-8-sig")

    print(f"Processed {len(raw_files)} files -> {HARMONIZED_DIR}/")
    print(f"Master table written -> {MASTER_CSV} ({len(master_rows)} rows)")
    print(f"Unmatched GEC codes ({len(unmatched)}): {unmatched}")

    write_full_outer_join(master_rows)
    
if __name__ == "__main__":
    harmonize_all()
    
