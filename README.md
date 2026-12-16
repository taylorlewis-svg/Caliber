# Caliber

Personal calorie and nutrient tracker. Open it at https://taylorlewis-svg.github.io/Caliber/ and use Share > Add to Home Screen on iPhone.

Version 0.1. All data is stored on the device (localStorage); use Setup > Save backup to keep a copy.

## Food data

- Search uses the free [USDA FoodData Central](https://fdc.nal.usda.gov/) API (generic, survey and branded foods). The shared `DEMO_KEY` is heavily rate limited, so paste your own free key in Setup.
- Barcodes are looked up in USDA branded foods first, then [Open Food Facts](https://world.openfoodfacts.org/). A barcode that isn't found can be added once as a custom food and will scan from then on.

## Files

- `index.html`: page markup; loads `app.css` and `app.js`.
- `app.js`: the whole app (nutrients, food lookups, screens, actions). Bump `VER`, add a `PATCH` entry and bump the cache name in `sw.js` for each version.
- `app.css`: styles (white and blue).
- `sw.js`: offline support (network first, cache fallback; food API calls are not cached).
- `vendor/zxing.min.js`: barcode decoding ([@zxing/library](https://github.com/zxing-js/library) 0.23, Apache-2.0; see `vendor/zxing-LICENSE.txt`). Loaded only when the scanner opens.
