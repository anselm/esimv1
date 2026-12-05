<!-- order: 3 -->
<!-- section: Building a twin -->
<!-- author: Claude -->
<!-- ordered-by: Anselm -->
<!-- written: 2026-12-05 -->
<!-- revised: 2026-12-05 -->
<!-- revision: 1 -->
# A simulation protocol

Draft 0.1, 5 December 2026. A proposal. One project follows most of it and no other has
adopted it.

This page states, as numbered rules, what a simulation of a real place or system should
write down and guarantee so that someone else can read it, rerun it, check it and reuse
its parts. It names no engine and no language. A spreadsheet model, a tabletop exercise
and a large coupled simulator can each say which rules they meet.

It is the companion of
[Building a simulation from scratch, with a language model](/docs/guides/building-a-simulation-from-scratch),
which gives the method and the reasons at length. This page is the short, checkable
form: give it to a language model with the instruction "build to level 2" or "tell me
which rules this project fails".

Words: **must** marks a rule that a level requires. **Should** marks a strong
recommendation whose omission has to be stated. **May** marks an option.

## 1. Why a protocol

Three problems recur in simulations of the world, and each is a missing agreement.

- A reader cannot tell which numbers were measured, which were remembered and which were
  made up, because all three are printed the same way.
- A result cannot be reproduced, because the scenario is spread across code, defaults,
  downloaded files and one person's memory.
- Two models of the same thing cannot be compared or swapped, because each defines its
  own inputs, outputs and names.

The rules below answer those three in order, as levels 1 to 4. They are deliberately
about what is written down and what can be tested. They say nothing about which science
is right.

## 2. Terms

- **Scenario.** One arrangement to be run: which parts, with which settings, over which
  place and span, from which seed.
- **Module.** One part of the model with its own state and its own rule for changing it.
- **Kernel.** Whatever advances the clock and passes information between modules. In a
  small model it is a loop.
- **Run.** One execution of a scenario, and the folder of files it leaves.
- **Base data.** Files that describe the place and are read as inputs.
- **Record.** Observations of what happened, used to judge a run. Never an input to the
  thing it judges.
- **Standing.** How far a number can be trusted, as one of the words in rule S3.
- **Origin.** How a number on a results page came to be, as one of the words in rule S5.

## 3. The levels

Each level includes those before it.

| level | name | a reader can | typical effort |
|---|---|---|---|
| 1 | Stated | know what was asked, what was left out and how far to trust each number | an afternoon |
| 2 | Repeatable | rerun it and get the same result | the first working model |
| 3 | Checkable | see that its parts fit, that its books balance and how it scores against a record | a maintained model |
| 4 | Exchangeable | run the same scenario on another engine, or swap one module for another | a shared ecosystem |

A project states its level as "level N, except rules …". The exceptions are part of the
statement. A level claimed without the list of exceptions is not conforming.

## 4. Level 1: Stated

**S1. The brief.** The project must hold a short text giving the question, who it is
for, the place and time span, what error is tolerable, and how fast a run must be.
*Test: the five items can be found in one file.*

**S2. The inventory.** The project must hold a table of the parts of the system that
were considered, each with: a name, a layer, a form (field, agents, network, aggregate,
rule or event), whether a record of it exists, the source that says it matters, and one
of *included*, *later* or *left out*. Rows left out must stay in the table.
*Test: at least one row is marked left out, or the project states that nothing was.*

**S3. Standing.** Every parameter and every constant that affects a result must carry one
of these words, and a source where the word needs one:

| word | meaning | needs |
|---|---|---|
| `checked` | read in the named source by the author or a tool, on a stated day | source and date |
| `recalled` | from a person's or a language model's memory; not yet read in a source | nothing; a source to check against is welcome |
| `guess` | chosen by the author with no source | nothing |
| `fitted` | set by a stated search against a named record | the method, the record, and the score on data held back |
| `derived` | computed from other stated values | the values and the rule |

A number with no word is treated as `guess`. *Test: pick ten parameters at random; each
has a word.*

**S4. Standing travels.** Where a result is shown to a reader, the standing of the
numbers it most depends on must be reachable from the same page. A result that depends on
a `recalled` or `guess` value must not be presented as a finding without saying so.

