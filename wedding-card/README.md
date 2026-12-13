# Sinhala wedding invitation

Edit the `CARD` block at the top of `card.html`, then run:

```bash
node render.js
```

Two card sizes (A4 cut into three), each in `output/<size>/`:

| Size | How it comes from A4 |
|---|---|
| 99 × 210 mm | A4 long side ÷ 3 (DL-style) |
| 70 × 297 mm | A4 short side ÷ 3 |

| File | Use |
|---|---|
| `…-print-3mm-bleed.pdf` | Single card for the print shop (3 mm bleed on every side) |
| `….pdf` | Single card, exact size |
| `…-3-on-A4.pdf` | Three cards on one A4 sheet, with cut marks |
| `…-300dpi.png` | Sharing on WhatsApp / Facebook |

Open `card.html?size=99x210` (or `70x297`, `148x210`, …) in a browser to preview any size;
text and flowers adapt to the card size automatically.

## Fonts

| Text | Font |
|---|---|
| Bride & groom names | SINHA Samadi 2012 (legacy FM-layout font, see below) |
| All other Sinhala text | Abhaya Libre (Regular from the client's file `fonts/AbhayaLibre-Regular.ttf`; Medium–ExtraBold from Google Fonts) |
| Hotel name, phone number | EB Garamond |

Both are licensed under the SIL Open Font License 1.1 (free for commercial printing).

### SINHA Samadi 2012 (names)

This is a legacy (non-Unicode) font: its Sinhala letters sit on ASCII keys in the FM layout.
`fm-convert.js` converts the Unicode names in `CARD` automatically, so keep typing names in
normal Unicode Sinhala. The font file is "All Rights Reserved" (Harsha Anuradha Gunasekara),
so it is **not committed**: put it at `fonts/local/SinhaSamadi2012.ttf`. Without it the names
fall back to Abhaya Libre.
