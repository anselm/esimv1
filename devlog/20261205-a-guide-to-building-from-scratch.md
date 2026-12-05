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

## Later the same day: independent of the app, and a protocol

Anselm: "Oh let's make this independent of this app . This is a general resource on data sources
and approaches and goals. You can definitely cite patterns here but I want this to be something
people can use from scratch. I think it may be worth formalizing a simulation protocol - I think we
did start on one but it could be qualified better."

- The guide is revision 2 and names no engine in its method. New sections: Goals (seven reasons to
  build and what each asks; five properties to aim at), Approaches (ten families, from a tabletop
  exercise to brute force, with the essay's three routes placed among them), and a longer data
  step: base data against the record, a table of about fifty open sources by layer, each marked
  "used" (it is in core's catalogue) or "recalled" (from memory, unchecked), how open data is
  reached, and the practices. The project appears once, in "Where this comes from", as the source
  of the patterns. Links to this site's system pages are gone; the companions are given by raw
  address.
- `docs/guides/simulation-protocol.md`, draft 0.1: numbered rules in four levels (Stated,
  Repeatable, Checkable, Exchangeable), each with a test where one is possible, words for a
  number's standing (checked, recalled, guess, fitted, derived) and origin (computed, arranged,
  observed), a statement of conformance, and open questions. I read "qualified better" as: say
  what each level requires and how to tell it is met. It generalises `core/docs/protocol-v0.md` and
  RFC 0001, which stay as the engine's own; protocol-v0 links to it. Level 4 is taken from those
  two. Levels 1 to 3, the standing and origin words and the conformance block are new here.
- Not done: esimv1 has not been audited rule by rule against the protocol. RFC 0001 was read only
  through its section 9. The two pages still live in this repository's `docs/guides`; a repository
  or wiki home of their own is his call.
