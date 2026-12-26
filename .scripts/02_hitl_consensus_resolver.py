from pathlib import Path
import pandas as pd

MASTER_CSV = Path("data/external/country-code-factbook.csv")
DRAFTS_DIR = Path("data/review/drafts")
FINAL_CSV = Path("data/review/middle_power_final.csv")

COMPARE_COLS = ["power_tier", "agency_mechanism", "order_orientation"]

TIER_ZH_MAP = {
    "SP": "超級強權",
    "MP1_MAJOR": "中「上」強權",
    "MP2_PRINCIPAL": "中「地」強權",
    "MP3_CRITICAL": "中「關」強權",
    "ROW_SOVEREIGN": "一般主權國家",
    "TERRITORY": "非獨立領土",
    "AGGREGATE": "聚合體",
}

def load_drafts() -> dict[str, pd.DataFrame]:
    files = sorted(DRAFTS_DIR.glob("classified_*.csv"))
    if len(files) < 2:
        raise RuntimeError(f"Need at least 2 draft CSVs in {DRAFTS_DIR}/ to compare (found {len(files)}).")
    if len(files) > 3:
        files = files[:3]

    drafts = {}
    for f in files:
        model_name = f.stem.replace("classified_", "")
        df = pd.read_csv(f, dtype=str, keep_default_na=False)
        df["gec_lower"] = df["gec_lower"].str.strip().str.lower()
        drafts[model_name] = df.set_index("gec_lower")
    return drafts

def build_comparison_records(master: pd.DataFrame, drafts: dict[str, pd.DataFrame]) -> list[dict]:
    # Resume from existing final CSV if present
    existing_resolved = {}
    if FINAL_CSV.exists():
        prev = pd.read_csv(FINAL_CSV, dtype=str, keep_default_na=False)
        for _, r in prev.iterrows():
            if r.get("resolution_status") in {"unanimous", "human_resolved"}:
                existing_resolved[r["gec_lower"].strip().lower()] = r.to_dict()

    models = list(drafts.keys())
    records = []

    for _, mrow in master.iterrows():
        gec = mrow["gec_lower"].strip().lower()
        base = mrow.to_dict()

        model_preds = {}
        for m in models:
            if gec in drafts[m].index:
                model_preds[m] = drafts[m].loc[gec].to_dict()
            else:
                model_preds[m] = {c: "MISSING" for c in COMPARE_COLS}

        # Check unanimity across core classification columns
        tuples = {
            tuple(model_preds[m].get(c, "").strip() for c in COMPARE_COLS)
            for m in models
        }
        is_unanimous = len(tuples) == 1 and "MISSING" not in list(tuples)[0]

        if gec in existing_resolved:
            resolved = existing_resolved[gec]
            status = resolved["resolution_status"]
        elif is_unanimous:
            first = model_preds[models[0]]
            resolved = {
                **base,
                "power_tier": first.get("power_tier", ""),
                "power_tier_zh": first.get("power_tier_zh") or TIER_ZH_MAP.get(first.get("power_tier", ""), ""),
                "sub_category": first.get("sub_category", ""),
                "agency_mechanism": first.get("agency_mechanism", ""),
                "order_orientation": first.get("order_orientation", ""),
                "strategic_summary_en": first.get("strategic_summary_en", ""),
                "strategic_summary_zh": first.get("strategic_summary_zh", ""),
                "chosen_source": "unanimous",
                "resolution_status": "unanimous",
                "reviewer_notes": "",
            }
            status = "unanimous"
        else:
            resolved = {
                **base,
                "power_tier": "",
                "power_tier_zh": "",
                "sub_category": "",
                "agency_mechanism": "",
                "order_orientation": "",
                "strategic_summary_en": "",
                "strategic_summary_zh": "",
                "chosen_source": "",
                "resolution_status": "pending_conflict",
                "reviewer_notes": "",
            }
            status = "pending_conflict"

        records.append({
            "gec_lower": gec,
            "meta": base,
            "preds": model_preds,
            "is_unanimous": is_unanimous,
            "status": status,
            "resolved": resolved,
        })
    return records

