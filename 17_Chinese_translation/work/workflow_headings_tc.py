"""Workflow: generate concise, editorial Traditional Chinese section headings (not opening-sentence clips)."""
import json, os
R = '/home/eliran/dev/LXX-Rahlfs-1935/17_Chinese_translation'
tasks = json.load(open(R + '/work/tc_heading_tasks.json', encoding='utf8'))
B = 30; batches = [tasks[i:i + B] for i in range(0, len(tasks), B)]
out_dir = R + '/work/tc_headings'; os.makedirs(out_dir, exist_ok=True)
SCHEMA = {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "string"}, "title": {"type": "string"}},
    "required": ["id", "title"]}}

async def run(ix):
    path = f'{out_dir}/batch_{ix:05d}.json'
    if os.path.exists(path): return 'skip'
    items = '\n'.join(f"[{t['id']}] {t['book_tc']} {t['chapter']}:{t['verse']} | EN_HINT: {t['en_title']} | TC: {t['tc_verses']}" for t in batches[ix])
    prompt = f"""為以下《七十士譯本》繁體中文各段落寫出簡潔、自然的小標題（`title`）。
規則：
1. **不可直接剪貼經文首句**，要概括該段主題（例如：「創造天地」、「光暗分開」、「亞伯拉罕獻以撒」、「猶大支派的城邑」、「大衛的牧者之詩」、「主是我的牧者」）。
2. 長度約 4–12 個繁體漢字，**不加標點符號**（不可有句號、逗號、引號），**不用簡體字**，**不用「耶和華」或「上帝」**（用「主」「神」）。
3. 專名與用詞須與 TC 經文一致（參考 EN_HINT 的分段主題，但以 TC 的七十士譯文為準）。

{items}
請透過 finish 工具回傳每一段的 id 與 title。"""
    res = await agent(prompt, SCHEMA, role=f'HeadTC {ix}', model='flash')
    json.dump(res, open(path, 'w'), ensure_ascii=False)
    return 'ok'

phase('tc headings')
await parallel(list(range(len(batches))), run)
print('done', len(batches))
