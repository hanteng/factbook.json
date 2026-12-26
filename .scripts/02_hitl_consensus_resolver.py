#!/usr/bin/env python3
"""Script 02: consensus-first human review with per-decision atomic autosave."""
from pathlib import Path
from collections import Counter
import os
import tempfile
import pandas as pd

MASTER_CSV = Path('data/external/country-code-factbook.csv')
DRAFTS_DIR = Path('data/review/drafts')
FINAL_CSV = Path('data/review/middle_power_final.csv')
COMPARE_COLS = ('power_tier', 'agency_mechanism', 'order_orientation')
FIELDS = ('power_tier', 'power_tier_zh', 'sub_category', 'agency_mechanism', 'order_orientation', 'strategic_summary_en', 'strategic_summary_zh')
TIER_ZH_MAP = dict(zip(('SP','MP1_MAJOR','MP2_PRINCIPAL','MP3_CRITICAL','ROW_SOVEREIGN','TERRITORY','AGGREGATE'),('超級強權','中「上」強權','中「地」強權','中「關」強權','一般主權國家','非獨立領土','聚合體')))
AGENCIES = {'Autonomous_Broker','Chokepoint_Gatekeeper','Frontline_Flashpoint','Passive_Domicile','Regional_Standard','Non_Applicable'}
ORDERS = {'Status_Quo_Core','Hedging_Bridge','Revisionist_Contester','Non_Applicable'}


def norm(v):
    return str(v if v is not None else '').strip()


def load_drafts():
    files = sorted(DRAFTS_DIR.glob('classified_*.csv'))
    if not 2 <= len(files) <= 3:
        raise RuntimeError(f'Expected 2 or 3 classified_*.csv drafts; found {len(files)}')
    drafts = {}
    for f in files:
        df = pd.read_csv(f, dtype=str, keep_default_na=False)
        missing = {'gec_lower', *COMPARE_COLS} - set(df.columns)
        if missing:
            raise ValueError(f'{f}: missing columns {sorted(missing)}')
        df['gec_lower'] = df['gec_lower'].map(lambda v: norm(v).lower())
        if df['gec_lower'].duplicated().any():
            raise ValueError(f'{f}: duplicate gec_lower keys')
        drafts[f.stem.removeprefix('classified_')] = df.set_index('gec_lower')
    return drafts


def assess(preds, models):
    values = {c: [norm(preds[m].get(c,'')) for m in models] for c in COMPARE_COLS}
    if any(v in ('','MISSING') for vs in values.values() for v in vs):
        return 'incomplete'
    if any(v not in TIER_ZH_MAP for v in values['power_tier']) or any(v not in AGENCIES for v in values['agency_mechanism']) or any(v not in ORDERS for v in values['order_orientation']):
        return 'incomplete'
    if all(len(set(vs)) == 1 for vs in values.values()):
        return 'unanimous'
    if len(set(values['power_tier'])) == 1:
        return 'rough_consensus'
    if Counter(values['power_tier']).most_common(1)[0][1] >= 2:
        return 'majority_consensus'
    return 'no_consensus'


def differences(preds, models):
    return [c for c in COMPARE_COLS if len({norm(preds[m].get(c,'')) for m in models}) > 1]


def validate(row):
    t, a, o = (norm(row.get(c,'')) for c in COMPARE_COLS)
    problems = []
    if t not in TIER_ZH_MAP: problems.append('invalid power_tier')
    if a not in AGENCIES: problems.append('invalid agency_mechanism')
    if o not in ORDERS: problems.append('invalid order_orientation')
    if t in ('TERRITORY','AGGREGATE') and (a != 'Non_Applicable' or o != 'Non_Applicable'):
        problems.append('non-sovereign requires Non_Applicable dimensions')
    if t in TIER_ZH_MAP and row.get('power_tier_zh','') != TIER_ZH_MAP[t]:
        problems.append('tier Chinese label mismatch')
    return problems


def build_records(master, drafts):
    previous = {}
    if FINAL_CSV.exists():
        prior = pd.read_csv(FINAL_CSV, dtype=str, keep_default_na=False)
        if {'gec_lower','resolution_status'} <= set(prior.columns):
            previous = {norm(r['gec_lower']).lower():r.to_dict() for _,r in prior.iterrows() if r['resolution_status'] in ('human_resolved','deferred')}
    models = list(drafts)
    records = []
    for _, mr in master.iterrows():
        base = mr.to_dict()
        key = norm(base['gec_lower']).lower()
        preds = {m: drafts[m].loc[key].to_dict() if key in drafts[m].index else {c:'MISSING' for c in COMPARE_COLS} for m in models}
        level = assess(preds, models)
        resolved = {**base, **{c:'' for c in FIELDS}, 'consensus_level':level, 'chosen_source':'', 'reviewer_notes':'', 'resolution_status':'pending_review'}
        if level == 'unanimous':
            first = preds[models[0]]
            resolved.update({c:first.get(c,'') for c in FIELDS})
            resolved.update(power_tier_zh=TIER_ZH_MAP[first['power_tier']], chosen_source=models[0], resolution_status='auto_accepted')
        if key in previous:
            old = previous[key]
            for c in (*FIELDS,'chosen_source','reviewer_notes','resolution_status'):
                resolved[c] = old.get(c,resolved[c])
            if resolved['power_tier'] in TIER_ZH_MAP:
                resolved['power_tier_zh'] = TIER_ZH_MAP[resolved['power_tier']]
        records.append({'key':key,'meta':base,'preds':preds,'level':level,'resolved':resolved})
    return records