def print_table(records: list[dict], models: list[str], mode: str):
    if mode == "diff":
        subset = [r for r in records if not r["is_unanimous"]]
        title = f"ALL INCONSISTENT ENTRIES ({len(subset)})"
    elif mode == "rem":
        subset = [r for r in records if r["status"] == "pending_conflict"]
        title = f"REMAINING UNRESOLVED CONFLICTS ({len(subset)})"
    else:
        subset = records
        title = f"ALL ENTRIES ({len(subset)})"

    print("\n" + "=" * 96)
    print(title)
    print("=" * 96)
    header = f"{'GEC':<4} {'ISO3':<4} {'Country':<22} {'Status':<16} " + " | ".join(f"{m.upper():<20}" for m in models)
    print(header)
    print("-" * 96)
    for r in subset:
        m = r["meta"]
        name = (m.get("official_name_en") or m.get("factbook_name") or "")[:21]
        pred_strs = []
        for mod in models:
            p = r["preds"][mod]
            pred_strs.append(f"{p.get('power_tier','?')}/{p.get('agency_mechanism','?')[:6]}")
        print(f"{m.get('gec_code',''):<4} {m.get('ISO3166-1-Alpha-3',''):<4} {name:<22} {r['status']:<16} " + " | ".join(f"{s:<20}" for s in pred_strs))
    print("=" * 96)

def resolve_one_by_one(records: list[dict], models: list[str]):
    pending = [r for r in records if r["status"] == "pending_conflict"]
    if not pending:
        print("\nAll conflicts have been resolved! Run `save` to export the final CSV.")
        return

    for idx, r in enumerate(pending, 1):
        m = r["meta"]
        print("\n" + "#" * 80)
        print(f"CONFLICT [{idx}/{len(pending)}]: {m.get('official_name_en') or m.get('factbook_name')} ({m.get('ISO3166-1-Alpha-3')} / {m.get('gec_code')})")
        print(f"Region: {m.get('Region Name')} -> {m.get('Sub-region Name')} | Independent: {m.get('is_independent')}")
        print("#" * 80)

        for i, mod in enumerate(models, 1):
            p = r["preds"][mod]
            print(f"\n  [{i}] MODEL: {mod.upper()}")
            print(f"      Tier / Sub   : {p.get('power_tier')} ({p.get('power_tier_zh')}) | {p.get('sub_category')}")
            print(f"      Agency/Order : {p.get('agency_mechanism')} | {p.get('order_orientation')}")
            print(f"      Summary (EN) : {p.get('strategic_summary_en')}")
            print(f"      Summary (ZH) : {p.get('strategic_summary_zh')}")

        print("\nOptions: " + "  ".join(f"[{i}] Accept {mod}" for i, mod in enumerate(models, 1)) + "  [e] Manual Edit  [s] Skip  [q] Back to menu")
        ans = input("Your decision > ").strip().lower()

        if ans in {"q", "quit"}:
            break
        elif ans in {"s", "skip"}:
            continue
        elif ans.isdigit() and 1 <= int(ans) <= len(models):
            chosen_mod = models[int(ans) - 1]
            p = r["preds"][chosen_mod]
            note = input("Optional reviewer note (Enter to skip) > ").strip()
            r["resolved"].update({
                "power_tier": p.get("power_tier", ""),
                "power_tier_zh": p.get("power_tier_zh") or TIER_ZH_MAP.get(p.get("power_tier", ""), ""),
                "sub_category": p.get("sub_category", ""),
                "agency_mechanism": p.get("agency_mechanism", ""),
                "order_orientation": p.get("order_orientation", ""),
                "strategic_summary_en": p.get("strategic_summary_en", ""),
                "strategic_summary_zh": p.get("strategic_summary_zh", ""),
                "chosen_source": chosen_mod,
                "resolution_status": "human_resolved",
                "reviewer_notes": note,
            })
            r["status"] = "human_resolved"
            print(f"Resolved using {chosen_mod.upper()}.")
        elif ans in {"e", "edit"}:
            print("Valid power_tier:", list(TIER_ZH_MAP.keys()))
            tier = input("power_tier > ").strip()
            sub = input("sub_category > ").strip()
            agency = input("agency_mechanism (Autonomous_Broker / Chokepoint_Gatekeeper / Frontline_Flashpoint / Passive_Domicile / Regional_Standard / Non_Applicable) > ").strip()
            order = input("order_orientation (Status_Quo_Core / Hedging_Bridge / Revisionist_Contester / Non_Applicable) > ").strip()
            sum_en = input("strategic_summary_en (or press Enter to copy model 1) > ").strip() or r["preds"][models[0]].get("strategic_summary_en", "")
            sum_zh = input("strategic_summary_zh (or press Enter to copy model 1) > ").strip() or r["preds"][models[0]].get("strategic_summary_zh", "")
            note = input("reviewer_notes > ").strip()

            r["resolved"].update({
                "power_tier": tier,
                "power_tier_zh": TIER_ZH_MAP.get(tier, ""),
                "sub_category": sub,
                "agency_mechanism": agency,
                "order_orientation": order,
                "strategic_summary_en": sum_en,
                "strategic_summary_zh": sum_zh,
                "chosen_source": "human_override",
                "resolution_status": "human_resolved",
                "reviewer_notes": note,
            })
            r["status"] = "human_resolved"
            print("Saved manual override.")
        else:
            print("Unrecognized input; skipping entry.")

