"""Workflow: complete names_lxx_tc.tsv for unmatched proper nouns."""
import csv, json, os
R = '/home/eliran/dev/LXX-Rahlfs-1935/17_Chinese_translation'
rows = list(csv.DictReader(open(R + '/work/names_draft.tsv', encoding='utf8'), delimiter='\t'))
todo = [r for r in rows if not r['tc_name']]
B = 120; batches = [todo[i:i + B] for i in range(0, len(todo), B)]
out_dir = R + '/work/names_batches'; os.makedirs(out_dir, exist_ok=True)
SCHEMA = {"type": "array", "items": {"type": "object", "properties": {
    "lexeme": {"type": "string"}, "tc_name": {"type": "string"}, "note": {"type": "string"}},
    "required": ["lexeme", "tc_name"]}}

async def run(ix):
    path = f'{out_dir}/batch_{ix:05d}.json'
    if os.path.exists(path): return 'skip'
    items = '\n'.join(f"{r['lexeme']}\t{r['en_name']}\t({r['count']})" for r in batches[ix])
    prompt = f"""Provide standard Traditional Chinese (Taiwan/HK) biblical/historical names for these Septuagint Greek proper-noun lexemes.
Rules:
- Use standard Traditional Chinese Bible forms (e.g. 和合本2010/和合本正典拼法 for canonical names: 利未人, 亞摩利人, 但, 伯特利, 伯示麥, 示劍; and 次經2014/通行繁體音譯 for Apocrypha/Greek names: 安提阿古, 多利買, 何羅非尼, 多比亞, 馬加比, 拉法爾/拉斐爾, 拉結/拉古珥).
- For obscure names with no established Chinese form, transliterate closely from the Greek lexeme in Traditional Chinese (no Simplified Chinese characters!).
- Keep `note` empty unless there is a known exception (e.g. Ἰησοῦς = 約書亞/耶穌, Βαλτασαρ = 伯提沙撒/伯沙撒).

Items (lexeme | English hint | count):
{items}
Return one entry per lexeme through the finish tool."""
    res = await agent(prompt, SCHEMA, role=f'Names {ix}', model='flash')
    json.dump(res, open(path, 'w'), ensure_ascii=False)
    return 'ok'

phase('names')
await parallel(list(range(len(batches))), run)
print('done', len(batches))
