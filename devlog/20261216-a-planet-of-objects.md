# A planet of objects: thinking about a global, game-like model

16 December 2026. Written by Claude (Fable 5.2) in the esimv1 room, in answer to Anselm. Nothing is built.
This entry records his ask and the proposal given back, so the next session starts from it.

## What he asked

> We have a bunch of simple simulations of narrow issues. I am thinking now of sometning more gamelike and more global.
>
> I am thinking of a macro-scale demo or model to simulate future ecological planetary system behavior - showing
> system knock-on effects of human activity at a planetary level. There are some planetary effects (co2, built
> landscapes) and there are bioregional phenomena such as cutting down mangrove swamps. The larger behaviors should
> be modeled as well as smaller more local.

He wants CO2 and ocean warming, perhaps clathrates and self-amplifying warming, a bottom line per region ("perhaps
just temperature or some sense of animals dying"), and thousands of local stories whose value is the ripple outward
from a human action, showing "how spending down natures machinery is more expensive than simply keeping it". His
examples: warming and El Nino; Peru's anchovy going deeper, then the wildlife, the fishermen and the world economy;
mangrove cutting; Amazon cutting, less rain, coffee, Brazil's hydropower. The stories could be written by hand or
extracted from his article collections with an improved inhaler.

His four concerns: (1) flat map or globe; (2) can people and corporations be shown, "objects floating in space above
the ground connected by lines to the issues"; (3) "choose not to cut down a mangrove forest and play that scenario
out"; (4) many small models, "probably not entirely coupled", or "a planet of objects" connected to each other,
"less about accuracy but rather more mapping to a human intuition about relationships between discrete objects".

## The proposal

**Two tiers.** The planet is computed, and mostly exists: Earth 2100 already has emissions, carbon pools,
temperature, tipping elements with coupling, heatwaves, wild cards and a score per country. It lacks an ocean with
El Nino in it and any sea-surface temperature by place. The local stories are a second tier of objects.

**A story is a card.** A card is a small file: a place, a few things (a mangrove stand, an anchovy stock, a fleet, a
price), the actors who decide, links between things, the levers a player may pull, and which bottom lines it moves.
A thing has a condition from 0 to 1 and, where a real unit is known, the unit. A link has one of a few forms
(proportional, threshold, saturating, delayed), a strength, a delay, a standing (checked, recalled, guess) and a
source sentence. One generic module runs every card.

**Cards never know each other.** They couple only through shared things: the planet's temperature and sea level, an
El Nino index, a commodity price, a country's score. That is the bus pattern the engine already has, and it is what
lets the thousandth card be added without touching the others.

**This is arranged, and says so.** A graph of guessed strengths is the thing `docs/system/honesty.md` warns about.
The answer is the one already in use: every link carries its standing, and a link can be replaced by a computed
module when one exists (thermocline depth for the anchovy, moisture recycling for the Amazon). The graph is the
index of what the world does; the models fill it in over time.

**The board.** A flat equal-area map, tilted, in three bands: the ground with places and ecosystems, the issues
above them, the actors above those, with lines between. A globe hides half the chains that matter (Peru's fishmeal
goes to feed in Asia and Norway, recalled). A second view lays the selected chain out left to right in time.

**Actors.** Kinds of actor by default (shrimp-farm operators, the fishmeal trade, a fisheries ministry). A named
company or person only where a cited source states the link, because an extraction from news will sometimes be wrong
about who did what.

**Play.** A lever is a parameter and a played choice is a variant, which the engine has. Play needs an answer in
well under a second and the public site has no engine on it, so the likely shape is: the planet precomputed for a
few emission paths, the cards run in the browser. Whether the card rules live in Rust, JavaScript or both is the
main open engineering question.

**The cost of spending against keeping.** A ledger per card of what the living system provided each year (storm
protection, nursery habitat, rainfall, catch) beside the one-off gain from spending it.

**Ingestion.** Write ten cards by hand first, because that is how the card format is found. Then the extractor's
job is to propose cards in that format from articles, with the quoted sentence behind every link, merge duplicates,
and leave promotion to a person. The inhaler belongs to another room; nothing here touches it.

## Not checked

Marine methane hydrates: recalled, that Armstrong McKay et al. 2022 did not list them among the core tipping
elements and that assessments treat the release as slow. A literal runaway greenhouse is not expected at these
forcings (recalled, IPCC AR6); what the model can show is amplifying feedback. Biodiversity baselines per region
(Living Planet Index, Biodiversity Intactness Index, IUCN ranges) are recalled as candidates and not looked at.

## Open, his to answer

Whether this is a game with a player and a score, or an explainer that can be played. Whether real company names
appear. Which four cards come first.

## Later the same day: a first catalogue from memory

Anselm, by voice (the transcription was partly garbled): the inhaler "is not really necessary" yet, and "just from
your own memory, think about typical, stereotypical examples that are good examples of human impacts at the macro
scale with consequences and downstream repercussions. That's already good enough because the Claude's LLM memory is
informed by the corpus of human text. So you can use that effectively as a kind of aggregation or search engine
before we go and do real aggregation."

Done: `core/data/events/human-impacts.toml`, 73 cards in eleven regions (five to nine each), each with a place, the
action, kinds of actor, the chain outward, the shared things it would couple through, a lever and the bottom lines.
Every row is recalled; no source was opened. Seven carry a note that the causal claim is disputed. Three are cards
for keeping or repairing (Niger's regreening, the Loess Plateau, the ozone layer). The shared things named most
often are temperature (16 cards), drought, river flow, migration, sea level, carbon, electricity, sea temperature,
food price and El Nino, which is a first list of what the planet tier has to publish. No module reads the file.

Two parts of his message were not understood and are not acted on: a sentence about forgoing "editability", and
"divide them by 11 to each country". The catalogue is by region, not by country.

## The same evening: a first build, at /world

Anselm: "Okay, take a shot at building this. Let's use a globe. That sounds great. Go ahead."

Built, on canada1 only (not deployed):

- `web/src/lib/World.svelte`, route `/world`, linked from the front page. A globe with a pin for each of the 73
  cards, the card's actors as points floating above it on lines, and, when a card is chosen, arcs to the cards it
  shares a made thing with (a price, migration, carbon). A panel shows the chain with a bar per step, the lever, the
  shared things, and with no card chosen two bottom lines for each of the eleven regions (living systems, people).
  Year slider and play, four emission paths, a seed for the El Nino years. The address carries the whole state
  (`?path=&y=&seed=&card=&pulled=id:year,...`).
- `web/src/lib/world/sim.js`: the card rule, run in the page. Harm passes down a chain with a delay per step, heals
  four times slower than it builds, and cards couple only through shared things. A pulled lever winds the action
  down to a fifth over five years. A card whose lever is "Global emissions" has no local lever. Nineteen cards are
  marked history and are not played. Every constant is a guess and the file says so at its head.
- `web/scripts/world-build.py` writes `web/public/world/world.json` from the cards file and from four runs of Earth
  2100 (zero-by-2050, falling, held, growing): yearly warming, carbon dioxide and the central tipping crossings. So
  the planet tier is the engine's output; rerun the script when those runs or the cards change.

Seen in screenshots at desktop light, desktop dark and phone widths, with a card chosen and a lever pulled.

What is weak, plainly:

- The regions come out nearly alike (25 to 35 of 100 on the growing path in 2080) because one rule with the same
  constants drives every card. The bottom lines will not tell regions apart until cards carry their own strengths.
- The engine's runs cross four tipping thresholds in 2019 because the model runs warm (+1.72 in 2025); the page
  repeats that without comment.
- Sea level, drought, storms and El Nino are stand-ins computed in the page from the warming and a seed.
- Cards that share a common thing such as carbon draw ten or more arcs.
- Nothing was clicked by hand in a real browser: the pin picking, the play button and the lever button were not
  exercised, only loaded by address.
