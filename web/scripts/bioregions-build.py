"""Write web/public/world/bioregions.png and bioregions.json: the land in bioregions, with who lives in each.

A bioregion here is OUR OWN grouping, made by a stated rule, of the 846 ecoregions of RESOLVE Ecoregions 2017
(Dinerstein et al. 2017, BioScience 67(6):534, CC BY 4.0). It is not One Earth's Bioregions 2023, whose map is
licensed for non-commercial use only. The rule:

  1. Ecoregions of the same realm and the same biome belong together when their land is within GAP cells of each
     other on a 0.1 degree grid (connected patches, across the date line too).
  2. A group smaller than SMALL square kilometres joins the nearest larger group of its realm, whatever its biome,
     if one lies within REACH kilometres; otherwise it stays (remote islands).
  3. A group larger than MAXA square kilometres or holding more than MAXP people is divided, keeping every ecoregion
     whole, into the fewest compact parts that fit (k-means on the ecoregions' centres, weighted by area, started from
     the ecoregions farthest apart, so the result is the same every time).
  4. A group is named for its largest ecoregion.
  5. People in coastal cells the ecoregion map leaves blank are given to the bioregion within NEAR cells.

Inputs, made beforehand with GDAL in a working folder given as the first argument (none is kept in the repository):

  eco_id.tif    gdal_rasterize -a ECO_ID -ot UInt16 -init 65535 -te -180 -90 180 90 -ts 3600 1800 Ecoregions2017.shp
  eco.csv       ogr2ogr -f CSV -select ECO_ID,ECO_NAME,BIOME_NUM,BIOME_NAME,REALM,NNH,NNH_NAME
  country.tif   Natural Earth 50m countries rasterised the same way, value = 1 + the feature's index
  countries.json  [[ADM0_A3, name], ...] in that order
  pop.tif       gdalwarp -r sum to the same grid from WorldPop 2020 1 km (ppp, aggregated; CC BY 4.0)

What the states donate: life expectancy at birth and income per person (World Bank WDI, SP.DYN.LE00.IN and
NY.GNP.PCAP.PP.CD, latest year, CC BY 4.0, the engine's cached answers in core/data/cache) are statistics of states.
A bioregion's value is the mean over the people who live in it of their state's value; `covered` is the share of its
people whose state reports one.

It also writes limits.json: the yearly series and the sentences of every run of projects/anselm/limits-to-growth.

"Nature" is RESOLVE's own protection class of each ecoregion (1 Half Protected, 2 Nature Could Reach Half, 3 Nature
Could Recover, 4 Nature Imperiled), averaged over a group by area. People are apportioned by where they live; a
country's share of a bioregion is the share of the bioregion's people who live inside that country's outline.
"""
import sys, csv, json, math, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None
work = pathlib.Path(sys.argv[1]); root = pathlib.Path(__file__).resolve().parents[2]; out = pathlib.Path(__file__).resolve().parents[1] / 'public/world'
GAP, SMALL, REACH, MAXA, MAXP, NEAR = 3, 60000.0, 1500.0, 1.5e6, 2.0e8, 5

eco = np.array(Image.open(work / 'eco_id.tif')).astype(np.int32); H, W = eco.shape
country = np.array(Image.open(work / 'country.tif')).astype(np.int32)
pop = np.array(Image.open(work / 'pop.tif')).astype(np.float64); pop = np.where(np.isfinite(pop) & (pop > 0), pop, 0.0)
countries = json.load(open(work / 'countries.json'))
lat = 90 - (np.arange(H) + 0.5) * 180 / H; lon = -180 + (np.arange(W) + 0.5) * 360 / W
cell_km2 = (111.32 * 180 / H) ** 2 * np.cos(np.radians(lat))[:, None] * np.ones((1, W))
info = {int(r['ECO_ID']): r for r in csv.DictReader(open(work / 'eco.csv'))}
land = (eco != 65535) & (eco != 0)