**S5. Origin.** Every number on a results page must be one of:

| word | meaning |
|---|---|
| `computed` | produced by the model from its state, rules and clock |
| `arranged` | taken or drawn from a published figure or range and placed in the run |
| `observed` | from the record, shown for comparison |

`arranged` numbers must not be presented as model output. *Test: for any number on the
page, the project can say which word applies.*

**S6. Limits.** The project must hold a list of known faults and omissions, dated, and
link it from wherever results are shown. *Test: the list exists and was changed at least
as recently as the model.*

**S7. Assumptions.** A run that extends beyond the record must name the assumptions it
rests on beside its results, and must not be called a forecast unless it is dated,
frozen and later scored.

**S8. People.** If the inventory names identifiable people, households or firms, the
project must state what was collected, what was aggregated, and whether those
represented were asked. Statements attributed to people must come from people.

**S9. Authorship.** Each document must say who wrote it, who asked for it, and when.
Text drafted by a language model must say so until a person has taken it over.

## 5. Level 2: Repeatable

**R1. The scenario document.** A scenario must be one document of plain data that states
the time span, the seed, the modules with their kinds and settings, and the base data
each reads. It should be JSON or reducible to JSON. A program may write it; what is run
and kept is the data.

```json
{
  "protocol": "simulation/0.1",
  "run": { "start": "2027-01-01T00:00:00Z", "end": "2028-01-01T00:00:00Z", "seed": 1,
           "notes": "An assumed event on 1 February. Not a forecast." },
  "place": { "west": -122.84, "south": 45.43, "east": -122.47, "north": 45.65 },
  "modules": [
    { "id": "ground",  "kind": "ground.terrain", "params": { "cell_m": 30 } },
    { "id": "bridges", "kind": "roads.bridges",  "params": { "curve": "older" } }
  ],
  "variants": [
    { "id": "retrofit", "title": "Older bridges retrofitted", "set": { "bridges.curve": "modern" } }
  ]
}
```

**R2. Complete after resolution.** Before a run, every default must be filled in and
every variant applied, and the resulting document must be saved with the run. A reader
must be able to see every number the run used without knowing the engine's defaults.
*Test: delete the engine's defaults table; the saved document still states every value.*

**R3. One source of chance.** All randomness must come from the scenario's seed. Each
module should draw from its own stream derived from the seed and its id, so that adding
a module does not change another's draws. The wall clock, the network and the order of
a hash map must not affect a result.

**R4. Data is named and fixed.** Every file a run reads must be listed with its source,
its licence, the day it was fetched, and a checksum of its bytes. A run must refuse or
flag a file whose checksum differs from the list.

```json
{ "id": "roads", "source": "https://example.org/place/roads/2026-11-27/", "licence": "ODbL 1.0",
  "fetched": "2026-11-27", "sha256": "9b1e…", "bytes": 4120377 }
```

**R5. Fetch before the clock.** Everything a run needs must be fetched before the first
tick. A run must be able to start with the network off.

**R6. No synthetic stand-ins.** Data that is invented to fill a gap must not be stored or
labelled as data. Where a record is missing, the run goes without and says so. A formula
test that needs no landscape is labelled as one.

**R7. The run folder.** A run must leave a folder that holds at least:

| file | content |
|---|---|
| the resolved scenario | as R2 |
| the data list | as R4 |
| the log | every event in order, one per line |
| the outputs | series and maps the modules reported, with units |
| a summary | the protocol version, the engine and its version, the start and end, and a digest of the log |

**R8. Same in, same out.** The same resolved scenario and the same data must produce the
same log digest on any machine. *Test: run twice, on two machines if possible, and
compare digests.* Where floating-point differences between machines prevent this, the
project states the tolerance it can hold.

**R9. Variants are differences.** An intervention or alternative should be a named set
of changes to one scenario, so that two runs differ in what the variant says and nothing
else. Results that depend on chance should be reported over several seeds.

## 6. Level 3: Checkable

**C1. Modules describe themselves.** Every kind of module must be able to state, from
its settings alone and without running: a one-sentence summary including what it leaves
out; each parameter with its default, unit, standing and source; what it reads and what
it writes, by name and unit; the conserved quantities it moves; the base data it needs;
and the outputs it reports.

