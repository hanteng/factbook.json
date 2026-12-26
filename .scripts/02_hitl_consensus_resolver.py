#!/usr/bin/env python3
"""Consensus-first, boundary-aware human-in-the-loop CSV resolver."""
from collections import Counter
from pathlib import Path
import pandas as pd

MASTER_CSV = Path('data/external/country-code-factbook.csv')
DRAFTS_DIR = Path('data/review/drafts')
FINAL_CSV = Path('data/review/middle_power_final.csv')
COMPARE_COLS = ('power_tier', 'agency_mechanism', 'order_orientation')
FIELDS = ('power_tier', 'power_tier_zh', 'sub_category', 'agency_mechanism',
          'order_orientation', 'strategic_summary_en', 'strategic_summary_zh')
TIER_ZH_MAP = {'SP': '超級強權', 'MP1_MAJOR': '中「上」強權',
               'MP2_PRINCIPAL': '中「地」強權', 'MP3_CRITICAL': '中「關」強權',
               'ROW_SOVEREIGN': '一般主權國家', 'TERRITORY': '非獨立領土',
               'AGGREGATE': '聚合體'}
AGENCIES = {'Autonomous_Broker', 'Chokepoint_Gatekeeper', 'Frontline_Flashpoint',
            'Passive_Domicile', 'Regional_Standard', 'Non_Applicable'}
ORDERS = {'Status_Quo_Core', 'Hedging_Bridge', 'Revisionist_Contester', 'Non_Applicable'}


def norm(value):
    return str(value if value is not None else '').strip()


def load_drafts():
    files = sorted(DRAFTS_DIR.glob('classified_*.csv'))
    if not 2 <= len(files) <= 3:
        raise RuntimeError(f'Expected 2 or 3 classified_*.csv drafts; found {len(files)}: {files}')
    drafts = {}
    for f in files:
        df = pd.read_csv(f, dtype=str, keep_default_na=False)
        required = {'gec_lower', *COMPARE_COLS}
        if not required.issubset(df.columns):
            raise ValueError(f'{f}: missing {sorted(required - set(df.columns))}')
        df['gec_lower'] = df['gec_lower'].map(lambda x: norm(x).lower())
        if df['gec_lower'].duplicated().any():
            raise ValueError(f'{f}: duplicate gec_lower keys')
        drafts[f.stem.removeprefix('classified_')] = df.set_index('gec_lower')
    return drafts


def assess(preds, models):
    vals = {c: [norm(preds[m].get(c, '')) for m in models] for c in COMPARE_COLS}
    if any(v in ('', 'MISSING') for vs in vals.values() for v in vs):
        return 'incomplete'
    if any(v not in TIER_ZH_MAP for v in vals['power_tier']):
        return 'incomplete'
    if any(v not in AGENCIES for v in vals['agency_mechanism']):
        return 'incomplete'
    if any(v not in ORDERS for v in vals['order_orientation']):
        return 'incomplete'
    if all(len(set(vs)) == 1 for vs in vals.values()):
        return 'unanimous'
    if len(set(vals['power_tier'])) == 1:
        return 'rough_consensus'
    if Counter(vals['power_tier']).most_common(1)[0][1] >= 2:
        return 'majority_consensus'
    return 'no_consensus'


def disagreement(preds, models):
    return [c for c in COMPARE_COLS
            if len({norm(preds[m].get(c, '')) for m in models}) > 1]


def validate(row):
    errors = []
    tier = norm(row.get('power_tier'))
    agency = norm(row.get('agency_mechanism'))
    order = norm(row.get('order_orientation'))
    if tier not in TIER_ZH_MAP:
        errors.append('invalid power_tier')
    if agency not in AGENCIES:
        errors.append('invalid agency_mechanism')
    if order not in ORDERS:
        errors.append('invalid order_orientation')
    if tier in ('TERRITORY', 'AGGREGATE') and (agency != 'Non_Applicable' or order != 'Non_Applicable'):
        errors.append('non-sovereign entry requires Non_Applicable agency and orientation')
    if tier in TIER_ZH_MAP and norm(row.get('power_tier_zh')) != TIER_ZH_MAP[tier]:
        errors.append('power_tier_zh does not match power_tier')
    return errors


