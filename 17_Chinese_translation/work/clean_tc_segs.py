"""Clean segment boundaries (punct <-> non-punct) and strip quotes from notes."""
import json, glob, sys
PUNCT_SET = set("。，、？！；：「」『』（）—…《》〈〉—")

D = json.load(open(sys.argv[1], encoding='utf8'))
if len(sys.argv) > 3:
    for p in sorted(glob.glob(sys.argv[3] + '/batch_*.json')):
        for r in json.load(open(p, encoding='utf8')):
            D[r['id'].strip('[]')] = r

for i, r in D.items():
    # 1. Strip quotes from notes
    if r.get('note'):
        for q in '「」『』""': r['note'] = r['note'].replace(q, '')
    # 2. Split any mixed segment into pure punct (g=0) and non-punct (g>0)
    raw = r['segs']
    norm = []
    last_g = next((s['g'] for s in raw if s['g'] > 0), 1)
    for s in raw:
        g, t = s['g'], s['t']
        if not t: continue
        if g == 0:
            # split into punct vs non-punct runs
            buf = ''; is_p = None
            for ch in t:
                cp = ch in PUNCT_SET
                if is_p is None: is_p = cp; buf = ch
                elif cp == is_p: buf += ch
                else:
                    norm.append({'g': 0 if is_p else last_g, 't': buf})
                    is_p = cp; buf = ch
            if buf: norm.append({'g': 0 if is_p else last_g, 't': buf})
        else:
            last_g = g
            buf = ''; is_p = None
            for ch in t:
                cp = ch in PUNCT_SET
                if is_p is None: is_p = cp; buf = ch
                elif cp == is_p: buf += ch
                else:
                    norm.append({'g': 0 if is_p else g, 't': buf})
                    is_p = cp; buf = ch
            if buf: norm.append({'g': 0 if is_p else g, 't': buf})
    # merge adjacent segments with same g
    merged = []
    for s in norm:
        if merged and merged[-1]['g'] == s['g']:
            merged[-1]['t'] += s['t']
        else:
            merged.append(s)
    r['segs'] = merged

json.dump(D, open(sys.argv[2], 'w'), ensure_ascii=False)
print('Cleaned', len(D), 'verses')