```json
{
  "kind": "water.bucket",
  "summary": "One soil store per cell that fills with rain and drains to the river. No groundwater, no snow.",
  "step": "1d",
  "params": [
    { "name": "capacity_mm", "default": 120, "unit": "mm", "standing": "guess" },
    { "name": "drain_per_day", "default": 0.05, "unit": "1/d", "standing": "recalled", "source": "a textbook value to be checked" }
  ],
  "reads":   [ { "name": "wx.precip_mm", "unit": "mm", "required": true } ],
  "writes":  [ { "name": "water.soil_mm", "unit": "mm" } ],
  "hears":   [ "rain.fell" ],
  "says":    [ "soil.overflowed" ],
  "ledgers": [ { "name": "water", "unit": "mm" } ],
  "data":    [],
  "reports": [ { "name": "water.runoff_mm", "unit": "mm" } ]
}
```

**C2. The check before the run.** From the descriptions and the scenario alone, a
checker must refuse a scenario in which: a kind is unknown; two modules share an id; two
modules write the same shared value; a required read has no writer; a value is read in
one unit and written in another; a ledger is opened in two units; or named base data is
missing. It should report, without refusing, reads that will see the previous step's
value, messages nobody hears, and outputs nobody reads.

**C3. Descriptions are true.** A test must compare what each module declared with what
it did in a real run, and fail when they differ.

**C4. Modules do not reach into each other.** A module must affect another only by
writing a shared value it owns, by sending a message, or by moving a quantity in a
ledger. Each shared value has exactly one writer.

**C5. Time and order.** Simulated time must be explicit and independent of the wall
clock. When several modules act at the same instant, the order must be stated in the
scenario or the descriptions and must be the same on every run. Each module may keep its
own step.

**C6. Messages.** A message must carry at least a time, a sender, a topic and plain
data. Topic names say what happened. A crossing of a threshold must be a message that
carries the threshold, its source and its standing, and should carry one sentence a
person can read.

```json
{ "t": "2027-02-01T22:03:10Z", "from": "bridges", "topic": "bridge.closed",
  "data": { "id": "morrison", "state": "complete",
            "sentence": "The Morrison Bridge closes with complete damage." } }
```

**C7. Books balance.** Every conserved quantity a module moves (water, carbon, fuel,
people, money) must go through a double-entry account in one unit, with what lies
outside the system as a named account. The accounts must be summed on a stated cadence,
and an imbalance larger than a stated tolerance must fail the run.

**C8. The record stands apart.** Record files must be stored apart from base data. A
module that computes an outcome must not read the record of that outcome. A module that
reads a record in order to compare is labelled as an observer.

**C9. Scores come from outside.** Comparison with a record must be computed from the
finished run folder by code that is not part of any model module. A project must report
more than one measure per comparison (for a series: at least correlation, bias and one
error measure) and must show them together.

**C10. Parameters move by method.** A parameter must not be changed by hand to improve a
score. A fit states the parameters, their ranges, the record, the measure, and the score
on a part of the record that the fit did not see. The result is `fitted` under S3.

**C11. A regression set.** The project must keep a small set of reference scenarios with
expected results and tolerances and rerun it when code or data changes. Accepting a
changed result is a dated decision with a written reason.

**C12. Tearing is measured.** If the project uses words such as stable, stressed or
collapsing, each must have a definition computed from the run. A workable one: a system
is *stretching* when it recovers from each shock before the next, and *tearing* when it
does not, or when a population or service reaches zero and stays there. An index with
no sources behind it does not conform.

**C13. Several bottom lines.** Outcomes should be reported on more than one measure
(lives, homes, livelihoods, living things, money), side by side and unweighted, with who
bears each.

## 7. Level 4: Exchangeable

**X1. Canonical form and identity.** The resolved scenario must have a canonical text
(JSON serialised by RFC 8785) and an identity that is the SHA-256 of that text. A run is
identified by the scenario identity and the log digest.

**X2. Unknown parts are carried.** A reader that meets a field or module kind it does
not know must keep it and report it, and must not silently drop it.

**X3. A shared vocabulary.** Names of shared values, topics and ledgers, with their units
and meanings, must come from a published list that more than one implementation can
adopt. Names should carry their unit (`wx.precip_mm`). Changing a name is a versioned
change to the list.

