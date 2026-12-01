# Failure Signatures & Truncation Policy

## Failure signatures

| What you see | Cause | Fix |
| --- | --- | --- |
| Avatar or icon squishes into an oval/pill | Flex child shrinking | `flex-shrink: 0` on avatar, icon, and fixed-size boxes |
| Text overflows box instead of wrapping/truncating | Flex/grid child defaults to `min-width: auto` | `min-width: 0` on text column (`minmax(0, 1fr)` in grid) |
| Email or URL runs past edge | No break opportunities in string | `overflow-wrap: anywhere` on that element |
| Trailing action (`•••`, button) pushed off-screen/clipped | Middle column claimed all width | `min-width: 0` on middle column, `flex-shrink: 0` on action |
| Badge wraps onto two lines | Badge allowed to shrink | `white-space: nowrap; flex-shrink: 0` on badge; decide what yields |
| Avatar centered against a 3-line name looks adrift | `align-items: center` on variable-height rows | `align-items: flex-start` once text can wrap |
| Last row sliced mid-glyph at container edge | Fixed height without scroll affordance | Visible scrollbar or fade mask; confirm overflow is intended |
| Long word breaks mid-word in heading | `word-break: break-all` | `overflow-wrap: anywhere` (breaks only when necessary) |
| Wrong initials (`"CI"` for `… Montgomery III`, broken surrogate for `🦊 Fox`) | Naive `.split(' ')[0][0]` | Grapheme clusters via `Intl.Segmenter`; skip suffixes (`Jr`, `Sr`, `II`, `III`); fallback icon |
| Orphaned `—` or blank gap for missing optional field | Unconditional placeholder rendered | Omit the line, or reserve height intentionally |
| `"1 members"`, `"0 member"` | Hardcoded plural | `Intl.PluralRules` or count-specific strings |
| Numbers jitter live or columns misalign | Proportional figures | `font-variant-numeric: tabular-nums` |
| `1284`, `1.2840000001`, `NaN`, `undefined` | Unformatted raw value | `Intl.NumberFormat` with user locale; guard null/NaN |
| Long translated button label overflows | Fixed `width` on button | Content-driven width with `min-width`, never fixed `width` |
| Vietnamese/Thai diacritics clipped top or bottom | Tight `line-height` + `overflow: hidden` | Looser `line-height` or remove clipping |
| Broken-image icon in avatar | Missing `onError` handler | Fall back to initials; `object-fit: cover` for any aspect ratio |
| Truncated text with no way to read full value | `text-overflow: ellipsis` alone | `title` or tooltip, plus full value in detail view |
| Scrolling 1,000 rows stutters | Every row mounted | Virtualize or paginate (name which in Decisions) |
| Raw `<b>`, `&amp;`, or `**bold**` rendered | Wrong escaping layer | Escape once at render; never `dangerouslySetInnerHTML` user data |

## Truncate, wrap, or clamp

Choose per field, never globally:

- **Wrap** text required in full to identify an entity (names, detail-view titles). Two lines is normal; four means the column is too narrow.
- **Truncate at the end** for secondary metadata whose start carries the meaning (role, description, message preview). Always pair with a way to read the full value.
- **Truncate in the middle** when items differ at the *end* (filenames like `Q3-report…v12-final.pdf`, emails sharing a domain, paths, hashes).
- **Clamp** (`-webkit-line-clamp: 2` / `line-clamp-2`) for multi-line card previews so card heights stay predictable.
- **Never truncate** numbers, amounts, dates, or anything users compare. Give them space.