# 1. connected patches of one realm and biome
key_of = {e: (r['REALM'], r['BIOME_NAME']) for e, r in info.items() if e != 0}
keys = sorted(set(key_of.values())); kidx = {k: i for i, k in enumerate(keys)}
lut = np.full(max(info) + 2, -1, np.int32)
for e, k in key_of.items(): lut[e] = kidx[k]
kmap = np.where(land, lut[np.clip(eco, 0, len(lut) - 1)], -1)
group_of_eco, groups = {}, []
struct = np.ones((2 * GAP + 1, 2 * GAP + 1), bool)
for ki, k in enumerate(keys):
    m = kmap == ki
    if not m.any(): continue
    wide = np.concatenate([m, m[:, :GAP * 2]], axis=1)                      # the date line: wrap the west edge onto the east
    lab, n = ndimage.label(ndimage.binary_dilation(wide, structure=struct))
    east, west = lab[:, W:], lab[:, :GAP * 2]
    same = {}
    for a, b in set(zip(east[(east > 0) & (west > 0)].tolist(), west[(east > 0) & (west > 0)].tolist())): same[max(a, b)] = min(a, b)
    lab = lab[:, :W]
    for e in np.unique(eco[m]):
        vals = lab[(eco == e) & m]; c = int(np.bincount(vals).argmax())
        while c in same: c = same[c]
        group_of_eco[int(e)] = (ki, c)
ids = {g: i for i, g in enumerate(sorted(set(group_of_eco.values())))}
member = {e: ids[g] for e, g in group_of_eco.items()}

def stats(member):
    lutg = np.full(max(info) + 2, -1, np.int32)
    for e, g in member.items(): lutg[e] = g
    gmap = np.where(land, lutg[np.clip(eco, 0, len(lutg) - 1)], -1)
    n = gmap.max() + 1; flat = gmap.ravel(); ok = flat >= 0
    area = np.bincount(flat[ok], weights=cell_km2.ravel()[ok], minlength=n)
    x = np.cos(np.radians(lat))[:, None] * np.cos(np.radians(lon))[None, :]; y = np.cos(np.radians(lat))[:, None] * np.sin(np.radians(lon))[None, :]
    z = np.sin(np.radians(lat))[:, None] * np.ones((1, W))
    c = np.stack([np.bincount(flat[ok], weights=(v * cell_km2).ravel()[ok], minlength=n) for v in (x, y, z)], axis=1)
    c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-12)
    return gmap, area, c

# 2. small groups join the nearest larger group of their realm
gmap, area, cen = stats(member)
realm = {ids[g]: keys[g[0]][0] for g in ids}
big = [g for g in range(len(area)) if area[g] >= SMALL]
remap = {}
for g in range(len(area)):
    if area[g] >= SMALL or area[g] == 0: continue
    best = None
    for b in big:
        if realm[b] != realm[g]: continue
        d = 6371 * math.acos(max(-1, min(1, float(cen[g] @ cen[b]))))
        if d < REACH and (best is None or d < best[0]): best = (d, b)
    if best: remap[g] = best[1]
member = {e: remap.get(g, g) for e, g in member.items()}