**X4. Kinds are versioned.** A scenario should be able to pin the version of each module
kind, by release or by content hash, the way R4 pins data.

**X5. Modules are replaceable.** A module must be replaceable by another implementation
with the same description, without changing any other module. An engine should offer a
binding that lets a module run outside its own process and language. A minimal one is
lines of JSON over a pipe or socket: the host asks for the description, builds the
module with its settings and seed, then sends one message at a time, and the module
answers with the things it wants done (send, write, move, report) followed by a line
saying it has finished.

```
host   -> {"describe": {"kind": "water.bucket", "params": {}}}
module -> {"description": { ... }}
host   -> {"build": {"id": "soil", "params": { ... }, "seed": 7001}}
module -> {"ready": true}
host   -> {"message": {"t": "...", "topic": "rain.fell", "data": {"mm": 12.4}}}
module -> {"move": {"ledger": "water", "from": "air", "to": "soil", "amount": 12.4}}
module -> {"done": true}
```

**X6. State can be saved.** A module should be able to save and restore its state
exactly, so that a run can be resumed or branched from a moment.

**X7. A disagreement is a finding.** When two implementations run one scenario and
differ, both runs are kept and the difference is reported. Neither is discarded as an
error without a stated cause.

## 8. Stating conformance

A project states its conformance in one short block, kept with its limits list:

```
protocol: simulation/0.1
level: 2
except: R8 (digests differ between x86 and ARM; results agree to 1e-9)
also meets: C1, C7, C9
date: 2026-12-05
```

A language model asked to audit a project against this page should answer rule by rule
with *met*, *not met* or *cannot tell*, and say for each *met* what it looked at.

## 9. What the protocol does not say

- Which science is right. Two conforming models can disagree, and X7 keeps both.
- How good a score has to be. The brief (S1) says what is good enough for one question.
- What the display looks like, or how a result is told.
- How the engine is built. A loop in a notebook can conform to level 2.

## 10. Open questions

- **Connections.** Here modules are joined when the names they read and write agree.
  Whether a scenario should be able to state or redirect a connection is undecided.
- **Space.** The rules say nothing about how cells, grids and coordinates are named.
  Two engines cannot exchange a map until that is agreed.
- **The log and the saved state** have no common format yet, so X6 and the digest in R8
  are per engine.
- **Units.** Carrying the unit in the name is simple and crude. A table of dimensions
  would catch more.
- **Tolerance for R8** across machines and compilers needs a rule of its own.
- **Standing for data.** S3 covers parameters. Datasets have their own grades (surveyed,
  modelled, crowd-mapped, estimated by a learned model) that are not yet named here.
- **Tabletop and live sessions.** Level 1 fits them. A level for a facilitated session
  (what was asked, what the room chose, what it disputed) is not written.

## 11. Where this comes from

The rules generalise two documents written for one engine, esimv1, in November 2026: its
[module protocol](https://github.com/anselm/esimv1-core/blob/main/docs/protocol-v0.md),
which fixes the contract between a kernel and a module, and
[RFC 0001](https://github.com/anselm/esimv1-core/blob/main/docs/rfc/0001-manifest.md),
which proposes the scenario document as a transport between engines and surveys earlier
standards (SBML and SED-ML, FMI and SSP, HLA, the ODD protocol, OpenUSD and others).
Those two go further on the points they cover, and this page takes its level 4 from
them. What is added here is the first level, the words for standing and origin, the
separation of record from base data, and the statement of conformance.

By its own documents that engine follows most of levels 1 to 3, though it has not been
audited rule by rule against this page. It does not meet X3 to X5: its
vocabulary is a local list, its kinds are not pinned by version, and its binding for
modules outside the process is designed and not built. Its exact statement belongs with
its own documentation.

The examples are illustrations. The names in them (`roads.bridges`, `wx.precip_mm`) are
not a proposed vocabulary.

## What this page has read

- The module protocol in full, and RFC 0001 through its section 9 (of fifteen), on
  5 December 2026.
- RFC 8785 (the JSON Canonicalization Scheme) is cited as RFC 0001 cites it and was not
  reread.
- Nothing else. The level structure and the standing and origin words are a proposal
  made on this page.
