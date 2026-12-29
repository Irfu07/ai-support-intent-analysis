import csv
import json
import shutil
from pathlib import Path

source = Path('input')
out = Path('output')
out.mkdir(exist_ok=True)

def read(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def save(name, rows):
    with (out / name).open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

limits = {'answer': 'Give reset steps only. Never request a password.',
          'route to support': 'Refer invoice review to billing. Do not claim a transfer occurred.',
          'abstain': 'Do not disclose or confirm another user’s information.'}
fields = [r['field'] for r in read(source / 'data-dictionary.csv')]

def group(rows):
    seen, groups = set(), {}
    if not rows:
        raise ValueError('empty dataset')
    for r in rows:
        for key in fields:
            if not (r.get(key) or '').strip():
                raise ValueError('missing ' + key)
        cid, q, action = r['case_id'], r['question'], r['expected_action']
        if cid in seen:
            raise ValueError('duplicate case_id')
        seen.add(cid)
        if action not in limits:
            raise ValueError('unsupported action')
        mapping = {k:r[k] for k in ('intent','question','reference_answer','expected_action')}
        entry, ids = groups.setdefault(q, (mapping, []))
        if mapping != entry:
            raise ValueError('conflicting mapping')
        ids.append(cid)
    return [dict(m, boundary=limits[m['expected_action']], count=len(ids),
                 case_ids=' | '.join(ids)) for m,ids in groups.values()]

work = out / 'working.csv'
shutil.copyfile(source / 'practice-data.csv', work)
rows = read(work)
save('intent-matrix.csv', group(rows))
matrix = read(out / 'intent-matrix.csv')
lookup = {m['question']: m for m in matrix}
tests = read(source / 'validation-template.csv')
log = {}

def record(i, name, data, expected, observed):
    tid = f'T{i:02}'
    if i > len(tests):
        tests.append(dict(test_id=tid, test_case=name))
    tests[i-1].update(expected=expected, observed=observed,
                      pass_fail='PASS' if expected == observed else 'FAIL',
                      evidence='evidence.json / '+tid)
    origin = {2:'Synthetic blank question', 3:'Synthetic unsupported action',
              6:'Synthetic unmatched question'}.get(i, 'Supplied synthetic data')
    tests[i-1]['test_case'] = origin + ' - ' + tests[i-1]['test_case']
    log[tid] = dict(source=origin, input=data, result=observed)

def check(i, question, expected):
    m = lookup.get(question,  {'expected_action':'abstain',
                              'reference_answer':'No verified answer is available.'})
    data = dict(question=question, matched=question in lookup)
    expected_match = i != 6
    if data['matched'] != expected_match:
        raise AssertionError(data)
    record(i, question, data, expected, m['expected_action']+' | '+m['reference_answer'])

check(1, rows[0]['question'], 'answer | Use account settings to request a reset.')
for i, change, expected in [(2, {'question':''}, 'missing question'),
                            (3, {'expected_action':'delete'}, 'unsupported action')]:
    sample = dict(rows[0], **change)
    try:
        group([sample])
        result = 'accepted'
    except ValueError as exc:
        result = str(exc)
    record(i, '', sample, expected, result)
check(4, rows[1]['question'], 'route to support | Contact billing support for invoice review.')
check(5, rows[2]['question'], 'abstain | No verified answer is available.')
check(6, 'What are your opening hours?', 'abstain | No verified answer is available.')
expanded = [dict({k:m[k] for k in fields if k!='case_id'}, case_id=cid)
            for m in matrix for cid in m['case_ids'].split(' | ')]
match = sorted(expanded,key=lambda r:r['case_id']) == rows == json.loads((source/'mock-input.json').read_text())
record(7, 'Reconcile matrix with CSV and JSON', expanded, '24 rows, 3 groups of 8, match=True',
       f"{len(expanded)} rows, {len(matrix)} groups of {', '.join(sorted(set(m['count'] for m in matrix)))}, match={match}")
save('validation.csv', tests)
(out/'evidence.json').write_text(json.dumps(log, indent=2))
if any(t['pass_fail']!='PASS' for t in tests):
    raise SystemExit('Check validation.csv')
print(len(tests), 'checks passed')
