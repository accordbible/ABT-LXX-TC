"""Workflow: translate Rahlfs' Greek LXX into Traditional Chinese (Moderate Refinement) + segment alignment.
args: out_dir, model, wave, budget (greek words per batch), ids_file (optional),
      mode ('translate' default, or 'repair' with current_file & repair_file)
Outputs per batch: [{id, segs:[[greek_num_or_0, text], ...], flag:'same'|'light'|'heavy', note:str}]"""
import json, os
R = '/home/eliran/dev/LXX-Rahlfs-1935/17_Chinese_translation'
glossary = open(R + '/translators_notes/glossary.md', encoding='utf8').read()
T = [json.loads(l) for l in open(R + '/work/tc_tasks.jsonl', encoding='utf8')]
idx = {t['id']: i for i, t in enumerate(T)}
ids = json.load(open(args['ids_file'])) if args.get('ids_file') else [t['id'] for t in T]
BUDGET = int(args.get('budget', 380)); out_dir = args['out_dir']; wave = int(args.get('wave', 25))
os.makedirs(out_dir, exist_ok=True)
mode = args.get('mode', 'translate')
cur = json.load(open(args['current_file'])) if args.get('current_file') and os.path.exists(args['current_file']) else {}
probs = json.load(open(args['repair_file'])) if args.get('repair_file') else {}

batches = []; b = []; n = 0
for i in ids:
    t = T[idx[i]]; w = len(t['greek'])
    if b:
        p = T[idx[b[-1]]]
        same = (p['src'] == t['src'] and p['book'] == t['book'] and p['chapter'] == t['chapter'])
        if not same or n + w > BUDGET: batches.append(b); b = []; n = 0
    b.append(i); n += w
if b: batches.append(b)

SCHEMA = {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "string"},
    "segs": {"type": "array", "items": {"type": "object", "properties": {"g": {"type": "integer"}, "t": {"type": "string"}}, "required": ["g", "t"]}},
    "flag": {"type": "string", "enum": ["same", "light", "heavy"]},
    "note": {"type": "string"}},
    "required": ["id", "segs", "flag"]}}

def ctx(i, d):
    j = idx[i] + d
    if 0 <= j < len(T) and T[j]['book'] == T[idx[i]]['book'] and T[j]['chapter'] == T[idx[i]]['chapter'] and T[j]['src'] == T[idx[i]]['src']:
        return T[j]
    return None

