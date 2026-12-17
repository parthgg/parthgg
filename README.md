# Run Furever – Your Run. Their Life.

Creative files for Run Furever (Furever Youth Foundation), Sun 20 Dec 2026, Leisure Valley, Chandigarh.

| Folder | What's in it |
|---|---|
| `banners/` | Event banners, walls, flexes and the gate. Sources (`build*.py`, HTML), assets, and print-ready PDFs in `banners/out/` |
| `bibs/` | Final bib PDFs: 5K (237, split in two parts) and 10K (203), plus number and name lists |
| `reel/` | Shelter reel, v9 and the seated-outro variation |
| `standee/` | Furever Youth Foundation standee, 2.5 × 6 ft |
| `posters/` | Social posters, 1080 × 1350 |
| `prompts/` | Image prompts and campaign guidelines |
| `logos/` | Partner and Run Furever logos |

To rebuild a banner: edit the `buildNN.py` script, run it, then use `node render.js <prefix>` for a preview and `node pdf.js` for true-size PDFs (needs Playwright).
