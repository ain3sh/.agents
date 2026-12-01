# Worst-Case Catalog

Realistic values that break UI, grouped by data kind. Pick every row that applies to your Phase 1 field map. Always use `example.com`, `example.org`, or `.test` domains so fixtures never point at real inboxes or sites.

## People and names

| Value | Breaks |
| --- | --- |
| `Aleksandra Wiśniewska-Kowalczyk` | Long, hyphenated, diacritics; wraps to two lines with hyphen break |
| `Christopher Alexander Montgomery III` | Suffix breaks naive first + last initials (`CI`) |
| `Konstantin Oberhauser-Wettstein` | Long compound name; overflows single-line rows |
| `Jo` | Two letters; exposes awkward empty column spacing |
| `J` | One letter; single-character initials, tiny click target if name is the link |
| `Ólafur Darri Ólafsson` | Leading accented capital; uppercase/sort logic, initials `ÓÓ` |
| `Đặng Thị Ngọc Hân` | Stacked Vietnamese diacritics; clipped by tight `line-height` + `overflow: hidden` |
| `王秀英` | CJK with no spaces; word-split initials find one word, breaks anywhere |
| `نور الهدى عبد الرحمن` | RTL; punctuation and icons flip wrong without `dir="auto"` |
| `Seán O'Brien-Ó Súilleabháin` | Apostrophe and accents; escaping, initials, search |
| `María José de la Cruz y Fernández` | Lowercase particles; initials `Md`/`MF`, last-name sorting |
| `dana` | All lowercase; initials should still render uppercase |
| `🦊 Fox` | Emoji first; `.charAt(0)` returns a broken half-surrogate (`U+FFFD`) |
| `👩🏽‍💻 Priya` | ZWJ emoji sequence; `.length` is 7+, naive slicing corrupts it |
| `  Sam   Lee ` | Leading, trailing, repeated spaces; empty words in initials |
| *(missing)* | Name omitted, email only; requires clean fallback |

## Emails, URLs, identifiers

Unbreakable strings with no spaces:

| Value | Breaks |
| --- | --- |
| `bartholomew.fitzgerald@northwind-industries-holdings.example.com` | Pushes siblings off the row without `overflow-wrap: anywhere` |
| `a@b.test` | Shortest realistic email; leaves oversized columns looking empty |
| `first.last+billing-notifications@example.com` | Plus-addressing; validation rejecting `+`, end-truncation hiding meaningful tag |
| `ops@sub.department.region.example.test` | Deep subdomains; naive domain extraction |
| `https://example.com/workspaces/acme/projects/q3-launch/docs/9f8e7d6c5b4a?tab=comments&filter=unresolved` | Long URL; end-truncation hides the differing tail |
| `9f8e7d6c-5b4a-4c3d-8e2f-1a0b9c8d7e6f` | UUID; monospace width, middle-truncation candidate |
| `Q3 Board Deck — FINAL (revised) v12 [approved by legal].pdf` | File name; end-truncation hides version and extension |
| `IMG_20250914_183022_HDR_portrait_edited_edited.HEIC` | Unbreakable camera filename with uppercase extension |
| `@a` / `@thisisaverylongusernamethatisallowed` | Handle length extremes |

## Labels, titles, and copy from data

| Value | Breaks |
| --- | --- |
| `Senior Product Design Engineer, Platform Infrastructure` | Long job title wrapping 3+ lines in a secondary slot |
| `Invitation expired 12 days ago` | Long status badge wrapping or squeezing the primary column |
| `Benachrichtigungseinstellungen` | 30-char unbreakable German compound word |
| `Paramètres de confidentialité et de sécurité` | ~30% i18n text expansion over English |
| Twelve tags: `design`, `frontend`, `q3`, `urgent`, `needs-review`, … | Wall of tags needing `+N` overflow collapse |
| Tag `customer-feedback-from-enterprise-onboarding` | Single tag wider than container |
| `Untitled` / `""` / `"   "` | Missing/whitespace title collapsing heading or row height |
| `<script>alert(1)</script>` / `&amp;` / `**bold**` | Escaping; must render literally |
| `Line one\nLine two` | Newline inside a single-line field |
| 2,000-character pasted description | Clamps, "show more", textarea auto-growth |

## Numbers and money

| Value | Breaks |
| --- | --- |
| `0` | Zero state ("0 members", empty progress bar, divide-by-zero %) |
| `1` | Singular pluralization ("1 members", "1 days ago") |
| `1284` | Missing thousands separator (`1,284`) |
| `1000000` | Count badge overflow; needs compact `1M` where exact precision isn't needed |
| `12345678.9` as currency | `$12,345,678.90` overflowing totals columns |
| `-42.5` | Negative sign, color logic, accounting parentheses |
| `0.1 + 0.2` | Raw IEEE float `0.30000000000000004` |
| `142%` / `-3%` | Out-of-bounds progress bars and meters |
| `null` / `undefined` / `NaN` | Rendered literally as text |
| `1.284` (`de-DE`) vs `1,284` (`en-US`) | Hardcoded locale separators |
| Live-updating count (`99` → `100`) | Horizontal jitter without `tabular-nums` |

## Collections

| Value | Breaks |
| --- | --- |
| 0 items | Missing or broken empty state |
| 1 item | Grids looking broken with a single card; "1 of 1" |
| Exactly page size, and page size + 1 | Off-by-one ("Showing 40 of 40", empty page 2) |
| 1,000+ unpaginated items | Scroll/render perf and memory; "Showing 40 of 1,284" copy |
| One item 10× taller than siblings | Grid/masonry rows stretching unevenly |
| Items with identical names | Rows indistinguishable without secondary identifier |

## Time

Use `Intl.RelativeTimeFormat` and `Intl.DateTimeFormat`, never hand-built strings.

| Value | Breaks |
| --- | --- |
| Now | `"0 seconds ago"` instead of `"just now"` |
| 12 days / 11 months / 3 years ago | Relative-time threshold (switch to absolute date after 7 days) |
| Future date | `"-3 days ago"` instead of `"in 3 days"` |
| `1970-01-01` | Zero/epoch timestamp rendered as a real date |
| `2025-12-31T23:30:00-08:00` | Different calendar day in UTC vs local timezone |
| Very long duration (`1,284 hours`) | Missing roll-up to days |

## Images and media

| Value | Breaks |
| --- | --- |
| Avatar URL returning 404 | Broken-image icon instead of initials fallback |
| Missing avatar | Fallback parity (initials, color, exact size) |
| `4000×200` panorama or `200×4000` tall image | Distortion or blown card height without `object-fit: cover` |
| Transparent dark logo in dark mode | Invisible against dark surface |
| Slow-loading image | Layout shift without fixed dimensions or `aspect-ratio` |

## States & environment

**States:** Loading (mismatched skeleton or shifting spinner) · API error (missing state or raw `TypeError`) · Partial data (mixed optional fields misaligning rows) · Every enum status at once (`active`, `invited`, `expired`, `suspended` varying badge widths) · No permission (disabled actions shifting layout) · Current user in list (`"You"` label, blocked self-actions).

**Environment (flip to worst case, then vary):** `320px` container · narrow `280px` sidebar · `2560px` ultrawide (line length, stranded content) · `200%` browser zoom / large root font (fixed heights clipping text) · dark mode (hardcoded colors, invisible borders/logos) · `dir="rtl"` (flipped chevrons, padding, trailing actions) · touch device (hover-only `•••` actions unreachable).
