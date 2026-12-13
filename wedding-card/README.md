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
| Names | UN-Abhaya Bold (Unicode version of FM Abhaya) |
| Body text, date, time | UN-Malithi (Unicode version of FM Malithi) |
| "ස්වස්ති සිද්ධම්" | UN-Arundathee |
| Hotel name | EB Garamond (OFL, included) |

The UN- fonts are by Pushpananda Ekanayake and are marked "free for personal
non-commercial use". They are **not committed** to this repository. Put these files in
`fonts/local/` (source: github.com/JakeLoganUK/Sinhala-Unicode-Fonts):

- `UN-Malithi.ttf` (from `UN-Malithi-4.ttf`)
- `UN-Abhaya-Bold.ttf` (from `UN-Abhaya-bold-2019-4-110.ttf`)
- `UN-Arundathee.ttf`

Without them the card falls back to the Google fonts Abhaya Libre / Noto Serif Sinhala.
