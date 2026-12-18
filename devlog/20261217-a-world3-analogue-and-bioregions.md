# A World3 analogue, and the land in bioregions

17 December 2026. Written by Claude (Fable 5.2) in the esimv1 room on canada1, session
`1cc66e9f-2882-4c70-b8d3-6d9d3cf1beb1`. Nothing here is deployed.

## What Anselm asked

After the conversation on the Hagens and Rees claims (`20261217-rigor-for-the-simplification-claims.md`):

> hmm, the https://en.wikipedia.org/wiki/World3 model is somewhere in the family of what i want to do. i do still want
> to do brute force numerical integration over time. I still do want a geographic visual feel (as we have started). I do
> want to try show impacts over time. [...] i also at the time started to be frustrated with country boundaries and
> wanted to switch to bioregional boundaries instead.

> yes, lets speedrun a world3 analogue and then do a bioregional map - although yes i agree state boundaries influence
> what is donated to bioregions.

> by the way it is worth thinking about how this is shown to the viewer - our audience is lay people - we have to
> convey fairly complex data to them

## The analogue

Five module kinds in `core/crates/modules/src/limits.rs` (`limits.resources`, `.capital`, `.agriculture`,
`.pollution`, `.people`), coupled only on the bus, half-year steps in a fixed order, with a `people` and a `resources`
ledger that close. `obs.table` reports any yearly CSV in a record folder. Manifest `core/manifests/w1-limits-standard.js`,
record `core/data/events/limits/`, project `anselm/limits-to-growth` with nine variants.

- The tables are recalled from the published model and unchecked. Eighteen constants were fitted by least squares to
  the standard run of pyworld3 1.1 (used as an instrument; none of its code or tables is copied). The first fit
  matched eight series to 5.5 percent but had birth and death rates both inflated; the refit includes them (ten
  series, 6.4 percent). The cost is the population: it peaks at 6.5 billion in 2036 where World3 peaks at 7.1 in 2027.
  One stock without ages cannot do better.
- Against the record, which nothing was fitted to: 6.4 billion people in 2023 against 8.1 counted, life expectancy 58
  against 73. World3's own standard run has 7.0 and 60. The standard run is behind what happened.
- A substitute for the finite stock is a parameter with a cost (`renewable_from`, `renewable_max`, `renewable_cost`).
  At 8 percent of industry the world reaches 9.7 billion in 2099; at 35 percent, 8.2 billion with lives of 41 years.
  Begun in 1990 it leads to a pollution crisis instead. That one number is the net-energy argument, and the model
  cannot settle it.
- Not in it: money, trade, climate, places, governments, ages. Decline is smooth. This family stretches and does not
  tear, which is the thing he wants to show; a state as a stock of capacity with a threshold is still the proposal.

## The bioregions

`web/scripts/bioregions-build.py` groups the 846 ecoregions of RESOLVE Ecoregions 2017 (CC BY 4.0) into 227
bioregions by a stated rule (same realm and biome and touching; small ones join a neighbour; large or crowded ones are
divided along ecoregions). One Earth's 185 bioregions were not used: their licence is non-commercial. People come
from WorldPop 2020 (7.97 billion placed). What the states donate is computed by where people live: each bioregion's
states and their shares, and life expectancy and income as the people-weighted mean of the states' World Bank figures.
The inputs are rasterised with GDAL in a scratch folder (commands in the script's header); the shapefile is not in the
repository. The script needs numpy, scipy and Pillow.

`/bioregions` (`web/src/lib/Bioregions.svelte`) draws them on a globe by a shader that reads the bioregion of each
tenth of a degree from `web/public/world/bioregions.png`, with the states as lines, three colourings (years of life,
state of nature, how many states share it), a year bar over the nine limits runs, and a panel per bioregion.

The weak points:

- The world model has no places. The page shares its change out by one guessed rule: today's reported figure plus the
  model's change since 2023, 1.5 times for the poorest and 0.5 for the richest. In the harsh runs much of Africa sits
  on the rule's floor of 20 years. This is the arranged part and the page says so. The computed version is the limits
  modules run per bioregion with trade between them, which is the next real piece of work.
- A bioregion is named for its largest ecoregion, which can be far from where its people are (a mostly Yemeni region
  is called after Djibouti's shrublands).
- Region ids in the address are positions in the build and change if the rule does.
- 59 of the 227 are remote islands under 60,000 square kilometres.

## For lay readers

What was done: one plain number per place (years of life), sentences from the run under the year bar, the record
drawn beside the model on the run page, variants titled by the assumption they change, and the limits written beside
the claim. Not done: a guided walk through one run, and a single headline comparison across variants as a picture.

## Checked

`cargo test` and `esim regress` pass (37 values, none drifted). All nine runs close both ledgers. The project page,
a run page and `/bioregions` were looked at by screenshot: desktop light and dark, phone light. Tapping the globe and
the play button were not exercised by hand.
