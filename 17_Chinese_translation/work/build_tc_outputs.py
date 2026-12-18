"""Build all final Traditional Chinese deliverables from the audited data JSON (work/tc_final.json):
1. 17_Chinese_translation/LXX_final_main.csv (28,861) & LXX_final_alternate.csv (1,475)
2. 17_Chinese_translation/alignment/main.tsv & alternate.tsv (book, chapter, verse, wordid, start, end)
3. 17_Chinese_translation/translators_notes/notes.tsv & book-by-book_notes/*.md
4. 17_Chinese_translation/ABT-LXX-TC.bible & ABT-LXX-TC-a.bible (copied to 21_new_lxx_updates/)
5. Update TranslationChinese, InterlinearChinese, HeadingTC, LinebreakTC, ParagraphTC in 21_new_lxx_updates/morphologyLXX.sqlite
"""
import sys, os, re, csv, json, html, shutil, sqlite3, collections
from pathlib import Path

ROOT = Path('/home/eliran/dev/LXX-Rahlfs-1935')
R = ROOT / '17_Chinese_translation'
D = ROOT / '21_new_lxx_updates'
MORPH = D / 'morphologyLXX.sqlite'

sys.path.insert(0, str(ROOT / '21_new_lxx_updates' / 'alignment_audit'))
from layout_en import derive

POETIC_BOOKS = {19, 20, 22, 25, 87, 89, 90, 91}  # + Job (18) except ch 1, 2, 42

def esc(t: str) -> str:
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#x27;')

def is_poetic(book: int, chapter: int) -> bool:
    if book == 18: return chapter not in (1, 2, 42)
    return book in POETIC_BOOKS

def build_tagged_and_offsets(segs, greek_list):
    """Return (plain_tc, tagged_html, [(wordid, start, end), ...], {wordid: [spans]})"""
    wid_map = {g[0]: g[1] for g in greek_list}
    plain_parts = []
    tagged_parts = []
    offsets = []
    spans = collections.defaultdict(list)
    pos = 0
    for s in segs:
        g = s['g']; t = s['t']
        if not t: continue
        plain_parts.append(t)
        if g == 0:
            tagged_parts.append(esc(t))
        else:
            wid = wid_map[g]
            tagged_parts.append(f'<en id="wl{wid}">{esc(t)}</en>')
            offsets.append((wid, pos, pos + len(t)))
            spans[wid].append(t)
        pos += len(t)
    return ''.join(plain_parts), ''.join(tagged_parts), offsets, spans

def poetic_lines_tc(tagged: str):
    """Split tagged TC verse at 。？！； outside 「」/『』, keeping </en> closed before <br>."""
    out = []; d1 = 0; d2 = 0; i = 0; n = len(tagged); intag = False; cur_id = None
    while i < n:
        ch = tagged[i]
        if ch == '<':
            m = re.match(r'<en id="wl(\d+)">', tagged[i:])
            if m: cur_id = m.group(1)
            elif tagged.startswith('</en>', i): cur_id = None
            intag = True; out.append(ch); i += 1; continue
        if ch == '>' and intag:
            intag = False; out.append(ch); i += 1; continue
        if intag:
            out.append(ch); i += 1; continue
        if ch == '「': d1 += 1
        elif ch == '」' and d1 > 0: d1 -= 1
        elif ch == '『': d2 += 1
        elif ch == '』' and d2 > 0: d2 -= 1
        out.append(ch)
        if ch in '。？！；' and d1 == 0 and d2 == 0:
            # absorb closing quotes immediately following
            j = i + 1
            while j < n and tagged[j] in '」』':
                if tagged[j] == '」' and d1 > 0: d1 -= 1
                elif tagged[j] == '』' and d2 > 0: d2 -= 1
                out.append(tagged[j]); j += 1
            rest = tagged[j:]
            if re.search(r'<en id', rest):
                if cur_id is not None: out.append('</en>')
                out.append('<br>&emsp;&emsp;')
                if cur_id is not None: out.append(f'<en id="wl{cur_id}">')
            i = j; continue
        i += 1
    return ''.join(out)

def make_heading_tc(plain: str) -> str:
    """Short editorial title from the opening of the verse (not a raw sentence dump)."""
    s = re.sub(r'^[「『]+', '', plain.strip())
    for sep in ('。', '？', '！', '；', '，'):
        if sep in s:
            part = s.split(sep, 1)[0]
            if len(part) >= 4: s = part; break
    if len(s) > 18: s = s[:18]
    return s.strip('，。、：「」『』')

