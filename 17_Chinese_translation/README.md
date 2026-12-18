# 17 — 七十士譯本繁體中文

本資料夾要做的是這份希臘文的新譯，給現代讀者的繁體中文，最後做成 `ABT-LXX-TC.bible` 和 `ABT-LXX-TC-a.bible`。

做法寫在 [`plan.md`](plan.md)。管線沿用倉庫根目錄的 [`plan_from_translation_to_biblemate.md`](../plan_from_translation_to_biblemate.md)。中文不從英文轉譯，也不抄和合本、和合本修訂版或其他已出版的中文聖經。

`LXX_final_main.csv` 和 `LXX_final_alternate.csv` 現在還是帶 `wl` 標籤的希臘文。譯文會換掉第四欄，書號、章、節保持不變。形態表只用 `21_new_lxx_updates/morphologyLXX.sqlite`（英文對齊審計修正後的最新版）。中文寫進 `InterlinearChinese` 和 `TranslationChinese`。

`names_references/` 只是人名地名的字形參考。那份 tsv 的章節是新教正典的章節，不是七十士譯本的章節。`次經2014.SQLite3` 是另一份譯本，正文和標題都不抄。

## 完成狀態（2026-12-12）

- **譯文與品質：** 全庫 30,336 節（主文 28,861 + 另本 1,475）已依 `plan.md`「適度潤飾」原則譯成現代繁體中文。全庫程式檢查（`checks_tc.py`）：0 缺節、0 簡體字、0 禁詞、全 1,188 章引號「」『』成對無誤。1,000 節獨立語意漂移審查（`workflow_drift_tc.py`）修正 53 處細節（含人名與希臘文異文）。
- **逐詞對齊與審計：** 全庫 30,336 節均經獨立中文↔希臘文逐詞對齊審計（1,000 節抽樣調整 0.63% 片段；其餘 29,336 節調整 0.61% 片段）。
- **已產生與更新的檔案：**
  - `LXX_final_main.csv`（28,861 節）與 `LXX_final_alternate.csv`（1,475 節）
  - `alignment/main.tsv`（488,636 區間）與 `alignment/alternate.tsv`（29,273 區間）
  - `translators_notes/glossary.md`、`translators_notes/notes.tsv`、`book-by-book_notes/*.md`、`names_lxx_tc.tsv`（4,287 筆專名）、`book_names_tc.tsv`（54 卷書名）
  - `ABT-LXX-TC.bible` 與 `ABT-LXX-TC-a.bible`（同步存於 `17_Chinese_translation/` 與 `21_new_lxx_updates/`）
  - `21_new_lxx_updates/morphologyLXX.sqlite`：已填入 `TranslationChinese`、`InterlinearChinese`、`HeadingTC`（1,702 標題）、`LinebreakTC`（9,416 換行）、`ParagraphTC`（514 分段），且原有希臘文與英文各欄（含 `LiteralTranslation`、`RefinedTranslation`）完全未動（0 差異）。
