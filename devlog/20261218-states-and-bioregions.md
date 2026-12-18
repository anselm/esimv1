# States and bioregions in one model, and the years to 2300

18 December 2026. Written by Claude (Fable 5.2) in the esimv1 room on canada1, session
`1cc66e9f-2882-4c70-b8d3-6d9d3cf1beb1`. Nothing here is deployed.

## What Anselm asked

> can we start in 1900 and go to 2200 ? you may have to diverge from the world3 model to accomplish this - thats ok,
> i just want to really show deeper time context. [...] for north america i see nature 53 and people 53 - is that
> some kind of % of health? why are both columns the same number? can you please show more concrete numbers [...]

> note to be clear again - this work _is_ non commercial - everything i do ever is always non commercial. so we
> should feel free to use the one earth bioregion information.

> please move forward with a real geographic bioregional model. does feel like there is some tension between
> bioregions and states; in that trade is typically on state boundaries - it may require some careful thinking to
> bridge both models.

> question: do you even have some kind of spatial model of land use? does it matter that say the amazonian basin is
> being converted to farmland or that climate conditions may mean the end of those forests?

## The tidying

- Every world run now goes to 2300: the limits manifest, and the four Earth 2100 paths rerun as `<name>-2300`
  (`esim project run anselm/planet-2100 --variant held --name held-2300 --set 'run.end="2300-01-01"'`, half a
  minute each). `/world` and `/bioregions` run 1900 to 2300.
- The two columns on `/world` were the same number because both were the mean harm of the same cards. The people
  column is now people and years of life per region from the regional model's base run; the other column is the
  cards' score and is labelled as arranged. A bioregion is given to the region of its nearest card, which is rough.
- The map uses One Earth's 185 bioregions. Their shapefile is behind a form; the membership (ecoregion ids per
  bioregion) was read from the site's public JSON by a subagent and is kept, with its corrections, in
  `core/data/events/bioregions/oneearth-bioregions.json` under CC BY-NC with the citation. The licence text names
  the shapefile; applying it to the page data is our reading.

## The bridge between states and bioregions

The unit is the piece: one bioregion inside one state (624). People and farmland are in pieces. A state is the sum of
its pieces and holds industry, services and the border food crosses. A bioregion is the sum of its pieces and holds
cropland and convertible land. Resources and pollution stay world-wide, in the limits family's own two modules,
unchanged. Four new kinds in `core/crates/modules/src/regions.rs`: `regions.states`, `regions.farms`,
`regions.trade`, `regions.people`; they pass state arrays through world tables and yearly per-bioregion arrays as
events. Manifest `core/manifests/w2-regions.js`; project `anselm/world-in-bioregions`, eight variants, 0.6 s a run.

## What the fit found

With World3's constants the regional model had 5.1 billion people and a life of 44 years in 2020. Fitting eleven
constants to each state's record (people, life expectancy; world cropland; 1905 to 2020):

- Fitted to 2000 or 2010 and tested on the years after, the error on people roughly doubled, so the fit in use
  takes the whole record and has no hold-out.
- The pollution sources go to nearly nothing. The record has none of World3's soil and life damage to date.
- Resource stocks of 1, 2 and 10 times World3's fit with costs 15.3, 12.7 and 12.6. The base is 10 times.
- The catch-up term added for poor states was fitted to zero.
- What remains wrong: 6.4 billion people in 2020 against 7.9; life right on average, 6.4 years off per person state
  by state, correlation across states 0.36; Europe far too populous (no ages, no migration).

The base run peaks at 9.9 billion in 2136 and declines to 4.4 billion by 2299 as resources run down. The futures
are decided by the resource stock and by whether a substitute exists.

## The land-use question

Answered in the model as far as it goes: each piece has cropland and convertible land, a state converts its pieces'
land as it needs food, and a bioregion's share under crops is drawn on the globe. What it lacks: a measured cropland
map (HYDE's host refuses automated clients; EarthStat's bucket is gone), grazing, cities, logging, and any effect of
climate on a biome. So it can show the Amazon being converted when Brazil wants food; it cannot show the forest
drying. Joining it to the Earth 2100 warming and the tipping elements is the way to that.

## Not done

Governments that fail. Migration. Trade in anything but food. A guided walk for lay readers. A hold-out.

## Checked

`cargo test` and `esim regress` pass. All runs close their ledgers. `/bioregions` (desktop light, dark) and `/world`
(desktop light) were looked at by screenshot. Tapping the globe and play were not exercised by hand.

## Later the same day: one globe, three fits

Anselm, reading the pages: the globe should be in the run page, not behind a link; `/world` and `/bioregions` should
reduce to one; the colours all turn together ("are they modeled as a single phenomena?"); the colour should be the
bioregion's health, not the people's; "we didn't just stretch out the crash did we?"; the pins were nice.

- The globe is the viewer's `Bioregions.svelte`, tag `<esim-bioregions>`, in the project's run page under the year
  bar. `/bioregions` now lands on `/anselm/world-in-bioregions/base`. `/world` stays as the cards' own page.
- The globe carries the 73 cards as pins (a switch); a pin opens the case and links to its chain on `/world`.
- Its default colour is land left unfarmed, the one thing the model computes per bioregion. Years of life are a
  second choice. The decline is one phenomenon here because every state buys from one world resource stock.
- The crash was not stretched. The base is the fit with ten times World3's stock and peaks in 2136. The two other
  fits are now runs with their own constants: `fit-twice` peaks at 5.8 billion in 2026, `fit-world3` at 8.2 billion
  in 2070 (and has 6.9 billion in 2020, nearer the count than the base). The record cannot choose between them;
  the README now says so first.
- `/anselm` lists 100 projects a page. Next, by his reading: resources held by states, climate on a bioregion's land.

## Night: the pins wired in

Anselm: "lets try do our best to wire the pins in. you may have to do some thinking here. do you need more
fundamental gis data?" and "push live when done".

- `regions.nature` (`core/crates/modules/src/nature.rs`): six stocks per bioregion from 0 to 1 (soil, water, forest,
  sea, wildlife, clean). Each card of `human-impacts.toml` now has `mechanism`, `from`, `years`, `loss`, all guessed
  from memory in one sitting. The build script places each card in the bioregion under its point (`cases.csv`).
  58 are played; 13 are driven by warming, one is a policy shock, one acts elsewhere, and two of the 58 placed at sea
  fall back to the nearest land within 300 km.
- Feedback: `regions.farms` scales a state's harvest by soil·(1 − 0.4·water lost) over its cropland. The other four
  stocks move the health figure only. Health is half the worst of seven figures and half their mean, an arrangement.
- Base run with the cases: 6.34 billion in 2020 against 6.45 without, 4 percent of the harvest lost, health 0.86
  against 0.92. Variants `no-cases` and `levers-2030`. The fit was not redone with the cases in.
- The globe colours by health and the pins by their state in the run (not begun, under way, run its course,
  stopped or mending, not played). A pin's panel shows its stock in its bioregion over the run.
- GIS: not needed for this pass, needed for the next. Without maps of water, forest cover, soils and catches there
  is no general rule, so a bioregion with no card is undamaged. Candidates, none fetched: a land-cover map (MODIS
  or ESA), a runoff and aquifer-stress map (WRI Aqueduct), SoilGrids, Sea Around Us catches, and a cropland map.
