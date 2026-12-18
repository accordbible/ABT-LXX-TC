"""Build work/tc_tasks.jsonl for all 30,336 verses (28,861 main + 1,475 alternate)."""
import sqlite3, json, csv, collections

D = '/home/eliran/dev/LXX-Rahlfs-1935/21_new_lxx_updates'
books = {int(r['book']): r['name_tc'] for r in csv.DictReader(open('book_names_tc.tsv', encoding='utf8'), delimiter='\t')}
names = {r['lexeme']: r['tc_name'] for r in csv.DictReader(open('names_lxx_tc.tsv', encoding='utf8'), delimiter='\t') if r['tc_name']}

m = sqlite3.connect(D + '/morphologyLXX.sqlite')
vw = collections.defaultdict(list)
for wid, b, c, v, w, lx, mc, lt, src in m.execute(
    "SELECT WordID,Book,Chapter,Verse,Word,Lexeme,MorphologyCode,LiteralTranslation,Source FROM morphology ORDER BY WordID"
):
    vw[(src, b, c, v)].append([len(vw[(src, b, c, v)]) + 1, wid, w, lx, mc, lt or '', names.get(lx, '')])

out = []
for f, src in (('ABT-LXX', 'main'), ('ABT-LXX-a', 'alternate')):
    # read verse keys from backup Greek CSVs to guarantee exact 28,861 / 1,475 alignment
    csv_path = f'work/backup_greek/LXX_final_{src}.csv'
    lit_db = sqlite3.connect(f'{D}/ABT-LXX-literal' + ('-a' if src == 'alternate' else '') + '.bible')
    lit_map = {(b, c, v): s.strip() for b, c, v, s in lit_db.execute('SELECT Book,Chapter,Verse,Scripture FROM VersesPlain')}
    for line in open(csv_path, encoding='utf8'):
        b_s, c_s, v_s, _ = line.rstrip('\n').split('\t', 3)
        b, c, v = int(b_s), int(c_s), int(v_s)
        g = vw[(src, b, c, v)]
        assert g, (src, b, c, v)
        out.append({
            'id': f'{f}|{b}:{c}:{v}',
            'src': src, 'book': b, 'book_tc': books.get(b, str(b)), 'chapter': c, 'verse': v,
            'lit_en': lit_map[(b, c, v)],
            'greek': g,
        })

with open('work/tc_tasks.jsonl', 'w', encoding='utf8') as o:
    for t in out: o.write(json.dumps(t, ensure_ascii=False) + '\n')
print('Wrote work/tc_tasks.jsonl:', len(out), 'verses')
