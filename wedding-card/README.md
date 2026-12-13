# A5 Sinhala wedding invitation

Edit the `CARD` block at the top of `card.html`, then run:

```bash
node render.js
```

Outputs in `output/`:

| File | Use |
|---|---|
| `wedding-card-A5-print-3mm-bleed.pdf` | Give this to the print shop (154 × 216 mm incl. 3 mm bleed) |
| `wedding-card-A5.pdf` | Exact A5 (148 × 210 mm), home printing |
| `wedding-card-A5-300dpi.png` | Sharing on WhatsApp / Facebook |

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
