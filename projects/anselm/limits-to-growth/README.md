# The limits to growth, replayed

In 1972 a team at MIT published *The Limits to Growth*. Its computer model, World3, treated the world as one place
with five things in it that feed each other: people, industry, farmland, a finite stock of resources, and pollution.
In the model's "standard run", where nothing changes course, industry grows through the twentieth century, runs
short of cheap resources early in the twenty-first, and declines, and food and population follow it down.

Many writers today make a similar argument about oil, energy and overshoot. This project asks a narrow question
about it: can a model with these parts, run openly, produce that outcome, and what has to be assumed for it to
happen or not happen?

## What was built

An imitation of World3 in five separate parts of this simulator, each of which only reads what the others publish:

- **Resources.** One finite stock. The less of it is left, the larger the share of industry needed to get more.
- **Industry.** Makes goods in proportion to its capital. What it makes is divided between consumption, farming,
  services and new capital.
- **Farmland.** Food is land times yield, and yield is bought with inputs from industry: fertiliser, machines,
  irrigation.
- **Pollution.** Appears twenty years after it is made, and is absorbed more slowly the more there is.
- **People.** Lives are longer with more food and health services and shorter with pollution. Families are smaller
  as income rises.

It is not World3 itself. It keeps one number for all people where World3 keeps four age groups, and its farmland is
simpler. Its tables were written from memory of the published model and have not been checked against the book.
Eighteen of its constants were then fitted so that it follows World3's standard run, as computed by pyworld3, an
independent open implementation.

## What it shows

**It reproduces the standard run, roughly.** Across ten measures from 1900 to 2100 the imitation stays within
about 6 percent of World3 on average. Goods made per person peak in 2015, food per person falls under what a person
needs in 2039, and the population peaks at 6.5 billion in 2036 and falls to 4.7 billion by 2099. The population is
the weakest match: World3's own standard run peaks earlier and higher, at 7.1 billion in 2027, and falls to 4.0
billion. One number for all people cannot carry the momentum of a young population.

**The real world has already left that path.** Nothing here was fitted to what happened, so the comparison is a
test. In 2023 the model has 6.4 billion people and a life expectancy of 58 years. The world counted 8.1 billion and
73 years. (World3's own standard run has 7.0 billion and 60 years for that year.) Whatever is coming, the standard
run's timing is not it.

**Changing one assumption changes which limit is met, more than whether one is.** Each row is a run:

```esim
table 2050 limits.people=people limits.life_expectancy=life limits.food_per_person=food limits.pollution_index=pollution limits.resources_left=resources
```

```esim
table 2099 limits.people=people limits.life_expectancy=life limits.food_per_person=food limits.pollution_index=pollution limits.resources_left=resources
```

- With **twice or ten times the resources**, industry keeps growing for another twenty years and pollution ends
  the growth instead: it reaches 23 to 28 times its 1970 level by 2050. The population peaks near 7.4 billion in the
  2040s and falls about as far as in the standard run.
- With **a substitute for the finite stock** from 2025, the outcome depends on what the substitute costs. If it
  takes 8 percent of industry to supply everything, the population reaches 9.7 billion in 2099 with lives of 55
  years. If it takes 35 percent, there are 8.2 billion with lives of 41 years, and a third of the goods per person.
  Neither world declines, and neither recovers the life expectancy of 2015. This one number is the
  argument about the net energy of renewables, and the model cannot say which value is right.
- With **the same cheap substitute begun in 1990**, industry grows further, pollution reaches 33 times its 1970
  level by 2099, and the population falls from 9.0 billion in 2072 to 6.5 billion with food short. Solving one
  limit early delivers the world to the next one.
- With **everything at once from 2025** (a cheap substitute, cleaner and more efficient industry, smaller families,
  less reinvestment), there are 9.0 billion people with lives of 75 years in 2099, and pollution stays near its
  1970 level.
- With **efficiency alone from 2025** (a quarter of the resources and pollution per unit of output, half again the
  yield, no substitute), the decline is put off past 2100 but lives shorten to 42 years as industry shrinks.

So the answer to the narrow question is yes: the outcome these writers describe comes out of a model of this kind
without strain. It is also not the only thing that comes out, and what separates the runs is a short list of
assumptions that can be argued about one at a time.

The runs go on to 2300. World3 itself stops at 2100, and the two centuries after add nothing new to the model: in
the standard run the population keeps falling, to 2.9 billion in 2299. The same parts taken apart by place, with a
fit to the record, are in [The world in bioregions and states](/anselm/world-in-bioregions).

## What it leaves out

- **Money, debt and trade.** Industry here divides a physical output by fixed tables. A financial crisis cannot
  happen in it.
- **Climate.** The pollution is a single lingering stock, not carbon dioxide, and it warms nothing. This simulator
  computes warming separately, in the Earth 2100 project, and the two are not joined.
- **Places.** There is one world. Nobody is richer, nearer the sea or better governed than anybody else.
- **Governments.** Nothing can fail except averages. Decline in this model is a smooth worsening, which is the
  best-known weakness of this family as a picture of how societies break.
- **Age.** One population stock cannot carry the momentum that young and old populations have.

## What this page has read

- Meadows, Meadows, Randers and Behrens, *The Limits to Growth* (1972), and the model's documentation, *Dynamics of
  Growth in a Finite World* (1974). Recalled, not opened: the structure and tables here are from memory.
- pyworld3 1.1 by Charles Vanwynsberghe, run on 2026-12-17 to produce the standard run used as the reference. None
  of its code is used.
- Our World in Data, world population and life expectancy, fetched 2026-12-17, as the record.
- Nate Hagens and William Rees, named by Anselm as the writers whose argument prompted this. Nothing of theirs was
  read for this page; the account of their position is not on it for that reason.
