# Draft post: a data service for simulating places

28 November 2026 (Pacific). Machine-drafted by Claude (Fable 5.2) in the esimv1 session, for Anselm to rewrite.

Anselm's brief: "Write a brief Substack post about the new terrestrial data service. Basically to simulate the
planet the best data is more data. There are many excellent free earth observation datasets - but there are also
many slightly digested data products - or products for specific geographic niches - which could be re-used. We have
a number of specific founding datasets - and will add more - as well as performing some simple computation services
on open data to support simulations."

Every number below was read from the store that day (66 products, seven places). The same day: the store also
answers at data.digitaltwins.wiki (the site's server takes a list of hosts in `ESIM_DATA_HOST`; the VM's server
file and unit were updated by hand, without a full deploy), and its page gained a search, a filter by place and
the front page's globe (account in `dataservice/devlog/20261129-heights-by-size-and-four-bay-products.md`).

---

**A shared shelf of data for simulating places**

To simulate a piece of the planet, the best data is more data. A fire model wants the ground, the vegetation, the
roads, every building and the wind. A flood model wants the same ground at a finer grain, plus the streams and the
sea floor. Each new question about a place asks for another layer.

Much of this is already free. Copernicus publishes the elevation of the whole Earth, ESA its land cover, ECMWF
decades of weather, OpenStreetMap the roads and buildings. These are excellent, and we use them.

But a lot of useful data sits one step past the raw sources. Somebody has already turned a lidar survey into a
height for every building in a city. A county has mapped its vegetation patch by patch. A state agency keeps the
streams. These lightly digested products, often made for one region, are exactly what a simulation needs, and they
are hard to find and awkward to reuse. Each one has its own server, its own format and its own terms, and the
work of fetching and cleaning it is usually done once, inside one project, and lost.

So we have started keeping that work where others can use it. The data service is a small public catalogue at
data.earthlight.cloud (also data.digitaltwins.wiki). Each product is made for a named place, has an address that
does not change, says where it came from and under what terms, and carries a checksum so a simulation can prove
which bytes it ran on.

It opens with 66 products for seven places, mostly on the west coast of North America: San Francisco Bay,
Sausalito, Portland, Pacific Palisades, Half Moon Bay, the Nicasio Valley and Fort McMurray. The founding set
includes building outlines with heights, roads, place names, shorelines and waterways from OpenStreetMap;
San Francisco's and Portland's own surveyed buildings; NOAA's combined elevation and sea floor for the Bay; the
Marin County vegetation map; a street tree inventory; and the global tables our planetary runs read, such as
emissions, temperature records and population.

The service also does some simple computing on open data. The first example: OpenStreetMap draws most buildings
without a height, so we give every outline one, from a city's lidar survey where there is one, then the map's own
tags, then Microsoft's machine estimates, then a guess from the neighbours, and we mark each building with which
of these it got. A town drawn that way looks like a town, and a reader can see how much of it is measured.

It is early. Seven places is not a planet, and some heights are guesses that say so. We will keep adding places,
sources and small computed layers as our simulations need them. The tool that builds the catalogue is open source
(github.com/anselm/esimv1-data), and the catalogue follows the STAC standard, so other tools can read it and anyone
can keep a shelf of their own.
