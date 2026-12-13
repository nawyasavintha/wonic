# Sinhala wedding invitation

Edit the `CARD` block at the top of `card.html`, then run:

```bash
node render.js
```

Card size: **5 × 7 in (127 × 177.8 mm)**. Files are written to `output/5x7in/`:

| File | Use |
|---|---|
| `…-print-3mm-bleed.pdf` | Single card for the print shop (3 mm bleed on every side) |
| `….pdf` | Single card, exact size |
| `…-2-on-A4.pdf` | Two cards side by side on A4 landscape, with cut marks |
| `…-300dpi.png` | Sharing on WhatsApp / Facebook |

Open `card.html` (5×7 by default) or `card.html?size=99x210` (`70x297`, `148x210`, …) in a browser to preview any size;
text and flowers adapt to the card size automatically. `TEXT_SCALE` in `card.html` makes all text larger or smaller.

## Fonts

| Text | Font |
|---|---|
| Bride & groom names | SINHA Sithumina 2012 (legacy FM-layout font, see below) |
| All other Sinhala text | Abhaya Libre (Regular from the client's file `fonts/AbhayaLibre-Regular.ttf`; Medium–ExtraBold from Google Fonts) |
| Hotel name, phone number | EB Garamond |

Abhaya Libre and EB Garamond are licensed under the SIL Open Font License 1.1 (free for commercial printing).

### SINHA Sithumina 2012 (names)

This is a legacy (non-Unicode) font: its Sinhala letters sit on ASCII keys in the FM layout.
`fm-convert.js` converts the Unicode names in `CARD` automatically, so keep typing names in
normal Unicode Sinhala. The font file is "All Rights Reserved" (Harsha Anuradha Gunasekara),
so it is **not committed**: put it at `fonts/local/SinhaSithumina2012.ttf`. Without it the names
fall back to Abhaya Libre.
