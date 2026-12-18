"""Write web/public/world/world.json for the /world page: the cards and the planet's paths.

  cards   core/data/events/human-impacts.toml, as written (every row recalled)
  paths   four runs of the Earth 2100 project (projects/anselm/planet-2100/runs/<variant>): the yearly mean of the
          engine's global warming and carbon dioxide, 2000 to 2099, and the tipping thresholds it crossed.

The planet tier is the engine's own output; the page computes nothing about the planet. Run from the top folder
after the Earth 2100 variants are rerun or the cards change:  python3 web/scripts/world-build.py
"""
import json, tomllib, datetime, pathlib
top = pathlib.Path(__file__).resolve().parents[2]
cards = tomllib.load(open(top / 'core/data/events/human-impacts.toml', 'rb'))['card']

# Cards whose story is over, or decided long ago: shown as history, not played.
PAST = {'plains-dust-bowl', 'grand-banks-cod', 'sea-otters-kelp', 'aral-sea', 'virgin-lands', 'saudi-wheat',
        'lake-victoria-perch', 'four-pests', 'sri-lanka-fertiliser', 'nauru-phosphate', 'australia-introductions',
        'ozone-layer', 'india-vultures', 'yangtze', 'loess-plateau', 'sahel-regreening', 'black-summer',
        'syria-drought', 'china-pork-soy'}
for c in cards:
    c['past'] = c['id'] in PAST
    c['global'] = c['lever'].startswith('Global emissions')

PATHS = [('zero-by-2050', 'Emissions to zero by 2050'), ('falling', 'Emissions falling'),
         ('held', 'Emissions held at the 2024 rate'), ('growing', 'Emissions growing')]
paths = []
for name, title in PATHS:
    run = top / 'projects/anselm/planet-2100/runs' / (name + '-2300')      # the same variant run on to 2300 (--set run.end)
    t, p, tips = {}, {}, []
    for line in open(run / 'log.jsonl'):
        if '"energy.state"' not in line and '"carbon.co2"' not in line and '"tipping.crossing"' not in line: continue
        e = json.loads(line); y = datetime.datetime.fromtimestamp(e['t'], datetime.timezone.utc).year
        if e['topic'] == 'energy.state': t.setdefault(y, []).append(e['data']['gmst_c'])
        elif e['topic'] == 'carbon.co2': p.setdefault(y, []).append(e['data']['ppm'])
        elif e['topic'] == 'tipping.crossing' and e['data'].get('level') == 'central':
            d = e['data']; tips.append({'year': d['year'], 'id': d['id'], 'title': d['title'], 'threshold_c': d['threshold_c'], 'consequence': d['consequence']})
    years = list(range(1900, 2300))
    digest = json.load(open(run / 'run.json'))['log_digest']
    paths.append({'id': name, 'title': title, 'run': f'/anselm/planet-2100/{name}-2300', 'log_digest': digest,
                  'gmst_c': [round(sum(t[y]) / len(t[y]), 3) for y in years],
                  'ppm': [round(sum(p[y]) / len(p[y]), 1) for y in years], 'tipping': tips})
    print(name, digest, 'gmst 2025', paths[-1]['gmst_c'][125], '2299', paths[-1]['gmst_c'][-1], 'ppm 2299', paths[-1]['ppm'][-1], 'tips', len(tips))
out = top / 'web/public/world/world.json'

# The people column of the regions: people and years of life from the base run of the regional model
# (projects/anselm/world-in-bioregions, read by bioregions-build.py into places-base.json). A bioregion belongs to
# the region of the card nearest its centre, which is rough at the edges.
import math
people = None
try:
    bio = json.load(open(top / 'web/public/world/bioregions.json'))['regions']; base = json.load(open(top / 'web/public/world/places-base.json'))
    def near(at):
        d = lambda c: math.acos(max(-1, min(1, math.sin(math.radians(at[0])) * math.sin(math.radians(c['at'][0])) + math.cos(math.radians(at[0])) * math.cos(math.radians(c['at'][0])) * math.cos(math.radians(at[1] - c['at'][1])))))
        return min(cards, key=d)['region']
    where = {r['id']: near(r['at']) for r in bio}
    people = {'years': base['years'], 'run': base['run'], 'regions': {}}
    for name in sorted({c['region'] for c in cards}):
        cols = [k for k, i in enumerate(base['ids']) if where[i] == name]
        n = [sum(row[k] for k in cols) for row in base['people']]
        l = [sum(rp[k] * rl[k] for k in cols) / max(sum(rp[k] for k in cols), 1) for rp, rl in zip(base['people'], base['life'])]
        people['regions'][name] = {'people': [round(x) for x in n], 'life': [round(x, 1) for x in l]}
        print(name, 'people 2020', round(n[24] / 1e6), 'M, life', round(l[24]))
except FileNotFoundError as e: print('no regional run yet:', e)
out.write_text(json.dumps({'first_year': 1900, 'cards': cards, 'paths': paths, 'people': people}, separators=(',', ':'), ensure_ascii=False))
print(len(cards), 'cards,', out.stat().st_size, 'bytes')