def build_records(master, drafts):
    models = list(drafts)
    previous = {}
    if FINAL_CSV.exists():
        df = pd.read_csv(FINAL_CSV, dtype=str, keep_default_na=False)
        if {'gec_lower', 'resolution_status'}.issubset(df.columns):
            previous = {norm(r['gec_lower']).lower(): r.to_dict() for _, r in df.iterrows()
                        if r['resolution_status'] in ('human_resolved', 'deferred')}
    records = []
    for _, row in master.iterrows():
        base = row.to_dict()
        key = norm(base['gec_lower']).lower()
        preds = {m: drafts[m].loc[key].to_dict() if key in drafts[m].index
                 else {c: 'MISSING' for c in COMPARE_COLS} for m in models}
        level = assess(preds, models)
        first = preds[models[0]]
        resolved = dict(base)
        resolved.update({f: '' for f in FIELDS})
        resolved.update(chosen_source='', reviewer_notes='', consensus_level=level,
                        resolution_status='pending_review')
        if level == 'unanimous':
            resolved.update({f: first.get(f, '') for f in FIELDS})
            resolved['power_tier_zh'] = TIER_ZH_MAP[resolved['power_tier']]
            resolved.update(chosen_source=models[0], resolution_status='auto_accepted')
        if key in previous:
            old = previous[key]
            for f in (*FIELDS, 'chosen_source', 'reviewer_notes', 'resolution_status'):
                resolved[f] = old.get(f, resolved[f])
            if resolved['power_tier'] in TIER_ZH_MAP:
                resolved['power_tier_zh'] = TIER_ZH_MAP[resolved['power_tier']]
        records.append({'key': key, 'meta': base, 'preds': preds, 'level': level,
                        'resolved': resolved})
    return records


def show_one(r, models):
    meta = r['meta']
    print(f"\n{meta.get('gec_code', '')} | {meta.get('ISO3166-1-Alpha-3', '')} | "
          f"{meta.get('official_name_en') or meta.get('factbook_name')} | "
          f"{r['level']} | {r['resolved']['resolution_status']}")
    print('Different dimensions:', ', '.join(disagreement(r['preds'], models)) or '(none)')
    for i, m in enumerate(models, 1):
        p = r['preds'][m]
        print(f" [{i}] {m.upper()}: " + ' | '.join(f'{c}={p.get(c, "")}' for c in COMPARE_COLS))
        print(f"     sub_category={p.get('sub_category', '')}")
        print(f"     EN: {p.get('strategic_summary_en', '')}")
        print(f"     ZH: {p.get('strategic_summary_zh', '')}")


def show_table(records, models, mode):
    if mode == 'all':
        subset = records
    elif mode == 'diff':
        subset = [r for r in records if r['level'] != 'unanimous']
    elif mode == 'rem':
        subset = [r for r in records if r['resolved']['resolution_status'] == 'pending_review']
    elif mode == 'rough':
        subset = [r for r in records if r['level'] == 'rough_consensus']
    else:
        subset = [r for r in records if r['level'] in ('majority_consensus', 'no_consensus', 'incomplete')]
    print(f'\n{mode.upper()} ({len(subset)})')
    for r in subset:
        m = r['meta']
        vals = ' | '.join(f"{mod}:" + '/'.join(norm(r['preds'][mod].get(c, '')) for c in COMPARE_COLS)
                          for mod in models)
        print(f"{m.get('gec_code', ''):<5} {(m.get('official_name_en') or m.get('factbook_name') or '')[:23]:<23} "
              f"{r['level']:<20} {r['resolved']['resolution_status']:<16} {vals}")


def apply_choice(r, source, fields, note):
    proposed = dict(r['resolved'])
    proposed.update(fields)
    proposed['power_tier_zh'] = TIER_ZH_MAP.get(proposed.get('power_tier', ''), '')
    errors = validate(proposed)
    if errors:
        print('Cannot resolve:', '; '.join(errors))
        return False
    proposed.update(chosen_source=source, reviewer_notes=note,
                    resolution_status='human_resolved')
    r['resolved'] = proposed
    return True


