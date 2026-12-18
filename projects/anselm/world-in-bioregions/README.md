# The world in bioregions and states

A bioregion is a stretch of land that shares a climate and a kind of living cover: the Ganges plain, the Congo
basin, the North American prairie. A state is a border, a government and an economy. People live in the first and
are fed, taxed and counted by the second, and the two rarely match. The Ganges plain's 680 million people are
split between India and Bangladesh; China reaches into more than twenty bioregions.

This project is a model of the world from 1900 to 2300 that keeps both. [See it on the globe](/bioregions).

## How the two are joined

The unit is the **piece**: the part of one bioregion that lies inside one state. There are 624 of them.

- People live in pieces and farmland is in pieces.
- A **state** is the sum of its pieces. It holds what states hold: industry, health services, and the border
  across which food is traded. Everyone in a state shares its food and its services.
- A **bioregion** is the sum of its pieces. It holds what land holds: cropland, and the land that could still be
  turned into cropland. Its land is worked by every state that reaches into it.
- Two things belong to the whole world: a finite stock of resources that every state buys at one price, and a
  pollution that lingers.

The rules for how industry grows, how farms turn inputs into food, and how births and deaths follow food and
health are those of World3, the model behind *The Limits to Growth* (1972), applied state by state. Three things
were added: poorer states can catch up, medical knowledge spreads to states that could not have bought it, and
industry cannot produce without people.

## What it starts from and what it is checked against

Each state starts in 1900 with its recorded people, cropland and income. Eleven constants were then fitted so that
the run follows each state's recorded people and life expectancy, and the world's cropland, up to 2020.

After fitting, the base run has 6.4 billion people in 2020 where 7.9 billion were counted, an average life of 73
years where the record has 72, and is 6 years off for the average person when taken state by state. The shortfall
in people is the same fault the one-world version has: one number of people per state, with no ages.

The fit taught two things about the 1972 model:

- **The record shows none of its pollution damage.** In World3 a lingering pollution wears out soil and shortens
  lives. Fitted to what happened, both sources of it go to nearly nothing. The variant that restores them has 2.9
  billion people alive in 2020.
- **The record does not settle how much is in the ground.** Ten times World3's resource stock fits the record best.
  World3's own stock fits it a fifth worse. Both are possible pasts, and they part after 2020.

## What the runs show

Each row is a run. Everything after 2020 is the model running on from its assumptions, not a forecast.

```esim
table 2100 regions.people=people regions.life_expectancy=life regions.people_short_of_food=short_of_food limits.resources_left=resources
```

```esim
table 2200 regions.people=people regions.life_expectancy=life regions.people_short_of_food=short_of_food limits.resources_left=resources
```

The first three runs are three fits to the same record. Each assumes a different resource stock and has its other
constants fitted again. They follow the record to 2020 about equally well and then part by more than a century:

- **Ten times the stock World3 assumed** (the best fit, by a small margin). People rise to 9.9 billion in 2136. Then
  the stock runs low, industry shrinks, and by 2299 there are 4.4 billion people with lives of 29 years.
- **Twice World3's stock** (the second fit, nearly as close). People peak at 5.8 billion in 2026. By 2100 there
  are 5.1 billion with lives of 36 years.
- **World3's own stock** (the third fit, a fifth worse). People peak at 8.2 billion in 2070. By 2100 there are
  6.7 billion with lives of 30 years. In 2020 it has 6.9 billion people, the closest of the three to the 7.9 counted.

So the record to 2020 cannot tell a decline that begins this decade from one that begins next century. The crisis
was not moved later by running the model for longer. It is late in the first run because that fit has ten times
the resources, and whether the world does is the open question.

The remaining runs change one thing in the first:

- **Its resource stock alone cut** to World3's or to twice that, other constants unchanged: the decline is under way
  before 2020, which the record contradicts.
- **A substitute for the resource stock from 2040**, cheap or costly: no decline by 2300. People reach 16 billion
  and lives shorten slowly to 65 years as land runs out.
- **No food crosses a border from 2030**: little changes while there is plenty, and in the decline 2 billion people
  live where food is under the need, against none with trade.
- **Half the convertible land set aside from 2030**: cropland stops at 2.1 billion hectares instead of 2.5, food per
  person in 2100 is a sixth lower, and the peak and decline are much the same.

## The pins: what people did to the land

The globe carries 73 pins. Each is a case of something people did or are doing to a living system: the ploughing
of the southern Plains, the draining of the Aral Sea, the trawling of the Grand Banks. The model plays 58 of them.

Each bioregion has six living stocks, from intact to gone: soil, water, forest, the life of its seas and rivers,
wildlife, and freedom from poison. A case draws one of them down in the bioregion its pin falls in, from a start
year, for a number of years, by a stated share. A stock that nothing is drawing on recovers slowly. Lost soil and
water lower the harvest of the cropland there, and through the harvest reach the people that state feeds.

In the first run the cases take 4 percent of the world's harvest by 2020 and leave 110 million fewer people alive
than the run without them (6.34 billion against 6.45). The land's health, averaged over the land, is 0.86 in 2020
against 0.92 without the cases. Pulling every lever in 2030 changes little, because by then most of the cases
have run their course.

How far to trust this: the cases are written from memory and unchecked, and each one's start, length and size is
a guess. Fifteen are not played, thirteen of them because they are driven by warming, which this model lacks. A
bioregion with no pin is undamaged in the model, because the model has no general rule for water drawn, forest cut
or fish taken. Forest, fisheries, wildlife and poison move the health figure and nothing else.

## What it leaves out

- **Movement.** Nobody migrates, and a piece keeps its 2020 share of its state's people for four centuries.
- **Trade in anything but food**, and money, debt and prices altogether.
- **A map of rivers, forests and catches.** Damage to the land comes only from the pinned cases.
- **Climate.** Nothing here warms, dries a forest or floods a delta. The simulator computes warming in the Earth
  2100 project; the two are not joined.
- **Governments that fail.** Decline is a smooth worsening. A state cannot break.
- **A map of farmland.** A state's cropland of 1900 is laid on its pieces by a proxy, so which bioregion is
  converted first inside a state is a guess. Grazing land, cities and logging are absent.
- **Differences inside a state.** A bioregion's years of life are the average of the states that hold it.

## What this page has read

- One Earth Bioregions Framework, One Earth. {2023} Los Angeles, CA. oneearth.org. CC BY-NC 4.0, non-commercial
  use. The membership was read from its public pages on 2026-12-18.
- RESOLVE Ecoregions 2017 (Dinerstein et al. 2017). WorldPop 2020. Natural Earth.
- Our World in Data tables of population, life expectancy, GDP per person (Maddison Project) and cropland
  (HYDE 3.3), fetched 2026-12-18.
- Meadows et al., *The Limits to Growth* (1972): recalled, not opened.