# 3. large or crowded groups are divided along their ecoregions
E = max(info) + 2
ef = np.where(land, eco, 0).ravel()
earea = np.bincount(ef, weights=cell_km2.ravel(), minlength=E); epop = np.bincount(ef, weights=pop.ravel(), minlength=E)
xyz = [np.cos(np.radians(lat))[:, None] * np.cos(np.radians(lon))[None, :], np.cos(np.radians(lat))[:, None] * np.sin(np.radians(lon))[None, :], np.sin(np.radians(lat))[:, None] * np.ones((1, W))]
ecen = np.stack([np.bincount(ef, weights=(v * cell_km2).ravel(), minlength=E) for v in xyz], axis=1)
ecen /= np.maximum(np.linalg.norm(ecen, axis=1, keepdims=True), 1e-12)
nextid = max(member.values()) + 1
for g in sorted(set(member.values())):
    es = sorted(e for e, gg in member.items() if gg == g and earea[e] > 0)
    k = min(len(es), max(math.ceil(sum(earea[e] for e in es) / MAXA), math.ceil(sum(epop[e] for e in es) / MAXP)))
    if k < 2: continue
    P = ecen[es]; w = np.array([earea[e] for e in es])
    seeds = [int(np.argmax(w))]
    while len(seeds) < k: seeds.append(int(np.argmax(np.min(1 - P @ P[seeds].T, axis=1) * np.sqrt(w))))
    C = P[seeds].copy()
    for _ in range(50):
        a = np.argmax(P @ C.T, axis=1)
        for j in range(k):
            if (a == j).any(): c = (P[a == j] * w[a == j, None]).sum(0); C[j] = c / np.linalg.norm(c)
    a = np.argmax(P @ C.T, axis=1)
    for e, j in zip(es, a):
        if j > 0: member[e] = nextid + int(j)
    nextid += k
order = {g: i + 1 for i, g in enumerate(sorted(set(member.values())))}       # 1..N; 0 is no bioregion
member = {e: order[g] for e, g in member.items()}
gmap, area, cen = stats(member)

# 5. people on blank coastal cells go to the bioregion nearby
dist, (iy, ix) = ndimage.distance_transform_edt(gmap <= 0, return_indices=True)
gpop = np.where(gmap > 0, gmap, np.where(dist <= NEAR, gmap[iy, ix], 0))

wdi = {k: json.load(open(root / f'core/data/cache/worldbank-wdi_{code}-latest.json')) for k, code in (('life', 'SP.DYN.LE00.IN'), ('income', 'NY.GNP.PCAP.PP.CD'))}
fix = {'SDS': 'SSD', 'PSX': 'PSE', 'KOS': 'XKX', 'SAH': 'MAR', 'CYN': 'CYP', 'SOL': 'SOM'}      # Natural Earth's own codes to ISO

# the table
regions = []
ecoarea = np.bincount(np.where(land, eco, 0).ravel(), weights=cell_km2.ravel(), minlength=max(info) + 2)
for g in range(1, int(gmap.max()) + 1):
    m = gmap == g
    if not m.any(): continue
    es = sorted([e for e, gg in member.items() if gg == g], key=lambda e: -ecoarea[e])
    top = info[es[0]]; a = sum(ecoarea[e] for e in es)
    nnh = sum(ecoarea[e] * int(info[e]['NNH']) for e in es) / a
    biomes = {}
    for e in es: biomes[info[e]['BIOME_NAME']] = biomes.get(info[e]['BIOME_NAME'], 0) + ecoarea[e]
    mp = gpop == g; people = float(pop[mp].sum())
    by = np.bincount(country[mp], weights=pop[mp], minlength=len(countries) + 1); bya = np.bincount(country[m], weights=cell_km2[m], minlength=len(countries) + 1)
    who = [{'iso3': countries[i - 1][0], 'name': countries[i - 1][1], 'people': round(float(by[i])), 'area_km2': round(float(bya[i]))}
           for i in np.argsort(-(by + bya * 1e-6)) if i > 0 and (by[i] > 0.005 * max(people, 1) or bya[i] > 0.02 * a)][:8]
    given = {}
    for k, table in wdi.items():
        num = den = 0.0
        for i in np.nonzero(by)[0]:
            if i == 0: continue
            v = table.get(fix.get(countries[i - 1][0], countries[i - 1][0]))
            if v and v[1] is not None: num += by[i] * v[1]; den += by[i]
        given[k] = (round(num / den, 1 if k == 'life' else 0), round(den / max(people, 1), 2)) if den > 0.6 * max(people, 1) else (None, 0)   # silent when two fifths of the people have no figure
    la = math.degrees(math.asin(cen[g][2])); lo = math.degrees(math.atan2(cen[g][1], cen[g][0]))
    regions.append({'id': g, 'name': top['ECO_NAME'], 'realm': top['REALM'], 'biome': max(biomes, key=biomes.get), 'area_km2': round(a), 'people': round(people),
                    'nature': round(nnh, 2), 'life': given['life'][0], 'income': given['income'][0], 'covered': given['life'][1], 'at': [round(la, 2), round(lo, 2)], 'ecoregions': len(es), 'largest': [info[e]['ECO_NAME'] for e in es[:4]], 'countries': who})
