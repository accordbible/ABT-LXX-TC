"""Workflow: independent Chinese-to-Greek segment alignment audit.
args: ids_file, data_file, out_dir, model, wave, budget
Outputs per batch: [{id, changes:[[seg_index_1based, new_greek_num], ...]}]"""
import json, os
R = '/home/eliran/dev/LXX-Rahlfs-1935/17_Chinese_translation'
T = {json.loads(l)['id']: json.loads(l) for l in open(R + '/work/tc_tasks.jsonl', encoding='utf8')}
DATA = json.load(open(args['data_file'], encoding='utf8'))
ids = json.load(open(args['ids_file']))
BUDGET = int(args.get('budget', 450)); out_dir = args['out_dir']; wave = int(args.get('wave', 30))
os.makedirs(out_dir, exist_ok=True)
batches = []; b = []; n = 0
for i in ids:
    w = len(T[i]['greek'])
    if b and n + w > BUDGET: batches.append(b); b = []; n = 0
    b.append(i); n += w
if b: batches.append(b)

SCHEMA = {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "string"},
    "changes": {"type": "array", "items": {"type": "object", "properties": {"s": {"type": "integer"}, "g": {"type": "integer"}}, "required": ["s", "g"]}}},
    "required": ["id", "changes"]}}

def prompt(batch):
    body = ''
    for i in batch:
        t = T[i]
        gline = ' | '.join(f"{g[0]}:{g[2]}[{g[3]} {g[4]}]" for g in t['greek'])
        sline = ' '.join(f"{k+1}:{x['t']}={x['g']}" for k, x in enumerate(DATA[i]['segs']) if x['g'] > 0)
        body += f"VERSE {i}\nGREEK: {gline}\nTC_SEGS: {sline}\n"
    return f"""You are auditing the word-level alignment between Greek Septuagint words and Traditional Chinese segments.
Each non-punctuation Chinese segment (numbered 1..K) currently points to one Greek word number (1..N).
Output ONLY the segments whose Greek owner is clearly WRONG as {{"s": segment_number, "g": new_greek_number}}. If all are right, return an empty list.
Rules:
- Match each Chinese segment to the Greek word it translates (using lemma and morph code).
- Supplied Chinese auxiliaries/particles (是, 了, 的, 量詞) belong to the content word they support.
- Be conservative: change only when confident the current Greek owner is wrong.

{body}
Return one entry per verse id through the finish tool."""

QUOTA = {'hit': False}
async def run(ix):
    path = f'{out_dir}/batch_{ix:05d}.json'
    if os.path.exists(path): return 'skip'
    if QUOTA['hit']: return 'skip-quota'
    try:
        res = await agent(prompt(batches[ix]), SCHEMA, role=f'AlignTC {ix}', model=args.get('model') or 'flash')
    except Exception as e:
        if '429' in str(e) or 'RESOURCE_EXHAUSTED' in str(e): QUOTA['hit'] = True
        log(f'batch {ix} failed: {str(e)[:160]}'); return 'fail'
    json.dump(res, open(path, 'w'), ensure_ascii=False)
    return 'ok'

phase('align tc')
todo = [i for i in range(len(batches)) if not os.path.exists(f'{out_dir}/batch_{i:05d}.json')]
log(f'{len(batches)} batches, {len(todo)} to do')
status = []
for s in range(0, len(todo), wave):
    status += await parallel(todo[s:s + wave], run)
    log(f'done {min(s + wave, len(todo))}/{len(todo)}')
    if QUOTA['hit']: log('quota exhausted; stopping early'); break
print({k: status.count(k) for k in set(status)})