def prompt(batch):
    first = T[idx[batch[0]]]
    before = [c for c in (ctx(batch[0], -2), ctx(batch[0], -1)) if c]
    after = [c for c in (ctx(batch[-1], 1),) if c]
    cs = ''.join(f"  (上文參考，勿輸出) {c['chapter']}:{c['verse']} {' '.join(g[2] for g in c['greek'])}\n" for c in before)
    ce = ''.join(f"  (下文參考，勿輸出) {c['chapter']}:{c['verse']} {' '.join(g[2] for g in c['greek'])}\n" for c in after)
    body = ''
    name_hints = {}
    for i in batch:
        t = T[idx[i]]
        gline = ' | '.join(f"{g[0]}:{g[2]}[{g[3]} {g[4]}]{'('+g[5]+')' if g[5] else ''}" for g in t['greek'])
        for g in t['greek']:
            if g[6]: name_hints[g[3]] = g[6]
        body += f"VERSE {i} ({t['book_tc']} {t['chapter']}:{t['verse']})\nGREEK: {gline}\nENG_HINT: {t['lit_en']}\n"
        if mode == 'repair':
            body += f"CURRENT_TC: {cur.get(i, '')}\nPROBLEMS: {'; '.join(probs.get(i, []))}\n"
    nh = ', '.join(f'{k}→{v}' for k, v in name_hints.items())
    task = ("將以下每一節希臘文譯成流暢自然的現代繁體中文，並輸出對應的片段序列 `segs`。" if mode == 'refine' or mode == 'translate' else
            "以下每一節的現有繁體中文有標出的問題，請修正並重新輸出 `segs`。")
    return f"""你正在翻譯 Alfred Rahlfs 1935 年版《七十士譯本》希臘文為現代臺灣／香港標準**繁體中文**（`ABT-LXX-TC`）。書卷：{first['book_tc']}（{'另本' if first['src']=='alternate' else '主文'}）第 {first['chapter']} 章。

{task}

核心翻譯原則（適度潤飾、高精確度、不抄和合本等既有中文譯本）：
1. **以希臘文為準：** 七十士譯本與希伯來文不同之處（如創 1:2 地是「看不見、未經成形」），忠實譯出希臘文，不可校回和合本。ENG_HINT 僅作參考，不可逐字照翻。
2. **現代流暢繁體中文：** 可依現代中文語序重組長句、適度拆短句、自然使用「了／的／把／被」、省去純屬希臘文敘事習慣的句首「和」（καί）或「於是發生了」（καὶ ἐγένετο）。不用文言腔，不用簡體字（禁：国这对着时过还发门问东车后个来为里众台并 等），不用「祂」（神與男性用「他」，女性用「她」，事物用「它」）。
3. **精度門檻（絕不可改）：**
   - 保留所有事實、數量、度量衡（肘、他連得、斯塔迪翁等不換算）、人名、地名、清單項目。
   - **禁令不可弱化：** 希臘文 `οὐ` + 將來式 / `οὐ μή` 作禁令時，必譯「不可／絕不可」，不可弱化成「不會」。
   - **不可換掉動詞或名詞本義**（如「觸摸」不改「品嘗」），不可套用希伯來文成語（如箴 3:7「自己以為精明」不改「自以為有智慧」）。
   - 嚴守 `glossary.md` 用詞：κύριος 指神必譯「主」（絕不寫「耶和華」）；θεός 指以色列的神必譯「神」（絕不寫「上帝」）；無冠詞需保留語氣譯「一位神」；διάψαλμα 譯「間奏」。
   - 人名例外：Ἰησοῦς 嫩的兒子譯「約書亞」，便西拉之子／基督譯「耶穌」；Βαλτασαρ 但以理譯「伯提沙撒」，第5章王譯「伯沙撒」；馬加比書 Ἰούδας 譯「猶大」。
4. **全形標點與引語：** 只用全形標點：`。，、？！；：「」『』——`。直接引語用「」，引語內套引語用『』。一章之內引號必須成對；跨節未完的引語不必在節末強行補上」。
5. **片段對齊格式 `segs`：**
   - 輸出 `{{"g": greek_num, "t": text}}` 物件陣列（按中文閱讀順序排列）。把 `segs` 裡所有 `text` 無空格接起來，必須就是該節完整的純繁體中文經文。
   - `greek_num` 為 `1..N`（對應上面 GREEK 的編號）；**標點符號必須單獨放在 `greek_num = 0` 的片段**（例如 `{{"g": 0, "t": "，"}}`、`{{"g": 0, "t": "。"}}`、`{{"g": 0, "t": "「"}}`），不可把標點放進希臘詞片段裡！
   - 一個希臘詞可擁有多個中文字；若中文詞序拆開同一個希臘詞，可用同一個 `greek_num` 出現兩次；中文補的「是／了／的／量詞」歸入它依附的實詞；未被譯出的希臘冠詞不必強佔字。
   - `flag`: `same`（幾乎直譯）、`light`（微調語序）、`heavy`（重組長句）。`note`: 僅在希臘文特殊、與希伯來文差異大或潤飾隱去細節時寫一句簡短繁體註解（**不可含任何引號**「」『』""），否則留空字串。

詞彙表：
{glossary}
本批專名提示：{nh or '（無）'}

{cs}
待譯經文：
{body}
{ce}
請透過 finish 工具回傳每一節的結果（id 須與 VERSE 完全一致）。"""

QUOTA = {'hit': False}
async def run(ix):
    path = f'{out_dir}/batch_{ix:05d}.json'
    if os.path.exists(path): return 'skip'
    if QUOTA['hit']: return 'skip-quota'
    try:
        res = await agent(prompt(batches[ix]), SCHEMA, role=f'TC {ix}', model=args.get('model') or 'inherit')
    except Exception as e:
        if '429' in str(e) or 'RESOURCE_EXHAUSTED' in str(e): QUOTA['hit'] = True
        log(f'batch {ix} failed: {str(e)[:160]}'); return 'fail'
    json.dump(res, open(path, 'w'), ensure_ascii=False)
    return 'ok'

phase('translate tc')
todo = [i for i in range(len(batches)) if not os.path.exists(f'{out_dir}/batch_{i:05d}.json')]
log(f'{len(batches)} batches, {len(todo)} to do')
status = []
for s in range(0, len(todo), wave):
    status += await parallel(todo[s:s + wave], run)
    log(f'done {min(s + wave, len(todo))}/{len(todo)}')
    if QUOTA['hit']: log('quota exhausted; stopping early'); break
print({k: status.count(k) for k in set(status)})
