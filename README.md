# ABT-LXX-TC

**Languages:** English ([this file](README.md)) · [繁體中文 (README-TC.md)](README-TC.md)

# ABT-LXX-TC — 同心聖經七十士譯本 (Accord Bible Translation)

**English release note · 繁體中文版說明請讀 [README-TC.md](README-TC.md)**

**Accord Bible Translation — Septuagint, Traditional Chinese (同心聖經七十士譯本, Rahlfs 1935).**
A complete Traditional Chinese translation of the entire Septuagint, made **directly from the
Greek** of Alfred Rahlfs' standard 1935 edition — all 54 books, *including* the deuterocanonical
books — with word-level Greek alignment, 13 types of study notes (**19,162 notes**), section
headings, paragraph and poetic lineation, published as BibleMate `.bible` files for the
[AccordBible](https://accordbible.org) /
[BibleMate AI](https://github.com/eliranwong/biblemate) ecosystem.

**Editions:**
- English: <https://github.com/accordbible/ABT-LXX>
- Traditional Chinese (繁體中文 · 同心聖經七十士譯本): <https://github.com/accordbible/ABT-LXX-TC> *(this repository)*
- Simplified Chinese (简体中文 · 同心圣经七十士译本): <https://github.com/accordbible/ABT-LXX-SC>

**Version 1.1 · 2026-12-26**
**Translation:** Eliran Wong, assisted by multiple AI models
**Source project:** <https://github.com/accordbible/greek-septuagint>
**Full documentation (English):** see the sibling English repo
[ABT-LXX](https://github.com/accordbible/ABT-LXX#readme) — the base-text quality, the naming of
the audited journey, the word-mapping method and the layout method are identical across the three
languages.

## Downloads

| File | What it is | Books / verses | Notes |
| --- | --- | --- | --- |
| [`ABT-LXX-TC.bible`](ABT-LXX-TC.bible) | **Study edition** (recommended): all 54 books in Traditional Chinese with the 13 note types | 54 books · 28,861 verses | 19,162 |
| [`ABT-LXX-TC-a.bible`](ABT-LXX-TC-a.bible) | The alternate Greek texts as their own book set: Joshua A, Judges A, Tobit S, Daniel (Theodotion), Susanna (Th), Bel (Th) | 6 texts · 1,475 verses | 328 |

Load a `.bible` file in the AccordBible app or a BibleMate-compatible reader.

## What makes this edition different

- **Complete, and honest about it.** 28,861 verses in the main text; 1,475 verses of alternate
  Greek readings beside them in their own file, not as footnotes. No verse of the Greek was
  dropped, and no verse was invented. The five verses absent from the source (Exod 25:6, 32:9,
  35:8, 35:15, 40:7) carry notes explaining why.
- **Word-level alignment, verified.** Every Chinese span carries a `<en id="wl…">` tag linking it
  to the exact Greek word it renders (623,693 morphology rows) — the same WordIDs as the English
  edition, so cross-edition comparison and tapping work identically.
- **A Septuagint reading stays a Septuagint reading.** The same three fixed governed choices as
  the English: *this Greek* (a stiff sentence stays when the stiffness is the Greek); *one
  glossary* (ψυχή keeps its own Chinese word, distinct from ζωή; ναός, ἱερόν and ἁγίασμα render
  as three words); *the alternate text is its own text*.
- **Claims, checked (as of 15 Dec 2026).** We state these carefully and welcome correction: we
  believe this project's Chinese editions
  ([ABT-LXX-TC](https://github.com/accordbible/ABT-LXX-TC),
  [ABT-LXX-SC](https://github.com/accordbible/ABT-LXX-SC)) are **the first complete Traditional
  and Simplified Chinese translations of the full Septuagint, made directly from the Greek text.**
  As of December 2026 the nearest comparable project (彭國瑋譯本, <https://bible.ptpnm.org>) has
  published seven LXX books and is ongoing; other online Chinese LXX material is a Chinese
  rendering of Brenton's English or covers only parts of the corpus. We also believe it is **the
  first Septuagint edition in any language carrying a comparable categorized study-note system**
  (19,162 notes in one edition).

## The 13 note types (study edition, ABT-LXX-TC.bible)

8,080 Greek word-study notes ⊕ tap a word in the reader · 4,295 translators' notes ✱ · 663
customs-and-culture 🏛 and 1,082 imagery ❦ notes with modern parallels · 944 grammar ✎ · 575
backstory ⌂ · 483 LXX↔Hebrew differences ⇄ · 477 theological ✧ · 275 patristic ☦ · 289 New
Testament use ✚ · 190 variants ⧖ · 182 units-and-measures ⚖ · 19 versification ⧉ · 1,608 section
summaries. The icon legend is built into the file (Details ▸ Information), in Chinese.

## Studying with the Hebrew

The G ✱ word-study notes quote the Hebrew counterpart of the Greek word byte-exact; the ⇄ notes
report LXX ↔ MT differences verse by verse; the ⧖ notes bring Dead Sea Scrolls and ancient-version
readings behind the Greek; the ✚ notes show how the New Testament cites each passage and whether
it follows the Septuagint or the Hebrew. Via
[BibleMate AI](https://github.com/eliranwong/biblemate) the word tags connect to parallel
morphology, Hebrew and lexicon data.

## v1.1 Lexical & Tag-Alignment Audit (2026-12-26)

An automated lexicon audit scanned all 623,693 Greek-to-Chinese word mappings against **BDAG**
and **LSJ**, flagging only 7 rows (`0.001%`) — all 7 confirmed and applied in `ABT-LXX-TC.bible`
while preserving all 19,162 study notes:

- **Group TC-1 (3 pure `<en id="wl…">` tag-boundary fixes, 0 plain-text changes):** `Exod 2:16`,
  `Exod 3:6`, `Exod 22:15`.
- **Group TC-2 (4 LXX Greek lexical fixes, synchronized with `ABT-LXX v1.1`):** `Gen 8:11`
  (`折下來的橄欖葉` → `橄欖葉小枝`), `Job 20:26` (`無人點燃的` → `無法撲滅的`), `Prov 21:18`
  (`渣滓` → `贖價`), `3 Macc 5:17` (`長久地尊崇眼前的宴飲` → `在眼前的宴飲中長久地受到禮遇`).

Full case-by-case review and before/after diffs:
[`LEXICAL_AUDIT_v1.1.md`](LEXICAL_AUDIT_v1.1.md) ·
[繁體中文 (`LEXICAL_AUDIT_v1.1-TC.md`)](LEXICAL_AUDIT_v1.1-TC.md).

## License

You may freely distribute this edition **digitally** with proper credit and attribution under the license below. For **printed publishing** (or commercial use), please contact Eliran Wong at <support@gospelchurch.org> for permission.

<a href="https://github.com/accordbible/ABT-LXX-TC">Accord Bible Translation - Septuagint</a> © 2026 by <a href="https://github.com/accordbible">Eliran Wong</a> is licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International</a><img src="https://mirrors.creativecommons.org/presskit/icons/cc.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/by.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/nc.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/sa.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;">

See [LICENSE.md](LICENSE.md) for full details. Base text: CATSS/CCAT Septuagint morphology (TLG · CATSS), corrections by James Tauber and David Troidl — full credits in each file's Details ▸ Information.

## How to cite

Eliran Wong, *同心聖經七十士譯本 (Accord Bible Translation — LXX Rahlfs 1935, Traditional Chinese)*,
ABT-LXX-TC, version 1.1, <https://github.com/accordbible/ABT-LXX-TC>
(source: <https://github.com/accordbible/greek-septuagint>).