def review(records, models, stage):
    if stage == 'a':
        queue = [r for r in records if r['level'] == 'rough_consensus']
    else:
        queue = [r for r in records if r['level'] in ('majority_consensus', 'no_consensus', 'incomplete')]
    queue = [r for r in queue if r['resolved']['resolution_status'] == 'pending_review']
    for i, r in enumerate(queue, 1):
        print(f'\nSTAGE {stage.upper()} [{i}/{len(queue)}]')
        show_one(r, models)
        if stage == 'a':
            print('Tier is shared. Resolve interpretations without silently treating them as agreed.')
        print('Options: [1-3] adopt model | [e] manual edit | [d] defer | [s] skip | [q] menu')
        ans = input('Decision > ').strip().lower()
        if ans in ('q', 'quit'):
            return
        if ans in ('s', 'skip', ''):
            continue
        if ans in ('d', 'defer'):
            r['resolved']['resolution_status'] = 'deferred'
            r['resolved']['reviewer_notes'] = input('Reason for deferral > ').strip()
            continue
        if ans.isdigit() and 1 <= int(ans) <= len(models):
            model = models[int(ans) - 1]
            fields = {f: r['preds'][model].get(f, '') for f in FIELDS}
            note = input('Reviewer note (optional) > ').strip()
            if apply_choice(r, model, fields, note):
                print('Human resolution recorded; original model differences retained.')
        elif ans in ('e', 'edit'):
            proposed = {}
            for field in FIELDS:
                default = r['preds'][models[0]].get(field, '')
                if field == 'power_tier_zh':
                    continue
                value = input(f'{field} [{default}] > ').strip()
                proposed[field] = value if value else default
            note = input('Reviewer note > ').strip()
            if apply_choice(r, 'human_override', proposed, note):
                print('Manual resolution recorded.')
        else:
            print('Unrecognized option; skipped.')


def save(records, models):
    FINAL_CSV.parent.mkdir(parents=True, exist_ok=True)
    output = []
    for r in records:
        row = dict(r['resolved'])
        row['consensus_level'] = r['level']
        row['disagreement_fields'] = '|'.join(disagreement(r['preds'], models))
        row['validation_issues'] = '|'.join(validate(row)) if row['resolution_status'] in ('human_resolved', 'auto_accepted') else ''
        for mod in models:
            for col in (*COMPARE_COLS, 'sub_category'):
                row[f'{mod}_{col}'] = r['preds'][mod].get(col, '')
        output.append(row)
    pd.DataFrame(output).to_csv(FINAL_CSV, index=False, encoding='utf-8-sig')
    pending = sum(r['resolved']['resolution_status'] == 'pending_review' for r in records)
    print(f'Saved {len(output)} rows to {FINAL_CSV} ({pending} pending).')


def main():
    master = pd.read_csv(MASTER_CSV, dtype=str, keep_default_na=False)
    if 'gec_lower' not in master:
        raise ValueError('Master CSV lacks gec_lower')
    drafts = load_drafts()
    models = list(drafts)
    records = build_records(master, drafts)
    print('Loaded:', ', '.join(models))
    while True:
        print('\nConsensus:', dict(Counter(r['level'] for r in records)))
        print('Resolution:', dict(Counter(r['resolved']['resolution_status'] for r in records)))
        print('[a] Stage A rough consensus  [b] Stage B structural conflicts  [rough] [struct] [diff] [rem] [all] [save] [q]')
        cmd = input('Command > ').strip().lower()
        if cmd in ('a', 'b'):
            review(records, models, cmd)
        elif cmd in ('rough', 'struct', 'diff', 'rem', 'all'):
            show_table(records, models, cmd)
        elif cmd == 'save':
            save(records, models)
        elif cmd in ('q', 'quit', 'exit'):
            save(records, models)
            break
        else:
            print('Unknown command.')


if __name__ == '__main__':
    main()
