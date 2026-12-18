"""Build data/foods.json, Caliber's offline list of common foods, from USDA FoodData Central.

Download the JSON zips for Foundation, SR Legacy and Survey (FNDDS) from
https://fdc.nal.usda.gov/download-datasets, unzip them, then run:

    python3 tools/build_foods.py foundation.json sr_legacy.json survey.json

Nutrients are stored per 100 g in the order of KEYS (same keys as app.js NUT).
"""
import json, re, sys
from pathlib import Path

KEYS = ['kcal', 'fat', 'sat', 'chol', 'na', 'carb', 'fib', 'sug', 'pro', 'vd', 'ca', 'fe', 'k', 'mg', 'zn', 'va', 'vc', 'b12']
# USDA nutrient id -> (key, factor, is_fallback)
USDA = {1008: ('kcal', 1, 0), 2047: ('kcal', 1, 1), 2048: ('kcal', 1, 1), 1003: ('pro', 1, 0), 1004: ('fat', 1, 0), 1005: ('carb', 1, 0),
        1050: ('carb', 1, 1), 1079: ('fib', 1, 0), 2000: ('sug', 1, 0), 1063: ('sug', 1, 1), 1258: ('sat', 1, 0), 1253: ('chol', 1, 0),
        1093: ('na', 1, 0), 1092: ('k', 1, 0), 1087: ('ca', 1, 0), 1089: ('fe', 1, 0), 1090: ('mg', 1, 0), 1095: ('zn', 1, 0),
        1106: ('va', 1, 0), 1162: ('vc', 1, 0), 1114: ('vd', 1, 0), 1110: ('vd', 0.025, 1), 1178: ('b12', 1, 0)}
SRC = {'Foundation': 0, 'SR Legacy': 1, 'Survey (FNDDS)': 2}


def rnd(v):
    if v <= 0:  # 'carbs by difference' can come out slightly negative
        return 0
    v = float(f'{v:.3g}')
    return int(v) if v == int(v) else v


def nutrients(food):
    out, main = {}, set()
    for fn in food.get('foodNutrients', []):
        nid = (fn.get('nutrient') or {}).get('id')
        amt = fn.get('amount')
        if nid not in USDA or amt is None:
            continue
        key, fac, fb = USDA[nid]
        if fb and key in main:
            continue
        if not fb:
            main.add(key)
        out[key] = amt * fac
    return out


def portions(food):
    res, seen = [], set()
    for p in sorted(food.get('foodPortions', []), key=lambda p: p.get('sequenceNumber') or 99):
        g = p.get('gramWeight') or 0
        if g <= 0:
            continue
        desc = (p.get('portionDescription') or '').strip()
        if not desc or desc.lower().startswith('guideline') or 'not specified' in desc.lower():
            unit = (p.get('measureUnit') or {}).get('name', '')
            if unit in ('RACC',):
                continue
            unit = '' if unit in ('undetermined', '') else unit
            amt = p.get('amount') or p.get('value') or 1
            desc = ' '.join(x for x in [f'{amt:g}', unit, (p.get('modifier') or '').strip()] if x)
            if re.fullmatch(r'[\d.]+\s*\d*', desc) or desc.lower().startswith('guideline') or 'not specified' in desc.lower():
                continue
        desc = re.sub(r'\s+', ' ', desc)
        if desc.lower() in seen:
            continue
        seen.add(desc.lower())
        res.append([desc, rnd(g)])
        if len(res) >= 6:
            break
    return res


def main(paths):
    foods, names = [], set()
    for path in paths:
        data = json.loads(Path(path).read_text())
        for lst in data.values():
            for f in lst:
                n = nutrients(f)
                if not any(n.get(k) for k in ('kcal', 'pro', 'carb', 'fat')):
                    continue
                if 'kcal' not in n:
                    n['kcal'] = 4 * n.get('pro', 0) + 4 * n.get('carb', 0) + 9 * n.get('fat', 0)
                name = re.sub(r'\s+', ' ', f['description']).strip()
                key = name.lower()
                if key in names:
                    continue
                names.add(key)
                foods.append([name, SRC.get(f.get('dataType'), 1), [rnd(n.get(k, 0)) for k in KEYS], portions(f)])
    foods.sort(key=lambda x: x[0].lower())
    out = {'keys': KEYS, 'built': __import__('datetime').date.today().isoformat(), 'sources': [Path(p).name for p in paths], 'foods': foods}
    dest = Path(__file__).resolve().parent.parent / 'data' / 'foods.json'
    dest.write_text(json.dumps(out, separators=(',', ':'), ensure_ascii=False))
    print(f'{len(foods)} foods -> {dest} ({dest.stat().st_size / 1e6:.2f} MB)')


if __name__ == '__main__':
    main(sys.argv[1:])
