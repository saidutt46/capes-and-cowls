# Data Dictionary — Capes & Cowls

Source: Kaggle `ibrahimqasimi/marvel-dc-comic-characters-database` (CC0-1.0),
file `07_Marvel_DC_Comic_Characters.csv`. A repackaging of the FiveThirtyEight
Marvel/DC data with both publishers combined into one file plus a `publisher`
column.

---

## Raw schema (observed in 02_explore)

23,272 rows × 15 columns.

| Raw column | dtype | Null % | Notes |
|------------|-------|--------|-------|
| `page_id` | int | 0.0 | Wiki page id. Not unique-safe (22,796 unique / 23,272). ID only — never a numeric feature. |
| `name` | str | 0.0 | Character name, e.g. `Spider-Man (Peter Parker)`. **Unique** — no dedup needed. |
| `urlslug` | str | 0.0 | Wiki URL slug. Dropped in cleaning (redundant with name). |
| `ID` | str | 24.8 | Identity status, `" Identity"`-suffixed values. |
| `ALIGN` | str | 14.7 | Alignment, `" Characters"`-suffixed. Has 3 stray `Reformed Criminals`. |
| `EYE` | str | 57.6 | Eye colour, `" Eyes"`-suffixed. |
| `HAIR` | str | 28.1 | Hair colour, `" Hair"`-suffixed. |
| `SEX` | str | 4.2 | `" Characters"`-suffixed. Male/Female + 4 rare non-binary values. |
| `GSM` | str | 99.3 | Gender/sexual minority status, `" Characters"`-suffixed. Very sparse. |
| `ALIVE` | str | 0.0 | `Living`/`Deceased Characters`. |
| `APPEARANCES` | float | 6.2 | Count of appearances. Heavily right-skewed (max ~4043, median small). |
| `FIRST APPEARANCE` | str | 3.8 | **Format differs by publisher** (see below). |
| `Year` | float | 33.1 | Debut year — **Marvel rows only** (15,561 populated, 0 DC). |
| `publisher` | str | 0.0 | `Marvel` (16,376) or `DC` (6,896). This is the universe. |
| `YEAR` | float | 70.7 | Debut year — **DC rows only** (6,827 populated, 0 Marvel). |

### Key quirks driving cleaning
1. **Two mutually-exclusive year columns.** `Year` (Marvel) and `YEAR` (DC) are
   never both populated; 884 rows have neither. → coalesce into one `year`
   (`Year.combine_first(YEAR)`), then drop both. This is the one good idea from
   the `devraai` reference notebook.
2. **`FIRST APPEARANCE` format depends on publisher:**
   - Marvel → `Aug-62` (`%b-%y`; the 2-digit year would misparse as 20xx, so the
     reliable year is the `Year` column, not this string).
   - DC → `1939, May` (full year first).
   We keep `first_appearance` as the raw string for reference and trust the
   Year/YEAR columns for `year`.
3. **Categorical suffixes** to strip: `" Characters"` (ID/ALIGN/SEX/ALIVE/GSM),
   `" Eyes"` (EYE), `" Hair"` (HAIR), `" Identity"` (ID). Neither reference
   notebook did this.
4. **`Reformed Criminals`** (3 rows) in ALIGN → folded into `Neutral`.
5. No `astype(str)`-before-fillna trap (the bug in the Hossein reference notebook
   that turned real NaNs into the literal string `"nan"`).

---

## Cleaned schema (`marvel_dc_clean`)

23,272 rows × 13 columns. Written to `data/processed/marvel_dc_clean.{parquet,csv}`.

| Column | dtype | Null % | Meaning |
|--------|-------|--------|---------|
| `page_id` | Int64 | 0.0 | Wiki page id (identifier only — not a feature). |
| `name` | string | 0.0 | Character name. Unique. |
| `universe` | category | 0.0 | `Marvel` (16,376) or `DC` (6,896). From raw `publisher`. |
| `identity` | category | 24.8 | `Secret` / `Public` / `No Dual` / `Known to Authorities` / `Unknown`. |
| `align` | category | 14.7 | `Good` / `Bad` / `Neutral` (3 `Reformed Criminals` folded into Neutral). |
| `eye` | category | 57.6 | Eye colour, suffix stripped (`Hazel`, `Blue`, …). |
| `hair` | category | 28.1 | Hair colour, suffix stripped (`Brown`, `Black`, …). |
| `sex` | category | 4.2 | `Male` / `Female` / `Other` (4 rare non-binary values folded into Other). |
| `gsm` | category | 99.3 | Gender/sexual-minority status, suffix stripped. Very sparse — keep for niche analysis only. |
| `alive` | category | 0.0 | `Living` / `Deceased`. |
| `appearances` | Int64 | 6.2 | Appearance count. Right-skewed — use a log axis. **Not imputed.** |
| `first_appearance` | string | 3.8 | Raw debut string (per-publisher format). Kept for reference; trust `year` for the year. |
| `year` | Int64 | 3.8 | Debut year, coalesced from raw `Year` (Marvel) + `YEAR` (DC). Range **1935–2013**. **Not imputed.** |

### NaN policy
Missing values are **kept as `<NA>`**, never imputed — especially `year` and
`appearances` (median-imputing a debut year would invent history; this is the
concrete mistake the Hossein reference notebook makes). Downstream charts drop NA
per-axis as needed. Suffix stripping uses pandas `string` dtype so real NaNs never
become the literal string `"nan"` (the other Hossein bug).
