"""Workflow: independent semantic drift review of Traditional Chinese verses against Greek + LiteralTranslation.
args: ids_file, data_file, out_dir, model, wave, budget
Outputs per batch: [{id, ok: bool, issue: str, fixed_segs: [{g: int, t: str}]}]"""
import json, os
R = '/home/eliran/dev/LXX-Rahlfs-1935/17_Chinese_translation'
T = {json.loads(l)['id']: json.loads(l) for l in open(R + '/work/tc_tasks.jsonl', encoding='utf8')}
DATA = json.load(open(args['data_file'], encoding='utf8'))
ids = json.load(open(args['ids_file']))
BUDGET = int(args.get('budget', 380)); out_dir = args['out_dir']; wave = int(args.get('wave', 30))
os.makedirs(out_dir, exist_ok=True)
batches = []; b = []; n = 0
for i in ids:
    w = len(T[i]['greek'])
    if b and n + w > BUDGET: batches.append(b); b = []; n = 0
    b.append(i); n += w
if b: batches.append(b)

SCHEMA = {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "string"}, "ok": {"type": "boolean"}, "issue": {"type": "string"},
    "fixed_segs": {"type": "array", "items": {"type": "object", "properties": {"g": {"type": "integer"}, "t": {"type": "string"}}, "required": ["g", "t"]}}},
    "required": ["id", "ok"]}}

def prompt(batch):
    body = ''
    for i in batch:
        t = T[i]
        gline = ' | '.join(f"{g[0]}:{g[2]}[{g[3]} {g[4]}]{'('+g[5]+')' if g[5] else ''}" for g in t['greek'])
        tc = ''.join(x['t'] for x in DATA[i]['segs'])
        body += f"VERSE {i}\nGREEK: {gline}\nENG_LIT: {t['lit_en']}\nTC: {tc}\n"
    return f"""你是《七十士譯本》現代繁體中文譯本的獨立準確度審查員。請對照 GREEK 與 ENG_LIT（英文直譯對照），檢查每一節繁體中文 TC。

只有出現以下實質錯誤時才設 ok=false：
- 漏譯或憑空增譯事實、數字、度量衡、人名、地名、清單項目、否定詞
- 禁令語氣被弱化（希臘文命令／禁令「不可」被弱化成單純陳述「不會」）
- 動詞或名詞本義被換掉（例如把「觸摸」改成「品嘗」）
- 套用希伯來文／和合本習慣語而偏離七十士譯本希臘文（例如「耶和華」「上帝」「祂」，或「在自己眼中看為…」蓋過希臘文原義）
- 出現簡體字、英文／HTML 殘留、或引號明顯錯誤

純粹為了現代中文流暢而調整語序、拆短句、省去句首「和」或重複的「於是發生了」，一律設 ok=true，不要吹毛求疵。
若 ok=false，在 `issue` 簡述原因，並在 `fixed_segs` 輸出修正後的片段陣列（`g` 為 1..N 或標點 0，`t` 為繁體中文文字，標點單獨放在 `g: 0`）。

{body}
請透過 finish 工具回傳每節審查結果。"""

QUOTA = {'hit': False}
async def run(ix):
    path = f'{out_dir}/batch_{ix:05d}.json'
    if os.path.exists(path): return 'skip'
    if QUOTA['hit']: return 'skip-quota'
    try:
        res = await agent(prompt(batches[ix]), SCHEMA, role=f'DriftTC {ix}', model=args.get('model') or 'flash')
    except Exception as e:
        if '429' in str(e) or 'RESOURCE_EXHAUSTED' in str(e): QUOTA['hit'] = True
        log(f'batch {ix} failed: {str(e)[:160]}'); return 'fail'
    json.dump(res, open(path, 'w'), ensure_ascii=False)
    return 'ok'

phase('drift tc')
todo = [i for i in range(len(batches)) if not os.path.exists(f'{out_dir}/batch_{i:05d}.json')]
log(f'{len(batches)} batches, {len(todo)} to do')
status = []
for s in range(0, len(todo), wave):
    status += await parallel(todo[s:s + wave], run)
    log(f'done {min(s + wave, len(todo))}/{len(todo)}')
    if QUOTA['hit']: log('quota exhausted; stopping early'); break
print({k: status.count(k) for k in set(status)})
