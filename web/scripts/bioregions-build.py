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
_d, (_iy, _ix) = ndimage.distance_transform_edt(country == 0, return_indices=True)
country = np.where((country == 0) & (_d <= 5), country[_iy, _ix], country)      # people on a coast the outline misses belong to the state beside them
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

# One Earth's framework replaces the grouping above when its membership table is present (Anselm, 2026-12-18: the
# work is non-commercial, so use it). The table lists RESOLVE ecoregions by id for each of the 185 bioregions, read
# from oneearth.org's own pages (core/data/events/bioregions/oneearth-bioregions.json; CC BY-NC 4.0, cited below).
# An ecoregion listed under two or three bioregions is divided cell by cell to the nearest of them; the two
# ecoregions listed under none (54, 400) go to the nearest bioregion of their realm.
OE = None; oe_file = root / 'core/data/events/bioregions/oneearth-bioregions.json'
if oe_file.exists() and '--own-grouping' not in sys.argv:
    OE = sorted(json.load(open(oe_file)), key=lambda b: (b['code'][:2], int(b['code'][2:])))
    owners = {}
    for k, b in enumerate(OE):
        for e in b['ecoregions']: owners.setdefault(int(e['eco_id']), []).append(k + 1)
    member = {e: o[0] for e, o in owners.items() if len(o) == 1 and e in info}
    _, _, c1 = stats(member)
    P3 = np.stack(xyz, axis=-1)
    gmap = np.full(eco.shape, -1, np.int32); lutg = np.full(E, -1, np.int32)
    for e, g in member.items(): lutg[e] = g
    gmap = np.where(land, lutg[np.clip(eco, 0, E - 1)], -1)
    for e in sorted(set(info) - set(member) - {0}):
        cand = owners.get(e) or [k + 1 for k, b in enumerate(OE) if b['biogeographic_realm'][:5] == info[e]['REALM'][:5] and np.linalg.norm(c1[k + 1]) > 0] or list(range(1, len(OE) + 1))
        m = (eco == e) & land
        if not m.any(): continue
        gmap[m] = np.array(cand)[np.argmax(P3[m] @ c1[cand].T, axis=1)]
        member[e] = cand[0]
    n = len(OE) + 1; flat = gmap.ravel(); ok = flat >= 0
    cen = np.stack([np.bincount(flat[ok], weights=(v * cell_km2).ravel()[ok], minlength=n) for v in xyz], axis=1); cen /= np.maximum(np.linalg.norm(cen, axis=1, keepdims=True), 1e-12)
    garea = np.bincount(flat[ok], weights=cell_km2.ravel()[ok], minlength=n)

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
    es = sorted([e for e, gg in member.items() if gg == g] if OE is None else [int(e['eco_id']) for e in OE[g - 1]['ecoregions'] if int(e['eco_id']) in info], key=lambda e: -ecoarea[e])
    top = info[es[0]]; a = sum(ecoarea[e] for e in es) if OE is None else float(garea[g])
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
    oe = {} if OE is None else {'code': OE[g - 1]['code'], 'subrealm': OE[g - 1]['subrealm'], 'url': OE[g - 1]['url']}
    regions.append({**oe, 'id': g, 'name': top['ECO_NAME'] if OE is None else OE[g - 1]['name'], 'realm': top['REALM'] if OE is None else OE[g - 1]['realm'], 'biome': max(biomes, key=biomes.get), 'area_km2': round(a), 'people': round(people),
                    'nature': round(nnh, 2), 'life': given['life'][0], 'income': given['income'][0], 'covered': given['life'][1], 'at': [round(la, 2), round(lo, 2)], 'ecoregions': len(es), 'largest': [info[e]['ECO_NAME'] for e in es[:4]], 'countries': who})