def save_final(records: list[dict], models: list[str]):
    FINAL_CSV.parent.mkdir(parents=True, exist_ok=True)
    out_rows = []
    for r in records:
        row = dict(r["resolved"])
        # Also include side-by-side audit columns from each model for full provenance
        for mod in models:
            p = r["preds"][mod]
            row[f"{mod}_tier"] = p.get("power_tier", "")
            row[f"{mod}_agency"] = p.get("agency_mechanism", "")
            row[f"{mod}_order"] = p.get("order_orientation", "")
        out_rows.append(row)

    df_out = pd.DataFrame(out_rows)
    df_out.to_csv(FINAL_CSV, index=False, encoding="utf-8-sig")
    pending_count = sum(1 for r in records if r["status"] == "pending_conflict")
    print(f"\nSaved {len(df_out)} rows -> {FINAL_CSV} (Remaining unresolved conflicts: {pending_count})")

def main():
    master = pd.read_csv(MASTER_CSV, dtype=str, keep_default_na=False)
    drafts = load_drafts()
    models = list(drafts.keys())
    records = build_comparison_records(master, drafts)

    print(f"\nLoaded {len(models)} model drafts: {', '.join(m.upper() for m in models)}")

    while True:
        unanimous_n = sum(1 for r in records if r["status"] == "unanimous")
        resolved_n = sum(1 for r in records if r["status"] == "human_resolved")
        pending_n = sum(1 for r in records if r["status"] == "pending_conflict")

        print(f"\nSummary: {unanimous_n} Unanimous | {resolved_n} Human-Resolved | {pending_n} Remaining Conflicts")
        print("Commands: [all] Show all  [diff] Show all inconsistent  [next] Resolve one-by-one  [rem] Show remaining  [save] Save CSV  [q] Quit")
        cmd = input("\nCommand > ").strip().lower()

        if cmd == "all":
            print_table(records, models, "all")
        elif cmd == "diff":
            print_table(records, models, "diff")
        elif cmd == "rem":
            print_table(records, models, "rem")
        elif cmd in {"next", "resolve"}:
            resolve_one_by_one(records, models)
        elif cmd == "save":
            save_final(records, models)
        elif cmd in {"q", "quit", "exit"}:
            save_final(records, models)
            break
        else:
            print("Unknown command. Use: all, diff, next, rem, save, or q.")


if __name__ == "__main__":
    main()