img = np.zeros((H, W, 3), np.uint8); gm = np.where(gmap > 0, gmap, 0)
img[..., 0] = gm & 255; img[..., 1] = gm >> 8
Image.fromarray(img).save(out / 'bioregions.png', optimize=True)
json.dump({'grid': [W, H], 'source': 'Grouped by this project from RESOLVE Ecoregions 2017 (Dinerstein et al. 2017, CC BY 4.0); people from WorldPop 2020 (CC BY 4.0); country outlines from Natural Earth (public domain).',
           'rule': {'gap_cells': GAP, 'small_km2': SMALL, 'reach_km': REACH}, 'regions': regions}, open(out / 'bioregions.json', 'w'), separators=(',', ':'), ensure_ascii=False)
ar = sorted(r['area_km2'] for r in regions)
print(len(regions), 'bioregions from', len(member), 'ecoregions; people placed', round(sum(r['people'] for r in regions) / 1e9, 3), 'of', round(pop.sum() / 1e9, 3), 'billion')
print('area km2: smallest', ar[0], 'median', ar[len(ar) // 2], 'largest', ar[-1], '| under 60,000 km2:', sum(1 for x in ar if x < SMALL))
for r in sorted(regions, key=lambda r: -r['people'])[:8]: print(' ', r['name'], '|', r['biome'], '|', round(r['people'] / 1e6), 'M |', r['nature'], '|', [(c['iso3'], round(100 * c['people'] / max(r['people'], 1))) for c in r['countries'][:4]])
print((out / 'bioregions.png').stat().st_size, (out / 'bioregions.json').stat().st_size)

# the runs of the world model, year by year
import datetime, tomllib
proj = root / 'projects/anselm/limits-to-growth'
titles = {v['name']: v.get('title', v['name']) for v in tomllib.load(open(proj / 'project.toml', 'rb')).get('variant', [])}
names = {'limits.people': 'people', 'limits.life_expectancy': 'life', 'limits.food_per_person': 'food', 'limits.industrial_output_per_person': 'goods', 'limits.pollution_index': 'pollution', 'limits.resources_left': 'resources'}
year = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).year
runs = []
for name, title in titles.items():
    f = proj / 'runs' / name
    if not (f / 'run.json').exists(): continue
    series = json.load(open(f / 'run.json'))['series']; row = {'id': name, 'title': title, 'run': f'/anselm/limits-to-growth/{name}'}
    for full, short in names.items():
        by_year = {year(p[0]): p[1] for p in series[full]['points']}
        row[short] = [float(f'{by_year[y]:.4g}') for y in range(1900, 2100)]
    row['said'] = [[d['data']['year'], d['data']['sentence']] for d in map(json.loads, open(f / 'log.jsonl')) if d.get('topic') == 'limits.crossing']
    runs.append(row)
json.dump({'first': 1900, 'last': 2099, 'runs': runs}, open(out / 'limits.json', 'w'), separators=(',', ':'))
print(len(runs), 'runs of the world model;', (out / 'limits.json').stat().st_size, 'bytes')
w = sum(r['people'] for r in regions if r['life']); print('life given by states, people-weighted:', round(sum(r['life'] * r['people'] for r in regions if r['life']) / w, 1), 'covering', round(w / 1e9, 2), 'billion')