def main():
    data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'work' / 'tc_final.json'
    DATA = json.load(open(data_path, encoding='utf8'))
    T = [json.loads(l) for l in open(R / 'work' / 'tc_tasks.jsonl', encoding='utf8')]
    books_tc = {int(r['book']): r['name_tc'] for r in csv.DictReader(open(R / 'book_names_tc.tsv', encoding='utf8'), delimiter='\t')}

    (R / 'alignment').mkdir(exist_ok=True)
    (R / 'book-by-book_notes').mkdir(exist_ok=True)

    # Book-by-book notes
    by_src_book = collections.defaultdict(list)
    for t in T: by_src_book[(t['src'], t['book'])].append(t)

    # 1-3: Plain CSVs, alignment TSVs, notes.tsv, book-by-book_notes
    notes_rows = []
    all_spans = collections.defaultdict(list)
    lit_headings = {}
    for src, fname in (('main', 'ABT-LXX-literal.bible'), ('alternate', 'ABT-LXX-literal-a.bible')):
        # Use same section-break verse locations as the English edition
        db = sqlite3.connect(D / fname)
        brks = set()
        for b, c, s in db.execute('SELECT Book, Chapter, Scripture FROM Bible'):
            for m in re.finditer(r'<u><b>.*?</b></u>.*?<vid id="v(\d+)\.(\d+)\.(\d+)"', s, re.S):
                brks.add(tuple(map(int, m.groups())))
        lit_headings[src] = brks
        db.close()

    for src in ('main', 'alternate'):
        csv_out = open(R / f'LXX_final_{src}.csv', 'w', encoding='utf8')
        aln_out = open(R / 'alignment' / f'{src}.tsv', 'w', encoding='utf8')
        aln_out.write('book\tchapter\tverse\twordid\tstart\tend\n')
        prefix = 'ABT-LXX' if src == 'main' else 'ABT-LXX-a'
        for t in T:
            if t['src'] != src: continue
            r = DATA[t['id']]
            plain, tagged, offsets, sp = build_tagged_and_offsets(r['segs'], t['greek'])
            csv_out.write(f"{t['book']}\t{t['chapter']}\t{t['verse']}\t{plain}\n")
            for wid, st, en in offsets:
                aln_out.write(f"{t['book']}\t{t['chapter']}\t{t['verse']}\t{wid}\t{st}\t{en}\n")
            for wid, lst in sp.items():
                all_spans[wid].extend(lst)
            if r.get('note'):
                notes_rows.append((src, t['book'], t['chapter'], t['verse'], r['note']))
        csv_out.close(); aln_out.close()

    with open(R / 'translators_notes' / 'notes.tsv', 'w', encoding='utf8') as nf:
        nf.write('source\tbook\tchapter\tverse\tnote\n')
        for src, b, c, v, note in notes_rows:
            nf.write(f'{src}\t{b}\t{c}\t{v}\t{note}\n')

    # Book notes (1 per book+src)
    book_note_map = {}
    for (src, b), ts in sorted(by_src_book.items()):
        name = books_tc.get(b, str(b))
        suf = '-a' if src == 'alternate' else ''
        fn = f'{b}{suf}.md'
        bnote_text = f'# {name}{"（另本）" if src=="alternate" else ""}\n\n本卷譯自 Alfred Rahlfs《七十士譯本》（1935）希臘文，採「適度潤飾」原則：忠於希臘文原義與異文，以現代繁體中文自然語序與句式呈現，並逐詞對齊希臘文 WordID。'
        (R / 'book-by-book_notes' / fn).write_text(bnote_text + '\n', encoding='utf8')
        first_t = ts[0]
        book_note_map[(src, b)] = (first_t['chapter'], first_t['verse'], f'<p><b>{esc(name)}</b></p><p>本卷譯自 Alfred Rahlfs《七十士譯本》（1935）希臘文，採「適度潤飾」原則，並逐詞對齊希臘文 WordID。</p>')

    # 4: Build ABT-LXX-TC.bible & ABT-LXX-TC-a.bible
    for src, abbr, title in (
        ('main', 'ABT-LXX-TC', 'Accord Bible Translation - LXX (Rahlfs-1935) [繁體中文]'),
        ('alternate', 'ABT-LXX-TC-a', 'Accord Bible Translation - LXX (Rahlfs-1935) 另本 [繁體中文]'),
    ):
        dst = R / f'{abbr}.bible'
        tmp = R / f'{abbr}.bible.tmp'
        tmp.unlink(missing_ok=True)
        con = sqlite3.connect(tmp)
        con.executescript('''
            CREATE TABLE Details (Title NVARCHAR(100), Abbreviation NVARCHAR(50), Information TEXT, Version INT, OldTestament BOOL, NewTestament BOOL, Apocrypha BOOL, Strongs BOOL);
            CREATE TABLE VersesPlain (Book INT, Chapter INT, Verse INT, Scripture TEXT);
            CREATE TABLE Verses (Book INT, Chapter INT, Verse INT, Scripture TEXT);
            CREATE TABLE Notes (Book INT, Chapter INT, Verse INT, ID TEXT, Note TEXT);
            CREATE TABLE Bible (Book INT, Chapter INT, Scripture TEXT);
        ''')
        info = f'# Accord Bible Translation — 七十士譯本（拉爾弗斯 1935）\n\n本檔為《七十士譯本》繁體中文現代譯本（**{abbr}**），由希臘文直接譯出並逐詞對齊 `WordID`。\n\n**Project:** <https://accordbible.org> (<https://github.com/eliranwong/LXX-Rahlfs-1935>)\n'
        con.execute('INSERT INTO Details VALUES (?,?,?,?,?,?,?,?)', (title, abbr, info, 1, 1, 0, 1, 0))

        by_chap = collections.defaultdict(list)
        vnotes = {(b, c, v): n for s, b, c, v, n in notes_rows if s == src}
        for t in T:
            if t['src'] != src: continue
            plain, tagged, _, _ = build_tagged_and_offsets(DATA[t['id']]['segs'], t['greek'])
            con.execute('INSERT INTO VersesPlain VALUES (?,?,?,?)', (t['book'], t['chapter'], t['verse'], ' ' + plain))
            con.execute('INSERT INTO Verses VALUES (?,?,?,?)', (t['book'], t['chapter'], t['verse'], tagged))
            by_chap[(t['book'], t['chapter'])].append((t['verse'], plain, tagged))

        for (b, c), items in sorted(by_chap.items()):
            nid = 0
            b_chap, b_verse, b_html = book_note_map[(src, b)]
            poetic = is_poetic(b, c)
            blocks = []
            for idx_v, (v, plain, tagged) in enumerate(items):
                markers = []
                if c == b_chap and v == b_verse:
                    nid += 1; markers.append(f"<sup><ref onclick='bn({b}, {c}, {v}, \"N{nid}\")'>&oplus;</ref></sup>")
                    con.execute('INSERT INTO Notes VALUES (?,?,?,?,?)', (b, c, v, f'N{nid}', b_html))
                if (b, c, v) in vnotes:
                    nid += 1; markers.append(f"<sup><ref onclick='bn({b}, {c}, {v}, \"N{nid}\")'>&oplus;</ref></sup>")
                    con.execute('INSERT INTO Notes VALUES (?,?,?,?,?)', (b, c, v, f'N{nid}', f'<p>{esc(vnotes[(b, c, v)])}</p>'))
                hd = ''
                if idx_v == 0 or (b, c, v) in lit_headings[src]:
                    htext = make_heading_tc(plain)
                    hd = ('' if idx_v == 0 else '<br><br>') + f'<u><b>{esc(htext)}</b></u><br><br>'
                body = poetic_lines_tc(tagged) if poetic else tagged
                lead = '<br>&emsp;&emsp;' if (poetic and idx_v > 0) else ''
                vid = f'<vid id="v{b}.{c}.{v}" onclick="luV({v})">{v}</vid>'
                blocks.append(f'<verse>{hd}{lead}{vid} {"".join(markers)}{body}</verse>')
            con.execute('INSERT INTO Bible VALUES (?,?,?)', (b, c, ' '.join(blocks)))
        con.commit(); con.close()
        tmp.replace(dst)
        shutil.copy2(dst, D / f'{abbr}.bible')
        print(f'Built {dst.name} and copied to 21_new_lxx_updates/')

    # 5: Update morphologyLXX.sqlite (TranslationChinese, InterlinearChinese, HeadingTC, LinebreakTC, ParagraphTC)
    H, L, P = {}, {}, {}
    for abbr in ('ABT-LXX-TC', 'ABT-LXX-TC-a'):
        h, l, pa = derive(str(R / f'{abbr}.bible'))
        H.update(h); L.update(l); P.update(pa)

    m = sqlite3.connect(MORPH)
    rows = m.execute('SELECT WordID, MorphologyCode, TranslationChinese, InterlinearChinese, HeadingTC, LinebreakTC, ParagraphTC FROM morphology').fetchall()
    upd = []
    for wid, mc, tc, ic, hh, ll, pp in rows:
        sp = all_spans.get(wid, [])
        ntc = ' '.join(sp)
        # InterlinearChinese: sense of this word in the sentence (first/main span, or empty for unrendered articles)
        nic = ntc if ntc else ''
        nh, nl, npp = H.get(wid, ''), L.get(wid, 0), P.get(wid, 0)
        if ntc != (tc or '') or nic != (ic or '') or nh != (hh or '') or nl != (ll or 0) or npp != (pp or 0):
            upd.append((ntc, nic, nh, nl, npp, wid))
    m.executemany('UPDATE morphology SET TranslationChinese=?, InterlinearChinese=?, HeadingTC=?, LinebreakTC=?, ParagraphTC=? WHERE WordID=?', upd)
    m.commit()
    m.close()
    print(f'Updated {len(upd)} rows in morphologyLXX.sqlite (TC titles={len(H)}, breaks={len(L)}, paras={len(P)})')

if __name__ == '__main__':
    main()