def save(records, models):
    FINAL_CSV.parent.mkdir(parents=True,exist_ok=True)
    rows = []
    for r in records:
        row = dict(r['resolved'])
        row['consensus_level'] = r['level']
        row['disagreement_fields'] = '|'.join(differences(r['preds'],models))
        row['validation_issues'] = '|'.join(validate(row)) if row['resolution_status'] in ('human_resolved','auto_accepted') else ''
        for m in models:
            for c in (*COMPARE_COLS,'sub_category'):
                row[f'{m}_{c}'] = r['preds'][m].get(c,'')
        rows.append(row)
    fd, tmp = tempfile.mkstemp(prefix='.middle_power_final_',suffix='.csv',dir=FINAL_CSV.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8-sig',newline='') as stream:
            pd.DataFrame(rows).to_csv(stream,index=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp,FINAL_CSV)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    print(f'Saved {len(rows)} rows -> {FINAL_CSV}')


def show_one(r,models):
    meta = r['meta']
    print(f"\n{meta.get('gec_code','')} | {meta.get('ISO3166-1-Alpha-3','')} | {meta.get('official_name_en') or meta.get('factbook_name')} | {r['level']}")
    print('Disagreement:', ', '.join(differences(r['preds'],models)) or '(none)')
    for i,m in enumerate(models,1):
        p = r['preds'][m]
        print(f" [{i}] {m.upper()}: " + ' | '.join(f'{c}={p.get(c, "")}' for c in COMPARE_COLS))
        print(f"     Subcategory: {p.get('sub_category','')}")
        print(f"     EN: {p.get('strategic_summary_en','')}")
        print(f"     ZH: {p.get('strategic_summary_zh','')}")


def show_table(records,models,mode):
    if mode == 'all': subset = records
    elif mode == 'diff': subset = [r for r in records if r['level'] != 'unanimous']
    elif mode == 'rem': subset = [r for r in records if r['resolved']['resolution_status'] == 'pending_review']
    elif mode == 'rough': subset = [r for r in records if r['level'] == 'rough_consensus']
    else: subset = [r for r in records if r['level'] in ('majority_consensus','no_consensus','incomplete')]
    print(f'\n{mode.upper()}: {len(subset)} entries')
    for r in subset:
        m = r['meta']
        summary = ' | '.join(f"{model}:" + '/'.join(norm(r['preds'][model].get(c,'')) for c in COMPARE_COLS) for model in models)
        print(f"{m.get('gec_code',''):<5} {(m.get('official_name_en') or m.get('factbook_name') or '')[:22]:<23} {r['level']:<20} {r['resolved']['resolution_status']:<16} {summary}")


def apply_choice(r,source,fields,note):
    proposed = {**r['resolved'],**fields}
    proposed['power_tier_zh'] = TIER_ZH_MAP.get(proposed.get('power_tier',''),'')
    problems = validate(proposed)
    if problems:
        print('Cannot resolve:', '; '.join(problems))
        return False
    proposed.update(chosen_source=source,reviewer_notes=note,resolution_status='human_resolved')
    r['resolved'] = proposed
    return True


def review(records,models,stage):
    if stage == 'a': queue = [r for r in records if r['level'] == 'rough_consensus' and r['resolved']['resolution_status'] == 'pending_review']
    elif stage == 'b': queue = [r for r in records if r['level'] in ('majority_consensus','no_consensus','incomplete') and r['resolved']['resolution_status'] == 'pending_review']
    else: queue = [r for r in records if r['resolved']['resolution_status'] == 'deferred']
    for i,r in enumerate(queue,1):
        print(f'\nSTAGE {stage.upper()} [{i}/{len(queue)}]')
        show_one(r,models)
        print('Options: [1-3] adopt model | [e] manual edit | [d] defer | [s] skip | [q] menu')
        ans = input('Decision > ').strip().lower()
        if ans in ('q','quit'): return
        if ans in ('s','skip',''): continue
        if ans in ('d','defer'):
            r['resolved']['resolution_status'] = 'deferred'
            r['resolved']['reviewer_notes'] = input('Reason for deferral > ').strip()
            save(records,models)
            continue
        if ans.isdigit() and 1 <= int(ans) <= len(models):
            mod = models[int(ans)-1]
            fields = {c:r['preds'][mod].get(c,'') for c in FIELDS}
            if apply_choice(r,mod,fields,input('Reviewer note (optional) > ').strip()):
                save(records,models)
        elif ans in ('e','edit'):
            fields = {}
            for c in FIELDS:
                if c == 'power_tier_zh': continue
                default = r['preds'][models[0]].get(c,'')
                fields[c] = input(f'{c} [{default}] > ').strip() or default
            if apply_choice(r,'human_override',fields,input('Reviewer note > ').strip()):
                save(records,models)
        else:
            print('Unrecognized input.')


def main():
    master = pd.read_csv(MASTER_CSV,dtype=str,keep_default_na=False)
    if 'gec_lower' not in master: raise ValueError('Master CSV missing gec_lower')
    drafts = load_drafts()
    models = list(drafts)
    records = build_records(master,drafts)
    print('Loaded model drafts:', ', '.join(models))
    while True:
        print('\nConsensus:',dict(Counter(r['level'] for r in records)))
        print('Resolution:',dict(Counter(r['resolved']['resolution_status'] for r in records)))
        print('[a] Stage A rough | [b] Stage B structural | [d] Revisit deferred | [rough] [struct] [diff] [rem] [all] [save] [q]')
        cmd = input('Command > ').strip().lower()
        if cmd in ('a','b','d'): review(records,models,cmd)
        elif cmd in ('rough','struct','diff','rem','all'): show_table(records,models,cmd)
        elif cmd == 'save': save(records,models)
        elif cmd in ('q','quit','exit'):
            save(records,models)
            break
        else: print('Unknown command.')


if __name__ == '__main__':
    main()