img = np.zeros((H, W, 3), np.uint8); gm = np.where(gmap > 0, gmap, 0)
img[..., 0] = gm & 255; img[..., 1] = gm >> 8
Image.fromarray(img).save(out / 'bioregions.png', optimize=True)
json.dump({'grid': [W, H], 'source': ('Grouped by this project from RESOLVE Ecoregions 2017 (Dinerstein et al. 2017, CC BY 4.0)' if OE is None else 'Bioregions: One Earth Bioregions Framework, One Earth. {2023} Los Angeles, CA. oneearth.org (CC BY-NC 4.0, non-commercial use), laid on RESOLVE Ecoregions 2017 (Dinerstein et al. 2017, CC BY 4.0) from the membership on its pages') + '; people from WorldPop 2020 (CC BY 4.0); country outlines from Natural Earth (public domain).',
           'rule': {'gap_cells': GAP, 'small_km2': SMALL, 'reach_km': REACH}, 'regions': regions}, open(out / 'bioregions.json', 'w'), separators=(',', ':'), ensure_ascii=False)
ar = sorted(r['area_km2'] for r in regions)
print(len(regions), 'bioregions from', len(member), 'ecoregions; people placed', round(sum(r['people'] for r in regions) / 1e9, 3), 'of', round(pop.sum() / 1e9, 3), 'billion')
print('area km2: smallest', ar[0], 'median', ar[len(ar) // 2], 'largest', ar[-1], '| under 60,000 km2:', sum(1 for x in ar if x < SMALL))
for r in sorted(regions, key=lambda r: -r['people'])[:8]: print(' ', r['name'], '|', r['biome'], '|', round(r['people'] / 1e6), 'M |', r['nature'], '|', [(c['iso3'], round(100 * c['people'] / max(r['people'], 1))) for c in r['countries'][:4]])
print((out / 'bioregions.png').stat().st_size, (out / 'bioregions.json').stat().st_size)

# ---------------------------------------------------------------------------------------------------------------
# The record folder of the regional model, core/data/events/bioregions: the pieces (a bioregion inside a state), the
# bioregions, and each state's start in 1900 with its record since. Needs the folder of Our World in Data tables as
# the second argument (grapher CSVs with short column names: population, life-expectancy,
# gdp-per-capita-maddison-project-database, cropland-use-over-the-long-term, grazing-land-use-over-the-long-term).
if len(sys.argv) > 2:
    owid = pathlib.Path(sys.argv[2]); rec = root / 'core/data/events/bioregions'; rec.mkdir(parents=True, exist_ok=True)
    # the share of each biome's land that could be farmed: a judgement, stated in the folder's README
    SUIT = {'Temperate Broadleaf & Mixed Forests': 0.5, 'Temperate Grasslands, Savannas & Shrublands': 0.5, 'Tropical & Subtropical Grasslands, Savannas & Shrublands': 0.35,
            'Tropical & Subtropical Moist Broadleaf Forests': 0.3, 'Tropical & Subtropical Dry Broadleaf Forests': 0.4, 'Mediterranean Forests, Woodlands & Scrub': 0.35,
            'Temperate Conifer Forests': 0.15, 'Tropical & Subtropical Coniferous Forests': 0.2, 'Boreal Forests/Taiga': 0.03, 'Tundra': 0.0, 'Deserts & Xeric Shrublands': 0.03,
            'Montane Grasslands & Shrublands': 0.1, 'Flooded Grasslands & Savannas': 0.3, 'Mangroves': 0.1}
    slut = np.zeros(max(info) + 2); 
    for e, r in info.items(): slut[e] = SUIT.get(r['BIOME_NAME'], 0.0)
    farm = np.where(land, slut[np.clip(eco, 0, len(slut) - 1)], 0.0) * cell_km2 * 100.0          # hectares that could be farmed, by cell
    NC = len(countries) + 1
    key = (np.where(gpop > 0, gpop, 0) * NC + country).ravel()
    P = np.bincount(key, weights=pop.ravel()); 
    keyl = (np.where(gmap > 0, gmap, 0) * NC + country).ravel()
    A = np.bincount(keyl, weights=cell_km2.ravel(), minlength=len(P)); F = np.bincount(keyl, weights=farm.ravel(), minlength=len(P))
    n = max(len(P), len(A)); P = np.pad(P, (0, n - len(P))); A = np.pad(A, (0, n - len(A))); F = np.pad(F, (0, n - len(F)))
    code = lambda i: fix.get(countries[i - 1][0], countries[i - 1][0])

    def table(name, col):
        t = {}
        for r in csv.DictReader(open(owid / f'{name}.csv')):
            if len(r['code']) == 3 and r[col] not in ('', None) and int(r['year']) >= 1850: t.setdefault(r['code'], {})[int(r['year'])] = float(r[col])
        return t
    def at(series, y):                                  # the value in a year, on a straight line between the years given
        if not series: return None
        ys = sorted(series)
        if y <= ys[0]: return series[ys[0]] if ys[0] - y <= 15 else None
        if y >= ys[-1]: return series[ys[-1]] if y - ys[-1] <= 5 else None
        for a, b in zip(ys, ys[1:]):
            if a <= y <= b: return series[a] + (series[b] - series[a]) * (y - a) / (b - a)
    people_t, life_t, gdp_t, crop_t, graze_t = table('population', 'population_historical'), table('life-expectancy', 'life_expectancy_0'), table('gdp-per-capita-maddison-project-database', 'gdp_per_capita'), table('cropland-use-over-the-long-term', 'cropland_c'), table('grazing-land-use-over-the-long-term', 'grazing_c')

    pieces, lost = [], 0.0
    for k in np.nonzero((P > 0) | (A > 0))[0]:
        g, c = divmod(int(k), NC)
        if g == 0 or c == 0 or code(c) not in people_t or at(people_t[code(c)], 1900) is None: lost += P[k]; continue
        if P[k] < 1000 and A[k] < 500: lost += P[k]; continue             # slivers along a border
        pieces.append([g, code(c), P[k], A[k], F[k]])
    states = sorted({p[1] for p in pieces}); names = {fix.get(a, a): b for a, b in countries}
    in_state = {s: sum(p[2] for p in pieces if p[1] == s) for s in states}
    # income in 1900: the state's own figure; or its earliest before 1950 carried back at the world's pace; or its neighbours'
    world_gdp = {int(r['year']): float(r['gdp_per_capita']) for r in csv.DictReader(open(owid / 'gdp-per-capita-maddison-project-database.csv')) if r['entity'] == 'World' and r['gdp_per_capita']}
    wg = lambda y: at(world_gdp, y) or world_gdp[min(world_gdp, key=lambda k: abs(k - y))]
    gdp, how = {}, {}
    for s in states:
        t = {y: v for y, v in gdp_t.get(s, {}).items() if 1870 <= y <= 1950}
        if 1900 in t: gdp[s], how[s] = t[1900], 'stated'
        elif t: y = min(t, key=lambda k: abs(k - 1900)); gdp[s], how[s] = t[y] * wg(1900) / wg(y), f'from {y}'
    for s in states:
        if s in gdp: continue
        num = den = 0.0
        for g in {p[0] for p in pieces if p[1] == s}:
            for p in pieces:
                if p[0] == g and p[1] in gdp and how[p[1]] != 'neighbours': num += gdp[p[1]] * p[2]; den += p[2]
        gdp[s], how[s] = (num / den, 'neighbours') if den > 0 else (700.0, 'none')
    with open(rec / 'pieces.csv', 'w') as f:
        f.write('bioregion,state,people_2020,area_km2,farmable_ha\n')
        for p in pieces: f.write(f'{p[0]},{p[1]},{p[2]:.0f},{p[3]:.0f},{p[4]:.0f}\n')
    # each collected case (core/data/events/human-impacts.toml) in the bioregion its point falls in, or the nearest land
    # within 300 km for a case at sea; farther than that it is in no bioregion and regions.nature does not play it
    import tomllib as _toml
    with open(rec / 'cases.csv', 'w') as f:
        f.write('id,bioregion,km_to_land\n')
        for c in _toml.load(open(root / 'core/data/events/human-impacts.toml', 'rb'))['card']:
            r_ = min(H - 1, int((90 - c['at'][0]) / 180 * H)); c_ = min(W - 1, int((c['at'][1] + 180) / 360 * W))
            km = float(dist[r_, c_]) * 11.1; g_ = int(gmap[iy[r_, c_], ix[r_, c_]])
            f.write(f"{c['id']},{g_ if km <= 300 else ''},{km:.0f}\n")
    with open(rec / 'bioregions.csv', 'w') as f:
        f.write('id,name,realm,biome,area_km2,lat,lon\n')
        for r in regions: f.write(f"{r['id']},\"{r['name']}\",{r['realm']},\"{r['biome']}\",{r['area_km2']},{r['at'][0]},{r['at'][1]}\n")
    with open(rec / 'states.csv', 'w') as f:
        f.write('state,name,people_1900,cropland_1900_ha,grazing_1900_ha,income_1900,income_1900_from,people_2020_placed\n')
        for s in states: f.write(f"{s},\"{names.get(s, s)}\",{at(people_t[s], 1900):.0f},{(at(crop_t.get(s), 1900) or 0):.0f},{(at(graze_t.get(s), 1900) or 0):.0f},{gdp[s]:.0f},{how[s]},{in_state[s]:.0f}\n")
    with open(rec / 'record.csv', 'w') as f:
        f.write('state,year,people,life_expectancy,cropland_ha,income\n')
        for s in states:
            for y in list(range(1900, 2021, 5)) + [2023]:
                v = [at(t.get(s), y) for t in (people_t, life_t, crop_t, gdp_t)]
                f.write(f"{s},{y}," + ','.join('' if x is None else f'{x:.5g}' for x in v) + '\n')
    tot = lambda t, y: sum((at(t.get(s), y) or 0) for s in states)
    print(len(pieces), 'pieces of', len({p[0] for p in pieces}), 'bioregions in', len(states), 'states; people left out', round(lost / 1e6, 1), 'million; farmable', round(sum(p[4] for p in pieces) / 1e9, 2), 'billion ha')
    print('1900: people', round(tot(people_t, 1900) / 1e9, 3), 'billion, cropland', round(tot(crop_t, 1900) / 1e9, 3), 'billion ha; income stated for', sum(1 for s in states if how[s] == 'stated'), 'carried back', sum(1 for s in states if how[s].startswith('from')), 'neighbours', sum(1 for s in states if how[s] == 'neighbours'), 'none', sum(1 for s in states if how[s] == 'none'))

# The runs of the regional model (projects/anselm/world-in-bioregions), one file a run: every fifth year, per
# bioregion, the people, years of life, food per person and the share of its land under crops; and the world by year.
import datetime, tomllib
proj = root / 'projects/anselm/world-in-bioregions'
if (proj / 'project.toml').exists():
    year = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).year
    index = []
    area_ha = {r['id']: r['area_km2'] * 100 for r in regions}
    for v in tomllib.load(open(proj / 'project.toml', 'rb')).get('variant', []):
        f = proj / 'runs' / v['name']
        if not (f / 'run.json').exists(): continue
        series = json.load(open(f / 'run.json'))['series']
        world = {}
        for full, short in (('regions.people', 'people'), ('regions.life_expectancy', 'life'), ('regions.food_per_person', 'food'), ('regions.people_short_of_food', 'short'), ('regions.cropland', 'cropland'), ('limits.resources_left', 'resources'), ('limits.pollution_index', 'pollution'), ('regions.food_traded_share', 'traded')):
            by_year = {year(p[0]): p[1] for p in series[full]['points']}
            world[short] = [float(f'{max(by_year.get(y, 0), 0):.4g}') for y in range(1900, 2300)]
        steps, said, states, cases = {}, [], None, {}
        for line in open(f / 'log.jsonl'):
            if '"regions.l' not in line and '"regions.nature"' not in line and '"regions.cases"' not in line and '.crossing"' not in line: continue
            e = json.loads(line); d = e['data']
            if e['topic'] not in ('limits.crossing', 'nature.crossing', 'regions.cases', 'regions.nature', 'regions.land', 'regions.living'): continue
            if e['topic'] in ('limits.crossing', 'nature.crossing'): said.append([d['year'], d['sentence']]); continue
            if e['topic'] == 'regions.cases': cases = {c['id']: c for c in d['cases']}; continue
            if e['topic'] == 'regions.nature' and d['year'] % 5 == 0:
                row = steps.setdefault(d['year'], {})
                row['health'] = dict(zip(d['bioregion'], d['health'])); row['running'] = set(d['running'])
                for k_ in ('soil', 'water', 'forest', 'sea', 'wildlife', 'clean'): row[k_] = dict(zip(d['bioregion'], d[k_]))
                continue
            if e['topic'] == 'regions.nature': continue
            if d['year'] % 5: continue
            for k_, v_ in d.items():
                if isinstance(v_, list): d[k_] = [0 if x is None else x for x in v_]      # a vanishing number is written as null
            row = steps.setdefault(d['year'], {})
            if e['topic'] == 'regions.living':
                row.update(people=dict(zip(d['bioregion'], d['people'])), life=dict(zip(d['bioregion'], d['life_expectancy'])), food=dict(zip(d['bioregion'], d['food_per_person'])))
                row['states'] = dict(zip(d['state'], zip(d['state_people'], d['state_life_expectancy'])))
            else: row.update(crop=dict(zip(d['bioregion'], d['cropland_ha'])), left=dict(zip(d['bioregion'], d['convertible_ha'])), farmable=dict(zip(d['bioregion'], d['farmable_ha'])))
        years = sorted(y for y in steps if 'people' in steps[y]); ids = [r['id'] for r in regions]; said.sort(key=lambda s: s[0])
        out_run = {'id': v['name'], 'title': v.get('title', v['name']), 'run': f"/anselm/world-in-bioregions/{v['name']}", 'first': 1900, 'years': years, 'ids': ids, 'world': world, 'said': said,
                   'people': [[round(steps[y]['people'].get(i, 0)) for i in ids] for y in years],
                   'life': [[round(steps[y]['life'].get(i, 0), 1) for i in ids] for y in years],
                   'food': [[round(steps[y]['food'].get(i, 0)) for i in ids] for y in years],
                   'crop': [[round(min(1, steps[y]['crop'].get(i, 0) / max(area_ha[i], 1)), 3) for i in ids] for y in years],
                   'left': [[round(steps[y]['left'].get(i, 0) / max(steps[y]['farmable'].get(i, 0), 1), 3) if steps[y]['farmable'].get(i, 0) > 0 else None for i in ids] for y in years]}
        if years and 'health' in steps[years[0]]:
            out_run['health'] = [[round(steps[y]['health'].get(i, 1), 3) for i in ids] for y in years]
            # each case this run plays: where, what it draws on, and that stock's level in its bioregion at every step
            out_run['cases'] = {k: {'bioregion': c['bioregion'], 'stock': c['stock'], 'from': c['from'], 'years': c['years'], 'loss': c['loss'], 'lever_at': c['lever_at'] if c['lever_at'] < 3000 else None,
                                    'level': [round(steps[y][c['stock']].get(c['bioregion'], 1), 3) for y in years], 'running': [1 if k in steps[y]['running'] else 0 for y in years]} for k, c in cases.items()}
        json.dump(out_run, open(out / f"places-{v['name']}.json", 'w'), separators=(',', ':'))
        index.append({'id': v['name'], 'title': out_run['title'], 'run': out_run['run']})
        if v['name'] == 'base':        # how the base run stands against each state's record in 2020, for the page and the README
            import csv as _csv
            recs = {(r['state'], int(r['year'])): r for r in _csv.DictReader(open(root / 'core/data/events/bioregions/record.csv'))}
            st = steps[2020]['states']; a = []; b = []; la = []; lb = []; w = []
            for k, (n_, l_) in st.items():
                r = recs.get((k, 2020))
                if r and r['people'] and n_ > 0: a.append(math.log(n_)); b.append(math.log(float(r['people'])))
                if r and r['life_expectancy'] and r['people']: la.append(l_); lb.append(float(r['life_expectancy'])); w.append(float(r['people']))
            la, lb, w = np.array(la), np.array(lb), np.array(w)
            check = {'states': len(a), 'people_log_r': round(float(np.corrcoef(a, b)[0, 1]), 3), 'people_world_model': round(sum(n_ for n_, _ in st.values())), 'people_world_record': round(sum(float(r['people']) for (k, y), r in recs.items() if y == 2020 and r['people'] and k in st)),
                     'life_r': round(float(np.corrcoef(la, lb)[0, 1]), 3), 'life_rms': round(float(np.sqrt(np.average((la - lb) ** 2, weights=w))), 1), 'life_bias': round(float(np.average(la - lb, weights=w)), 1)}
            print('base against the record in 2020:', check)
    json.dump({'runs': index, 'check_2020': check}, open(out / 'places.json', 'w'), separators=(',', ':'))
    print(len(index), 'runs of the regional model;', sum((out / f"places-{r['id']}.json").stat().st_size for r in index) // 1024, 'KB')
