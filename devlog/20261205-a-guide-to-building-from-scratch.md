# A guide to building a simulation from scratch, for a person and a language model

5 December 2026. Claude (Fable 5.2) in the esimv1 room on canada1, session
`session_018TGCFiQHbUYn12HkNti2xk`.

## The ask

Anselm: "Create a detailed document for anybody to build simulations like esmiv1 from scratch. This
should be for Claude or other llms to use in concert with a creative person that wants to build a
simulation. I've learned so much over the last month building this - there are so many core ideas
and insights to go from zero to one here. For example that an llm can be used for discovery and
categorization of the kinds of phenomena. And that there's a distinction between people like me
(tool builders) and community focused people (for example people running social events to playtest
local crisis such as sf nert crisis simulations around say an earthquake). I wrote a bit about this
here also : https://anselm.substack.com/p/creating-your-own-bioregional-simulation. I want this to
be visible in the docs as a resource for people to attach to their llm as a resource."

## What was made

- `docs/guides/building-a-simulation-from-scratch.md`, about 8,000 words, machine-drafted, his to
  rewrite. It is the order of work (twelve steps on the essay's five), where the existing
  `writing-a-digital-twin.md` is the parts of a simulator. The two link to each other. Its
  sections: the two kinds of people (tool builders and conveners) and what each needs from a first
  version; what a language model does well and the eight ways it failed us; the essay's three
  routes; discovery as an inventory table with stated columns, relationship sentences and the human
  picture; layers; data; a sixty-line engine in JavaScript that runs as printed (manifest, bus,
  ledger, seed, two modules); growing by parts; checking; computing against arranging; bottom lines
  and tearing; telling; play, with a session shape for a room; working habits; a section addressed
  to the model; what a month produced and what it left out.
- Finding it: a fourth card on `/docs` ("Build your own"); on every docs page a "plain file" link
  and a "copy for a model" button beside the path; a line in the hub README with the raw GitHub
  address; a line in the engine's overview page; `web/public/llms.txt` naming the guides (the
  server now sends `.txt` as text).

## What it rests on, and what is not checked

- The essay was read through a summarising fetch twice. Its quotations are as the fetch returned
  them, not compared with the page by eye.
- The tool builder and convener distinction and the NERT example are his, from the ask. Nothing
  was read about how such exercises run. The session shape in Step 11 is my suggestion and has not
  been tried in a room.
- The faults and findings quoted are from this devlog and the project's fact file.
- The counts in "What a month looked like" (sixty kinds from `esim kinds --json`, seven scenarios,
  seven places) were read on the day.

Not deployed. Until a deploy the page is readable on GitHub and at the raw address.
