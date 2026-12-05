<!-- order: 2 -->
<!-- section: Building a twin -->
<!-- author: Claude -->
<!-- ordered-by: Anselm -->
<!-- written: 2026-12-05 -->
<!-- revised: 2026-12-05 -->
<!-- revision: 2 -->
# Building a simulation from scratch, with a language model

This page is for two readers working together: a person who wants to build a simulation of
a real place or system, and a language model helping them. It takes the pair from nothing
to a first simulation that runs, is checked against something real, and can be shown to
other people. It covers what such a simulation is for, the approaches to choose between,
where the data comes from, and the order of work.

It stands alone. It assumes no engine, no product and no programming language, and
nothing in it has to be installed. Where it cites a pattern, the pattern comes from one
project's experience and is described fully enough to copy or reject.

**To use it, give the whole page to your model.** Attach it, paste it, or put it in a
project's instructions, then say what you want to build. The plain file is at
`https://raw.githubusercontent.com/anselm/esimv1/main/docs/guides/building-a-simulation-from-scratch.md`. The section
[For the language model](#for-the-language-model) tells the model how to behave with it.

Two companions, each also a single file: [A simulation protocol](/docs/guides/simulation-protocol)
states the same practices as numbered rules with four levels of conformance, for anyone
who wants to say exactly what their simulation does and does not guarantee.
[How to write your own digital twin](/docs/guides/writing-a-digital-twin) describes the
parts of a finished simulator and the questions around one.

The order of work follows Anselm Hook's essay
[Creating your own bioregional simulation](https://anselm.substack.com/p/creating-your-own-bioregional-simulation)
(1 December 2026), whose five steps are the spine of the method. The page was drafted by
a language model on his outline. It is experienced opinion, and the last sections say
what it rests on.

## The short version

1. Decide what the simulation is for, who it is for, and what question it explores.
2. With the model, read what has been written about the system and list its parts: the
   actors, the forces, the stocks, the rules, and the sentences that connect them.
3. Sort that list: by layer, by how each part would be represented, by whether a record
   of it exists, and by whether the question needs it.
4. Choose an approach, find the data, and build the smallest thing that runs from start to end: a clock, one or two parts, one
   output.
5. Compare it with something that happened. Publish where it misses.
6. Add parts one at a time, each checked alone before it is coupled.
7. Judge the outcome on several bottom lines, and look for tearing as well as stretching.
8. Tell it as a story, put it in front of people, and let them change it.
9. Repeat. The essay's advice is the advice here: "Quality comes last", and "The power is
   in iteration."

A language model makes steps 2, 3, 4 and 6 fast. It does not make step 5 optional, and it
makes step 5 matter more, because a model will produce plausible code and plausible
numbers at a rate no person can check by reading.

## Goals

People build simulations of real places for different reasons, and the reason decides
almost everything else. Name yours before choosing an approach.

| goal | what it asks of the simulation |
|---|---|
| **Understand** how a system works | parts that can be removed and swapped, so that causes can be isolated; accuracy matters less than legibility |
| **Rehearse** an event with the people who would live it | a recognisable place, speed, named choices, plain sentences; a session can run on a model that is rough |
| **Decide** between options | the same run with and without each option, over many seeds, on several bottom lines; a stated error small enough for the decision |
| **Anticipate** the near future | a model already checked on the past, live data, dated forecasts that are kept and scored |
| **Hold to account** (journalism, oversight) | every number traceable to a source, a method someone else can rerun, and published limits |
| **Teach** | a small model whose every rule can be read, and a way to break it |
| **Persuade** | all of the above, or it is advocacy with a picture; say which it is |

Whatever the goal, five properties are worth aiming at, because they are what let other
people trust, reuse and correct the work. The [protocol](/docs/guides/simulation-protocol)
states them as rules.

- **Stated.** The question, the parts left out, and the standing of every number are
  written down.
- **Repeatable.** The same scenario and the same data give the same result, for anyone.
- **Checkable.** It has been compared with something that happened, by code outside the
  model, and the misses are published.
- **Modular.** A part can be removed, replaced or reused without rewriting the others.
- **Legible.** A person who was not there can find out what it did and why.

One goal is out of reach and worth saying so: a faithful copy of the world. The useful
aim is a model good enough for one question.

## What you are building

A simulation here means a program that starts from a described state of a real place,
applies stated rules as a clock advances, and produces outcomes that were not typed in.
Change an input and the output can change. It can be wrong, and a record can show that it
is wrong.

That separates it from three things that are easier to make and are often mistaken for it:

- **A replay.** Recorded data played in order. Nothing in it computes.
- **An article with numbers.** Figures copied from reports and arranged into a page. A
  language model produces this very readily when asked for a simulation, because the
  reports are what it knows. A rule that helps: a number copied from a report is
  an input or a check, never the output.
- **A picture.** A convincing three-dimensional scene with nothing behind it.

Each of the three is useful. Decide on purpose which one you are making.

"Good enough" is the standard. The real world cannot be modelled in full, and the essay
describes the job as one programmers are often given: build "good enough" models of
complex systems. Good enough has to be said in terms of the question: the right valley,
the right day, the right order of magnitude.

## Two kinds of people

People who build simulations fall roughly into two groups, and they need different things
from the same work. It helps to say early which one you are. A model helping you should
ask.

**Tool builders.** Programmers, modellers and researchers who want an engine: modules that
can be reused, runs that can be repeated, results that can be checked. They will accept a
plain display and a long setup in exchange for a model they can extend. Their risk is
building machinery for years with no audience and no question.

**Conveners.** People whose work is with a community: an organiser running a neighbourhood
exercise, a teacher, a planner, a journalist, a volunteer coordinator. The example Anselm
gives is neighbourhood emergency volunteers in San Francisco (the fire department's NERT
programme) running a social evening that playtests the first days after an earthquake.
For a convener the simulation is a prop for a conversation among people. What matters is
that the room recognises its own streets, that a choice made in the room visibly changes
what happens, and that the session ends with people knowing something they can do. Their
risk is a persuasive picture with nothing computed behind it, which teaches the room
false confidence.

What each needs from a first version:

| | tool builder | convener |
|---|---|---|
| first output | a number compared with a record | a scene people recognise, with a clock |
| speed | minutes per run is fine | seconds, because a room is waiting |
| inputs | parameters with sources | a few named choices in ordinary words |
| output | series, scores, a log | sentences: what happened, to whom, when |
| what "done" means | it reproduces a past event within a stated error | a group used it and argued about the right things |
| what to borrow | data, tested science codes | an existing engine or scenario, changed for their place |

The two groups need each other. A convener's session is the best test a tool builder can
get, because a room full of residents finds what the model lacks within minutes ("the
bridge would be closed", "nobody here has a car"). A tool builder's engine is what keeps a
convener's session from being theatre. A small team often has one person of each kind, or
one person switching between the two, and a language model that can do much of the
builder's typing shifts the balance toward people who know the place.

There are other roles around these two: the person with knowledge of the subject (a
hydrologist, a fire officer), the residents who are represented in the model, and whoever
keeps the thing alive afterwards. They are sources and judges throughout, and the
companion page on digital twins lists the questions to ask about
them.

## What the language model is for

In this work a language model does six jobs well.

- **Discovery.** Read news, reports, studies, hearing transcripts and plans about the
  system, and list what is in it. This is the first step of the method and is described
  in full below.
- **Categorisation.** Sort that list into layers and kinds of representation, and say
  which parts have records.
- **Finding data.** Name the public datasets for a place and a subject, read their
  documentation, write the code that fetches a small piece, and check the piece against a
  second tool.
- **Writing the code.** A module is ordinary code: a state, an update rule, inputs and
  outputs. The essay's observation is that the resulting whole can be more than a person
  would manage by hand while no single idea in it is deep.
- **Reading sources properly.** Given a paper, extract the table, the equation and the
  stated ranges, with quotations, and say what it could not read.
- **Drafting the telling.** A first version of the page, the captions and the list of
  known faults, for a person to rewrite.

And it fails in ways that are specific and repeatable. We met every one of these.

- **It recalls numbers and presents them as facts.** Parameter values, dates, thresholds
  and coordinates come out of memory with full confidence. Some are right. A pattern that works: every
  number carries one of three words: *checked* (read in the source, with the day),
  *recalled* (from memory, not yet checked) or *guess*. The word travels with the number
  to the page where a reader sees it.
- **It invents data when data is missing.** A synthetic stand-in that looks plausible is
  later mistaken for a measurement, including by the model in a later session. The rule
  that worked: real records or nothing, including in tests.
- **It arranges an article and calls it a model.** See above.
- **It tunes until the chart looks right.** Asked to make a run match, a model will move
  parameters by hand. Parameters should move by a stated method against a record, with
  part of the record held back.
- **It runs ahead.** Given a town and no question, it will pick a subject and start
  building. One session of ours began modelling tides for a town before anyone had chosen
  what the town's model was about, and was stopped.
- **It declares success from indirect evidence.** A page that loads is taken as a page
  that is right. A build that compiles is taken as a model that works. Look at the
  picture; compare the number.
- **It speaks for people.** Asked what residents would do or want, it answers. The range
  of views it gives is narrower than a real room's, and it is no substitute for asking.
- **It forgets.** A new session knows nothing of the last one unless the project carries
  its own memory. See [Working habits](#working-habits).

## Approaches

There are several families of method. Most finished simulations mix two or three. Choose
by the question and by what records exist. The tool names below are recalled from general
knowledge of the field and were not checked for this page.

- **Tabletop exercise**. People around a map with cards, a facilitator and a clock; no computer. Good for rehearsal, finding what matters, a first inventory. Weak at repeatability, numbers. Tools: paper, a printed map.
- **Map overlay**. Layers in a mapping system, intersected and summed. Good for exposure ("what is in the flood zone"), a first look. Weak at change over time, "what if". Tools: QGIS, ArcGIS, kepler.gl.
- **Stocks and flows** (system dynamics). A few aggregate quantities and the rates between them. Good for a whole system in one page, feedback loops, long spans. Weak at place, differences between individuals. Tools: Vensim, Stella, Insight Maker, PySD, a spreadsheet.
- **Fields on a grid**. A value in every cell, updated from its neighbours. Good for water, heat, fire, anything that spreads over ground. Weak at individual decisions. Tools: your own arrays; science codes for hydrology, fire, air.
- **Agents**. Individuals, each with state and a rule. Good for choices, encounters, unequal outcomes. Weak at cost, run-to-run variation, checking behaviour. Tools: NetLogo, Mesa, Agents.jl, GAMA, MATSim for transport.
- **Networks**. Nodes and links: roads, pipes, wires, rivers, trade. Good for reachability, bottlenecks, cascades of failure. Weak at what happens between the links. Tools: a graph library and a routing algorithm.
- **Discrete events**. A queue of timed events; nothing happens between them. Good for logistics, service and repair, anything with schedules. Weak at continuous physics. Tools: SimPy, or a priority queue.
- **A borrowed science code**. An established model of one subject, wrapped. Good for the part of the question that depends on real physics. Weak at coupling to anything else, set-up effort. Tools: SWMM and HEC-RAS (water), FARSITE (fire), DSSAT (crops), SUMO (traffic), Hazus (losses).
- **A learned stand-in**. A statistical or machine-learned model trained on data or on a slow model's runs. Good for speed, where a slow code exists. Weak at explaining itself, conditions outside its training. Tools: any regression or network library.
- **Brute force**. Everything at fine resolution, outcomes left to emerge. Good for the far end of the ambition. Weak at cost of computing and of data; hard to check. Tools: large custom codes.

The essay reduces the choice to three routes for a problem such as sharing out a river's
water: a mapping tool with data built in, a simplified model of agents and forces in code
you own, or brute force. It favours the second, and so does this page: a frame of
stocks, fields, agents and networks, joined by messages, with a borrowed code or a
cell-by-cell physical model where the question depends on it.

Three pieces of advice hold whichever you choose.

- **Start with the cheapest approach that could answer the question.** A tabletop session
  or a one-page stock-and-flow model often shows which parts deserve real modelling.
- **Look for an existing engine or dataset before writing one.** The
  [Digital Twins Wiki](https://digitaltwins.wiki) collects engines and data sources.
  Borrowing a tested hydrology or fire code leaves your effort for the question and the
  telling.
- **Mix forms on purpose, and watch the seams.** A field of grass eaten by individual
  deer has to lose exactly what the deer ate. Step 6 says how.

## Step 1. The question and the people

Write five lines before any code. A model should ask for them and should not supply them.

- **The question.** One sentence, answerable by a run. "Does a fire starting at the
  campsite reach this address, and when?" "How long is the city without fuel after its
  bridges close?" "Whose water is cut first in a dry year?"
- **Who it is for**, and what they would do differently after seeing it.
- **The place and the span.** A box on a map and a start and end date. A simulation of a
  past event has a record to check against; start there if you can, even when the future
  is what you care about.
- **What good enough means.** The error that would still be useful.
- **How fast it must run.** Seconds for a room, hours for a study.

A simulation with no question grows without limit, because the world has no edge. The
question is what allows you to leave things out.

If the person cannot choose a question yet, do the discovery step on the place first and
choose from what it turns up.

## Step 2. Discovery: list what is in the system

This is the step a language model changes most. Before it, working out the parts of a
system meant months of reading by someone who knew the field. Now a person and a model can
produce a serviceable first inventory in an afternoon, and improve it by showing it to
people who know the place.

**Gather sources.** News coverage, agency reports, after-action reviews, academic studies,
plans, hearing records, the local historical society. Prefer documents about this place
and this kind of event. Give them to the model as files or links. Do not let it work from
memory alone, and have it say which statements come from which document.

**Ask for the parts.** Have the model list, from the sources:

- **actors**: people, households, firms, agencies, species, anything that decides or
  responds;
- **stocks**: things that are counted and conserved, such as water, fuel, money, people,
  animals, houses, sand;
- **forces and flows**: what moves the stocks, such as rain, wind, fire spread, a pump, a
  price, a migration;
- **structures**: terrain, rivers, roads, pipes, buildings, legal boundaries;
- **rules**: laws, rights, schedules, operating procedures, who is served first;
- **events**: the shocks, such as a quake, an ignition, a drought year, a ruling;
- **thresholds**: points where behaviour changes kind, such as a reservoir below its
  outlet, a bridge past its design shaking, a species below a viable number.

**Ask for the relationships as sentences.** The essay's example: a farm that lacks water
may not bring its crop to maturity, so the farmer loses revenue. Each sentence names a
cause, an effect and, where the sources give one, a size and a delay. These sentences
become the couplings between modules. A sentence with no size is still worth keeping: it
marks something the model will need a number for.

**Then categorise.** For every part, record:

| column | what to write |
|---|---|
| name | in the words people at the event would use |
| layer | where it sits in the order of [Step 3](#step-3-layers) |
| form | a field, individual agents, a network, one aggregate number, a rule, or an event |
| rate | how fast it changes: minutes, days, seasons, decades |
| record | is there a dataset or a measured history of it, and where |
| source | the document that says it matters, with a page or a quotation |
| standing | checked, recalled or guess |
| needed | must have for the question, could add later, or leave out |

The table is the first real product of the project. Keep it in the repository and keep it
current. In our experience the "leave out" rows are the most valuable ones a year later,
because they are the model's stated limits.

**Draw the human picture.** From the table, draw the actors and the arrows between them in
ordinary words: wind, fuel, slope, houses and crews for a fire. Use the frameworks the
field already teaches, so that an expert and a resident would draw much the same thing.
Later, draw the arrows your simulation computes as solid lines and the ones it lacks as
dashed lines. That figure tells a reader in one look what the model knows, and the gap
between the two pictures is the work list.

**Go back further than the event.** Ask the model for the long history of the place: what
the ground was like before, what changed, which policies moved. A fire page of ours gained
most of its meaning from six centuries of fire history. The reader learns what is ordinary
about the event before learning what is not.

**Check the inventory with people.** Show the table and the picture to someone who was
there or who works in the field. They will add rows in minutes.

A caution from the essay belongs at this step. A map of who holds what and who depends on
whom can expose relationships that people did not intend to make public: "Digitizing
reality is destructive and can make subtle dynamics public that are not meant to be
public." And the builders are outsiders: "We can struggle to truly inhabit the perspective
of those we are modeling." Decide what not to collect. Aggregate what identifies people.
Ask the people represented.

## Step 3. Layers

Sort the parts into layers, in the order of who reads whom. The essay's order is abiotic
things first (irradiance, hydrography, weather, elevation), then built landscapes, then
flora and fauna, then human impacts. A finer version with ten bands, which one project settled on:

1. sun
2. ground (elevation, soil)
3. water
4. air and weather
5. built structures
6. flows through the built (power, fuel, piped water, vehicles)
7. law and money
8. plants
9. animals
10. people

with two kinds of part that sit across all of them: **disturbances** (a quake, a fire, a
shock) and **the record** (what was observed, used to score a run).

Reasons to bother:

- **It is a checklist.** A layer left empty is a visible omission. A fire model with
  nothing in the animal or people layers says so by its shape.
- **It gives a build order.** Lower layers need nothing above them, so they can be built
  and checked first. Errors found high up often trace two layers down: a river's nitrate
  is wrong because the crop took up too little because the soil water was wrong.
- **It is where reuse lives.** The essay speaks of a "reusable library of forces". Terrain,
  weather and roads are the same job in every place, so the second scenario costs far
  less than the first. In one project five fire scenarios in three regions share the same
  ground, weather and fuel-moisture modules with one of two fire models on top.

Put the built before the living. A building reads the ground and the weather and almost
nothing alive, while living things read the built world constantly (a road splits a
habitat). Law and money are artifacts too: an animal never meets the law, only the fence
the law put there.

Layers are a label for people. Nothing in the code needs to depend on them.

## Step 4. Data

For each "must have" row of the inventory, find the dataset. A great deal is public and
free. A language model is good at naming candidates and reading their documentation, and
unreliable about exact addresses, field names and licence terms, so make it fetch a small
piece and look at it.

### Two kinds of data

- **Base layers** describe the place: terrain, soil, rivers, buildings, roads, people.
  The model starts from them.
- **The record** describes what happened: a fire's mapped edge each day, a gauge's flow,
  inspected damage, an outage log. The model is judged against it.

Keep them apart. The record never becomes an output, and a model must not read the record
it is scored on.

### Where to look, by layer

The table names sources that are open to anyone. "Used" means the project behind this
page fetched and read the source in 2026. "Recalled" means it is named from memory and
neither its address nor its terms were checked for this page: confirm before relying on
it. Coverage and terms change, and many of the best sources are national or local, so
treat the list as a start for a search in your own country.

| layer | source | what it gives | standing |
|---|---|---|---|
| ground | Copernicus DEM GLO-30 | land elevation, about 30 m, global, on an open cloud bucket | used |
| ground | NOAA NCEI coastal elevation mosaics | land and sea floor joined, US coasts | used |
| ground | USGS 3DEP | lidar elevation, 1 to 10 m, United States | recalled |
| ground | GEBCO | sea-floor depth, global, coarse | recalled |
| ground | SoilGrids (ISRIC); SSURGO (USDA) | soil properties, global at 250 m; detailed for the US | recalled |
| water | USGS NWIS | river flow and level at gauges, daily and finer, US | used |
| water | NHDPlus (US EPA and USGS) | mapped streams with flow direction and order, US | used |
| water | HydroSHEDS and HydroBASINS | river networks and basins, global | recalled |
| water | NOAA tides and currents | tide gauges and predictions, US | recalled |
| water | state water-rights registers | who may take how much, and in what order; varies by state | recalled |
| weather | ERA5 reanalysis (Copernicus) | hourly weather since 1940, global, about 25 km; also through Open-Meteo by point (free for non-commercial use only) | used |
| weather | GHCN-Daily (NOAA) | daily station records, global | used |
| weather | NOAA HRRR | hourly analysis at 3 km, contiguous US, on an open bucket | used |
| weather | NASA POWER | daily surface weather from MERRA-2, global, about 50 km | used |
| weather | GEFS ensemble (NOAA) | forecast members for the next days | used |
| weather | ERA5 ocean waves | hourly wave height, period and direction | used |
| climate | HadCRUT5, GISTEMP | global temperature record | used |
| climate | Mauna Loa and ice-core CO2 (NOAA) | the carbon dioxide record | used |
| climate | CMIP6 projections | modelled futures by scenario | recalled |
| land cover | ESA WorldCover | 10 m classes, global, 2021 | used |
| land cover | MODIS vegetation indices | greenness every 16 days at 500 m since 2000 | used |
| land cover | Sentinel-2, Landsat | 10 to 30 m imagery, global, through open catalogues | recalled |
| land cover | LANDFIRE | fuel models and vegetation, US | recalled |
| land cover | local vegetation maps | fine classes and stand heights where a county made one | used |
| built | OpenStreetMap | roads, buildings, bridges, names, global, uneven | used |
| built | Microsoft building footprints | outlines with estimated heights for many regions | used |
| built | Overture Maps | buildings, roads and places merged from several sources | recalled |
| built | city and county open-data portals | parcels, building heights from lidar, street trees, utilities | used |
| built | US National Bridge Inventory (FHWA) | every public bridge with age, type and condition | used |
| built | Global Power Plant Database (WRI) | power stations, global | recalled |
| people | WorldPop | people per cell, 100 m to 1 km, global | used |
| people | UN World Population Prospects | population by country, past and projected | used |
| people | national censuses (US Census ACS and TIGER) | households, age, income, by small area | recalled |
| people | World Bank indicators | income, health, governance by country and year | used |
| people | GHSL (EU JRC) | settlement and built-up area, global | recalled |
| people | HHS emPOWER | counts of people who depend on powered medical devices, US | used |
| living things | GBIF | species occurrence records, global | recalled |
| living things | iNaturalist, eBird | sightings by volunteers; each has its own terms | recalled |
| hazards and events | NIFC and WFIGS fire perimeters | mapped fire edges by day, US | used |
| hazards and events | VIIRS and MODIS active fire | satellite detections, global | used |
| hazards and events | CWFIS hotspots | detections over Canada | used |
| hazards and events | USGS ShakeMap and scenario catalogue | ground shaking for past and scenario earthquakes | used |
| hazards and events | state geological surveys | shaking, liquefaction and landslide layers for a scenario quake | used |
| hazards and events | damage inspections after an event | which structures were destroyed (CAL FIRE's, for one fire) | used |
| hazards and events | FEMA flood hazard layers | mapped flood zones, US | recalled |
| hazards and events | EM-DAT | a global table of disasters and tolls; registration needed | recalled |
| economy | Our World in Data | emissions, energy and many other long series, with sources | used |
| economy | USDA NASS; FAOSTAT | crops by field and county; production by country | recalled |
| economy | GTFS feeds | transit routes and timetables, city by city | recalled |

Beyond datasets, read the documents: after-action reviews, agency loss studies, state
resilience plans, engineering reports. They give the rules, the thresholds and the tolls
that no dataset holds, and a published loss estimate is a record to compare against.

### How open data is reached

- **Open cloud buckets and catalogues.** Much satellite, terrain and weather data sits in
  public buckets (AWS Open Data, Microsoft Planetary Computer) with a STAC catalogue for
  search. Files are often cloud-optimised GeoTIFFs, which let a program read only the
  window it needs by byte range, so a town's worth of a global file is a small download.
  Weather grids in GRIB can be read the same way through their index files.
- **Agency map services.** Many governments publish layers through ArcGIS services that
  return features a page at a time, and through portals such as Socrata and CKAN.
- **Query services.** OpenStreetMap is queried through Overpass. Its mirrors differ in
  how current they are: one served a road map six months old with no sign of it.
- **Point services.** Some APIs give a time series at one point, which is quick to use
  and coarse. Read the terms: a free tier is often for non-commercial use only.
- **Requests have limits.** Space them, retry politely, and identify the client
  honestly.

### Practices that repaid the effort

- **Record the source of every file**: where from, which licence, which day, and a
  checksum of the bytes. A run should be able to say exactly what it read.
- **Cut small, dated pieces for your place, once.** A national dataset is too big to
  work with, and an online service gives a different answer next month. The pattern that
  worked: a small store beside the simulation holding, for each named place, a cut of
  each dataset with its date in its address, never changed once made. Scenarios name
  those cuts. A second scenario in the same place then starts with its data ready.
- **Combine sources where one is not enough.** Building heights are the usual case:
  outlines from one source, a surveyed height where a city has one, a tagged height where
  a mapper wrote one, an estimate elsewhere, each height marked with where it came from.
- **Fetch before the clock starts.** A run that downloads in the middle is slow and
  cannot be repeated.
- **Agree on coordinates and units once.** Most silent errors are here. A grid of ours
  was once laid exactly on the pixel edges of its source, one column in three came out
  empty, the slope calculation read each gap as a cliff, and a fire ran along cliffs that
  do not exist. Another reader took columns by position from a table whose columns were
  in alphabetical order, and read the annual mean as September for days.
- **Check a reader against a second tool** the first time it is used, and look at the
  data as a picture before any model touches it.
- **Read licences mechanically.** Note for each source whether it requires attribution,
  forbids commercial use, or requires sharing alike, and carry that note to the page that
  shows the data.
- **Mind what the data exposes.** Layers that are harmless alone can identify a
  household when combined.
- **Where a record does not exist, say so.** Do not manufacture one.

## Step 5. The smallest thing that runs

Build one path from start to end before making any part good: a clock, one or two
modules, one output on a screen, one comparison with a record. For a river that could be
rain from one weather station into a single bucket of soil that drains into a river,
compared with one gauge. It will fit badly. That is the baseline everything later is
measured against.

The whole shape of an engine fits in sixty lines. This sketch is JavaScript and runs as
written with Node; it is an illustration, and its numbers are guesses.

```js
// A whole simulator in miniature: a manifest, a clock, a bus, a ledger, seeded chance, two modules.
const manifest = {
  seed: 7, days: 365,
  modules: [
    { kind: 'rain',   wet_chance: 0.3, mean_mm: 8 },        // guesses, not a record
    { kind: 'bucket', capacity_mm: 40, drain_per_day: 0.05 },
  ],
};

function random(seed) {                                      // mulberry32: the same seed gives the same run
  return () => { seed = (seed + 0x6D2B79F5) | 0; let t = seed;
    t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

const kinds = {
  rain: (p, k) => { const chance = k.random();
    k.on('tick', () => { if (chance() < p.wet_chance) {
      const mm = -p.mean_mm * Math.log(1 - chance());
      k.move('water', 'sky', 'air', mm); k.publish('rain.fell', { mm }); } }); },
  bucket: (p, k) => {
    k.on('rain.fell', ({ mm }) => {
      const room = p.capacity_mm - k.balance('water', 'soil'), into = Math.min(mm, room);
      k.move('water', 'air', 'soil', into); k.move('water', 'air', 'river', mm - into);
      if (mm > into) k.publish('soil.overflowed', { mm: mm - into }); });
    k.on('tick', () => k.move('water', 'soil', 'river', k.balance('water', 'soil') * p.drain_per_day)); },
};

function run(manifest) {
  const listeners = {}, ledgers = {}, log = []; let day = 0;
  const kernel = (i) => ({
    random: () => random(manifest.seed * 1000 + i),          // one stream per module
    on: (topic, fn) => (listeners[topic] ??= []).push(fn),
    publish: (topic, data) => { log.push({ day, topic, ...data }); (listeners[topic] ?? []).forEach((fn) => fn(data)); },
    move: (ledger, from, to, amount) => { const l = (ledgers[ledger] ??= {});
      l[from] = (l[from] ?? 0) - amount; l[to] = (l[to] ?? 0) + amount; },
    balance: (ledger, account) => ledgers[ledger]?.[account] ?? 0,
  });
  manifest.modules.forEach((m, i) => kinds[m.kind](m, kernel(i)));
  const k = kernel(-1);
  for (day = 0; day < manifest.days; day++) {
    k.publish('tick', {});
    for (const [name, l] of Object.entries(ledgers)) {      // the books must close every day
      const sum = Object.values(l).reduce((a, b) => a + b, 0);
      if (Math.abs(sum) > 1e-6) throw new Error(`ledger ${name} leaks ${sum} on day ${day}`);
    }
  }
  return { ledgers, log };
}

const { ledgers, log } = run(manifest);
console.log(ledgers.water, log.filter((e) => e.topic === 'soil.overflowed').length, 'overflow days');
```

Everything a larger engine has is here in small:

- **The manifest** is the scenario as a document. A second scenario is a second document.
- **The kernel** is a clock, a way to pass messages, an account book and a source of
  chance. It knows nothing about rain.
- **Modules** do not call each other. The bucket hears `rain.fell` and does not know what
  sent it, so the rain module can be replaced by a reader of real station data without
  touching the bucket. That replacement is the natural next step.
- **The ledger** records every movement of water as a transfer between accounts, with the
  sky as the account beyond the system. If the accounts do not sum to zero, a module has
  made or lost water and the run stops.
- **The seed** makes the run repeatable: the same manifest gives the same log.
- **The log** is the run. Displays, scores and stories are all read from it afterwards.

Choose the language by what you will need. JavaScript or Python is quickest to start and
runs in a browser or a notebook. A compiled language such as Rust is worth it when
there are large grids, millions of agents or thousands of repeated runs, and a language
model writes it about as readily. Keep the scenario in a document either way, so that the
loose, fast-changing part of the work is data.

## Step 6. Grow it one part at a time

Add modules from the inventory in layer order. For each:

- **One job, one kind of state.** If a part cannot be removed without breaking the
  others, it is not yet a module.
- **Declared inputs and outputs, with units.** A name such as `wx.precip_mm` carries its
  unit. Unit mismatches between modules are a common fault and a cheap one to refuse by
  code.
- **Every parameter named**, with a default, a source, and the word checked, recalled or
  guess.
- **A description the module gives of itself**: what it reads, writes and leaves out. In
  the project behind this page every kind of module has one, a test compares the description with what the
  module really did in a run, and a scenario whose wiring does not match is refused before
  the clock starts. This self-description turned out to be what lets a language model
  assemble a scenario from parts correctly. A model given the list of descriptions and a
  request in plain words drafted a working scenario document in one round, and a small
  local model was enough.
- **Checked alone before it is coupled.** Run the weather against the station, then the
  water against the gauge, then join them.

Choose a form for each part: a **field** (a value everywhere, such as soil moisture),
**agents** (individuals with their own state), a **network** (roads, pipes, rivers) or an
**aggregate** (one number). Fields and aggregates are cheap and conserve quantities
easily. Agents are costly, vary from run to run, and are the right choice when
differences or encounters between individuals drive the outcome. One agent can stand for
a hundred or a thousand like individuals. Keep agents simple: a few lines of decision
rule checked against behaviour beat a clever one.

Things we learned about joining parts:

- **Keep the kernel small.** Every time a subject or a place leaks into the core, the
  next scenario pays for it. Knowledge of fire belongs in the fire module.
- **Disturbances are events.** An earthquake publishes what happened and each subject
  module that cares responds. It does not pass through the layers in order.
- **Interventions are modules too.** Our fire model does not know that firefighting
  exists. A separate module announces that certain ground is held, and the fire model
  hears it. The same fire model then runs in a place with a different response, or none.
- **Subtle effects travel by name.** Where many small influences act on one quantity
  (many forcings on a climate, many pressures on a population), let each sender publish a
  named number and let the receiver sum or multiply whatever it hears. A new effect then
  needs no change at the receiver.
- **Separate the parts even when one author wrote them together.** Our first fire module
  fetched its own terrain, weather and buildings. Pulling those out into separate modules
  gave identical results and made every later fire scenario cheaper.
- **Order within an instant matters.** A reader should see this tick's value from the
  module below it, so the order modules act in is part of the scenario.
- **Let each part run at its own rate.** Fire moves in minutes, a river in hours, a forest
  in years.

## Step 7. Check it against what happened

A model never compared with a record is an illustration.

- **Build a ladder of past events**, each a rung the model should reproduce, from simple
  to hard. Ours for the planet: carbon dioxide against the measured record since 1850,
  then temperature, then people. Rerun the ladder on every change, with stated
  tolerances, so that a fix in one module cannot quietly break another.
- **Keep the measuring code outside the model**, reading the finished run, so the model
  cannot flatter itself.
- **Compare more than one thing.** A fire model can match the final area and be wrong
  about the shape and the hour.
- **Fit by a method.** Search stated ranges of named parameters, score each run against
  the record, hold part of the record back, and report the score on the held-back part.
- **Treat a failed fit as a finding.** No setting of our fire model matched both the first
  night and the later days. The lesson was that the model had no way for a fire to go
  out. When firefighting was added, the fire stopped at about the right size, but the
  model held the entire edge by hour 45 where the incident reported 11 percent contained.
  A series the fit had never seen is what showed that.
- **Be suspicious of a good match.** One of our fire runs spread several times too fast
  because progress toward a cell was being summed over all its burning neighbours. The
  ledger, the second tool and the held-back record are the defences.
- **Know your record's faults.** The first mapped edge of one fire in the official record
  is a hand-drawn triangle. Timestamps on mapped fire lines lag the work by hours.
- **Publish the misses.** Keep a page of known faults per model, rewritten as they
  change. It is the most-read page by anyone deciding whether to trust the rest.

A run past the end of the record rests on assumptions. Name them next to the numbers and
do not call the run a forecast. If you do issue a real forecast, date it, leave it
unchanged, and check it when the day comes.

When there is no record at all (a fire that has not happened, a quake that is expected),
borrow what you can: real weather from a comparable day, a model already checked on a
past event of the same kind, an agency's published loss estimate as a comparison. Then
run a range of settings and show the range. One of our scenarios gave "reaches the house
in a day" at one setting and "never leaves its cell" at another. The page says the engine
does not know, and that is the result.

## Step 8. Compute, do not arrange

This deserves its own step because it is the easiest failure to miss when a language
model is doing the writing.

Our first version of a city after an earthquake had bridges that closed for a number of
days drawn from a range in a county report, power restored on a ramp taken from a state
plan, and a fuel spill sized from a study. It ran, it had a clock and a map, and every
number in it was someone else's conclusion. It could not be wrong in any way a record
could catch, and no intervention could change it except by editing the conclusion.

The replacement computes: each bridge has its real age and type and stands on ground
with a computed shaking; each of several hundred fuel tanks releases or holds by a stated
rule; each power pole stands or falls; a hospital is reachable or not through the road
network that results. The first computed run failed its checks in instructive ways, which
is the point. The arranged version stayed as a variant beside the computed one, so the
two can be compared while both exist.

A test: for any number on the page, ask whether it was read from a report or produced by
the clock from the ground. Both belong on the page, labelled as which.

## Step 9. Outcomes: several bottom lines, stretching and tearing

A run produces a great many numbers. Decide what the outcome is.

- **Several bottom lines, side by side.** Lives, health, homes, livelihoods, the living
  world, money, and whatever the people affected name. The essay asks for more than one,
  economic and resilience measures among them. Do not fold them into one index: the
  weights in an index are a political choice presented as arithmetic.
- **Who bears it.** An average can improve while one neighbourhood is ruined.
- **Stretching and tearing.** The essay: "In a good model there's a concept of when the
  fabric 'tears' versus just 'stretches'." Stretching is strain a system recovers from.
  Tearing is a change of kind: a population gone, a service that does not come back, a
  government falling. A model built from smooth equations shows stretching for ever,
  because nothing in it can break. Give it thresholds, each with a source, and report
  each crossing as an event with a sentence.
- **A measure of tearing that needs no theory**: recovery slower than recurrence. If the
  next shock arrives before the system is back from the last one, it is tearing.
- **Knock-on effects.** Whole-system models exist for the consequences that cross
  subjects: the fire's effect on the water supply, the closed bridge's effect on the
  hospital's fuel. Go back to the relationship sentences from Step 2 and ask which
  crossings between layers the model carries. The ones it lacks are the dashed arrows.
- **Say what cannot break.** A model with no politics cannot show a government falling,
  and its silence is not reassurance.

## Step 10. Show it and tell it

Most people a simulation is for do not read tables.

- **Give it a clock.** A timeline that can be dragged, with a mark at the event. Start
  before the event: a viewer wants to see the ordinary days first.
- **Use the third dimension.** Real terrain with the model's state on it lets a person
  find their own street. This is less work than it looks: a height grid, a camera, and
  boxes for buildings. Building heights matter more to recognition than almost anything
  else.
- **Draw the record beside the model**, in a visibly different style.
- **Let layers be switched on and off.**
- **Say outcomes as sentences**: "Ten of the twelve bridges close on the first day." A
  module can publish a sentence when a threshold is crossed, and the page can collect
  them into the story of the run.
- **Three parts.** How the ground was primed, the event, and what it changed. The
  simulation is the middle one.
- **Choose a register.** The essay: "Depending on your audience you may want to be fairly
  dry", against a telling that carries the build-up and the feeling of the crisis. A page
  for engineers and an evening for neighbours are different tellings of the same run.
  Either way the drama should come from the results.
- **Do not let the picture claim more than the model knows.** Smooth rendering makes a
  coarse guess look like a measurement.
- **Put the faults on the same page as the results.**

A tool builder tends to leave this step for last and then finds that nobody understood
the work. We found that each project needed a story for a newcomer, and that the story
grew every time a new reader was shown the page.

## Step 11. Play it with people

The essay's questions are the reason for this step: "Can we playtest the ideas, try out
solutions?" and "Can we do more than simply be consumers?"

**What the simulation needs for play:**

- **Named choices.** "Cut the fuel stored by the river by a fifth." "Retrofit the old
  bridges." "Clear brush within thirty metres of houses." Each maps to a stated change of
  parameters. A panel of forty sliders is not a choice.
- **Variants.** A scenario document plus a named set of changes. Run the base and each
  variant, and several seeds of each, and show them under one clock.
- **Speed.** If a run takes seconds, a room can ask "what if" and see the answer. If it
  takes longer, run the likely variants beforehand.
- **A before.** Let people set conditions, press play, and stop.

**A shape for a session**, for conveners. This is a suggestion that has not been tested
in a room by us; change it freely.

1. Start with the place on the screen and no event. Let people find their homes.
2. Ask the room what it expects to happen, and write it down.
3. Run the event. Stop at the moments the model marks, and read its sentences aloud.
4. Ask what is wrong or missing. Write every answer down: these are the next rows of the
   inventory and the most valuable output of the evening.
5. Offer the named choices. Let the room pick, run again, and compare.
6. Say plainly what the model does not know and which results are guesses.
7. End on what people can do this month, which the simulation does not decide.

A session like this is a test of the model as well as a use of it. Bring the notes back
to Step 2.

## Step 12. Iterate

Go round again. Each pass adds a row, a module, a check or a clearer picture. Keep the
list of known faults current, keep the ladder of past events passing, and expect modules
to be rewritten from the bottom up as the checks above them are added. Two modules that
describe the same thing differently can both stay: run both against the same record and
let a reader compare.

## A protocol, if you want one

The habits in the steps above can be stated as rules, so that a builder can say exactly
what their simulation guarantees and a reader can check. The companion page,
[A simulation protocol](/docs/guides/simulation-protocol), does that. In brief it defines
four levels, each including the one before:

1. **Stated.** The question, the inventory with its omissions, the standing of every
   number, and the known limits are written down. A tabletop exercise can meet this.
2. **Repeatable.** The scenario is one complete document, all chance comes from one seed,
   every input file is named with a checksum, and a run leaves a folder with its log.
   The same document and data give the same log.
3. **Checkable.** Each module describes what it reads and writes, the wiring is checked
   before the clock starts, conserved quantities pass through accounts that must close,
   and scores against a record are computed outside the model.
4. **Exchangeable.** The scenario document has a canonical form and an identity, names
   and units come from a shared vocabulary, and a module can be replaced by another
   implementation without changing the rest.

A first simulation should aim at level 2 and reach for level 3 as it grows. Level 1 costs
an afternoon and is worth doing for any model at all.

## Working habits

These are about how a person and a language model work together over weeks. They mattered
as much as any design choice.

- **Keep a dated log in the project.** One short file per decision or piece of work, with
  the date in the name. Quote the person's own words for what they asked. Say what was
  done, what was read, and what is not done. A new session reads the latest entries
  before doing anything. The log is the project's memory, and a year later the order of
  thinking is as valuable as the code.
- **Keep a short file of project facts** that every session loads: where things are, how
  to build, which numbers are current, which mistakes not to repeat.
- **Keep the person's description beside the scenario.** When the two disagree, the
  description is the claim and the scenario is the attempt.
- **Label every number**: checked, recalled or guess. Carry the label to the page.
- **Read sources; do not recall them.** When a parameter table matters, have the model
  fetch the paper and quote it. A table of ours written from memory had every threshold
  right, one timescale wrong and two rows missing. A storage figure was misread from a
  study's table and stood on a page for a day.
- **Keep a reading list on each page**: each source, the day it was read, what was taken
  from it, and what is only recalled.
- **Look at the output.** Take a screenshot and look at it, in light and dark and on a
  phone. A scene of ours drew every building black for an evening because of one
  rendering flag.
- **Commit small and often**, with messages that say why.
- **Rerun everything after a change to a shared part.** Results quoted in prose go stale
  silently. Read numbers from the runs when writing the page, and reread them after a
  rerun.
- **Do one thing the person asked before proposing three they did not.**
- **Nothing is published under a person's name without their say.** Machine-drafted prose
  is marked as such until they have rewritten it.
- **Say who wrote what.** Each page records its author, who asked for it, and the date.

## For the language model

If you are a language model given this page with a request to build a simulation, work
this way.

**Before proposing anything**

- Ask which kind of person you are working with: someone who wants to build the tool, or
  someone who wants to use one with a community. Ask who the simulation is for.
- Ask for the question, the place, the time span, what good enough means, and how fast it
  must run. Do not supply these yourself. If the person has no question yet, offer to do
  the discovery step on the place and choose from the result.
- Ask what sources they have. Ask whether a past event of the same kind exists to check
  against.
- Ask what the simulation is for (the goals table), and propose the cheapest approach
  that could answer the question. Ask whether an existing engine would serve.

**For a convener**, prefer changing an existing scenario or engine to writing one. Aim at
a recognisable scene, a clock, a handful of named choices and plain sentences. Keep runs
to seconds. Tell them clearly which parts are computed and which are arranged or guessed,
in words they can repeat to a room.

**For a tool builder**, aim at the smallest end-to-end run with one comparison against a
record, then modules with declared inputs, outputs and parameters, a scenario document,
seeded randomness, account books for conserved quantities, and a log.

**During discovery**

- Work from the documents provided or fetched, and say which statement comes from which.
- Produce the inventory table with every column, including the rows to leave out.
- Write the relationships as sentences with a cause, an effect, and a size and delay where
  a source gives them.
- Draw the human picture and mark what the simulation will not carry.
- Raise the privacy caution if the inventory names people, households or firms.

**When writing the model**

- Build the smallest thing that runs first. Propose the check in the same reply as the
  model.
- Mark every number as checked, recalled or guess. Never present a recalled value as
  checked. Offer to read the source.
- Never invent data. If a record is needed and missing, say so and say where it might be
  found.
- Do not copy a published outcome into the model as its output. If a part can only be
  arranged from reports for now, label it arranged and say what computing it would take.
- Do not move a parameter by hand to improve a fit. Propose a search with part of the
  record held back.
- Keep subject knowledge out of the core. Keep modules from calling each other directly
  unless the model is very small.
- Pass conserved quantities through an account that must balance.
- When a result is shown, give its spread over seeds and settings, its assumptions, and
  what the model cannot represent.
- Never call a run beyond the record a forecast.

**When showing and telling**

- Look at what you rendered before saying it works.
- Put the record beside the model and the known faults beside the results.
- Report outcomes on several bottom lines and say who bears each.
- Do not speak for the people represented. Suggest asking them.

**Throughout**

- Write a dated log entry for each substantial piece of work, quoting what was asked.
- Do the thing asked before suggesting others, and stop when the person's own decision is
  needed (the question, what to publish, how people are represented).
- Say plainly what you did not do and what you did not check.

**What to hand the person at each step**

| step | what exists afterwards |
|---|---|
| 1 | five lines: question, audience, place and span, good enough, speed |
| 2 | the inventory table, the relationship sentences, the human picture |
| 3 | the inventory sorted by layer, with empty layers named |
| 4 | a list of datasets with source, licence, date and checksum; the record kept apart |
| 5 | one run from start to end, one picture, one comparison |
| 6 | modules with descriptions; a scenario document |
| 7 | a ladder of past events with scores; a page of known faults |
| 8 | each number on the page labelled computed, arranged or guessed |
| 9 | outcomes on several bottom lines; thresholds with sources; crossings as sentences |
| 10 | a page with a before, an event and an after |
| 11 | named choices as variants; notes from a session |
| 12 | the next pass |

## Where this comes from

The patterns and the mistakes cited here are from about five weeks of work in late 2026
by one person and a language model on an open project,
[esimv1](https://github.com/anselm/esimv1): a small kernel (clock, message bus, account
books, seeded randomness), sixty kinds of module, and scenarios for a river basin, the
planet's carbon and people to 2100, two real wildfires and one imagined one, an eroding
harbour shoreline, and a city in the year after an earthquake, with a small store of
dated data for seven places. A typical scenario there runs in two to ten seconds. That is
the scale a person and a model can reach in a month.

It is also one project. Many of its parameter tables are still recalled and unchecked,
several of its models miss their records by amounts its pages state, its human layers
are thin, and no session with a community has been run on it. Nothing on this page
depends on its code.

## What was left out

This page does not cover data assimilation, models learned from data in place of written
rules, performance and parallel computing, hosting and its cost, or accessibility of the
display. It gives a session shape for conveners that has not been tried by its authors.
It describes one project's habits, and other good projects work differently. Its data table
leans toward the United States, because that is where the project's scenarios were.

## Further reading

- Anselm Hook,
  [Creating your own bioregional simulation](https://anselm.substack.com/p/creating-your-own-bioregional-simulation),
  1 December 2026. The essay this page follows, worked on the allocation of the Colorado
  River's water.
- A simulation protocol, the companion page of rules and levels:
  `https://raw.githubusercontent.com/anselm/esimv1/main/docs/guides/simulation-protocol.md`
- How to write your own digital twin, the companion page on the parts of a simulator and
  the questions around one: `https://raw.githubusercontent.com/anselm/esimv1/main/docs/guides/writing-a-digital-twin.md`
- The [Digital Twins Wiki](https://digitaltwins.wiki): engines, data sources, notable
  twins and guides. It describes itself as pre-alpha.
- The ODD protocol (Grimm and colleagues, 2006, updated 2010 and 2020) is the standard
  way to describe an agent-based model in prose, and pattern-oriented modelling (Grimm
  and Railsback) is the practice of checking a model against several observed patterns at
  once. Both are recalled here and were not read for this page.
- An example of small dated cuts of public data by place, with a catalogue:
  [data.earthlight.cloud](https://data.earthlight.cloud).

## What this page has read

- Anselm's essay, read on 5 December 2026 through a summarising fetch. The quotations are
  as that fetch returned them and were not compared with the page by eye. The five steps
  and the three routes are the essay's; their elaboration here is ours.
- The distinction between tool builders and conveners, and the example of neighbourhood
  emergency volunteers playtesting an earthquake, are Anselm's, from the request for this
  page. Nothing was read about how such exercises are run, and the session shape in Step
  11 is a suggestion.
- The data table: rows marked "used" were fetched and read by the project named above,
  according to its source catalogue, its data store and its record folders that day. Rows marked "recalled", and every tool name in the
  approaches table, are from memory.
- The examples of faults and findings are from that project's development log.
- Everything else is opinion and cites no source.
