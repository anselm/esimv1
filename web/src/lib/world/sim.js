// The card tier of /world: one rule applied to every card, run in the page, a year a step.
//
// The planet (warming, carbon dioxide, tipping thresholds) is not computed here: it is read from four runs of the
// engine's Earth 2100 project. Everything below is ARRANGED: the constants are guesses chosen so that the chains
// move at a pace a person can watch, and nothing has been fitted to or checked against any record. What the rule
// does carry is the shape of the argument: harm passes down a chain with a delay at each step, it builds faster
// than it heals, and cards touch each other only through shared things.

export const FIRST = 1900, LAST = 2299, PLAY_FROM = 2025
const ERA_FROM = 1950, ERA_FULL = 2000   // the cards' actions grow from nothing to full strength over these years: a stand-in for when each began
const TAU0 = 3          // years for the first step to follow its pressure
const TAU = 2.5         // years for each later step to follow the one before
const HEAL = 4          // healing is this many times slower than harm
const RAMP = 5          // years for an action to wind down after its lever is pulled
const FLOOR = 0.2       // what remains of the action after that

const clamp = (x) => Math.max(0, Math.min(1, x))

// things the planet and the seed decide; every other shared thing is made by the cards
const PHYSICAL = new Set(['temperature', 'sea temperature', 'El Niño', 'drought', 'rainfall', 'snowpack', 'river flow',
  'sea level', 'storms', 'carbon dioxide', 'ocean chemistry'])
export const isPhysical = (k) => PHYSICAL.has(k) || k.startsWith('tipping:')

const NATURE = new Set(['marine life', 'wildlife', 'wildlife deaths', 'forest', 'soil', 'coast', 'river life',
  'wetland life', 'rain', 'carbon', 'water'])
export const touchesNature = (c) => c.bottom.some((b) => NATURE.has(b))
export const touchesPeople = (c) => c.bottom.some((b) => !NATURE.has(b))

function mulberry32(a) {
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
}

// An El Niño index by year, -1 to 1: an oscillation of irregular period with noise. A stand-in, not a model of the
// ocean; it exists so that warm years arrive unevenly and several cards feel the same one.
export function enso(seed) {
  const rnd = mulberry32(seed), out = []
  let phase = rnd() * 6.28
  for (let y = FIRST; y <= LAST; y++) {
    phase += 6.28 / (3 + 4 * rnd())
    out.push(Math.max(-1, Math.min(1, Math.sin(phase) * (0.6 + 0.6 * rnd()) + (rnd() - 0.5) * 0.3)))
  }
  return out
}

// the physical things as stresses, 0 to 1, for one year of one path
function physical(path, i, e, rise) {
  const g = path.gmst_c[i], temperature = clamp((g - 1) / 3), nino = Math.max(0, e)
  const drought = clamp(0.6 * temperature + 0.5 * nino), level = clamp(rise)
  const co2 = clamp((path.ppm[i] - 350) / 500)
  return { temperature, 'sea temperature': clamp(temperature + 0.25 * nino), 'El Niño': nino, drought, rainfall: drought,
    snowpack: temperature, 'river flow': drought, 'sea level': level, storms: clamp(0.5 * temperature + 0.3 * level),
    'carbon dioxide': co2, 'ocean chemistry': co2 }
}

// Run every card over the whole span. `pulled` maps a card id to the year its lever was pulled.
// Returns per-year arrays: cards[id].d[year][step], cards[id].harm[year], shared[thing][year], sea_level_m[year].
export function simulate(world, pathId, pulled = {}, seed = 1) {
  const path = world.paths.find((p) => p.id === pathId) ?? world.paths[0]
  const e = enso(seed), n = LAST - FIRST + 1
  const live = world.cards.filter((c) => !c.past)
  const state = Object.fromEntries(live.map((c) => [c.id, { d: [], harm: [], now: c.chain.map(() => 0) }]))
  const things = [...new Set(live.flatMap((c) => c.shared))]
  const shared = Object.fromEntries(things.map((k) => [k, new Array(n).fill(0)]))
  const sea = []; let rise = 0, market = {}
  for (let i = 0; i < n; i++) {
    const y = FIRST + i
    rise += 0.003 + 0.002 * Math.max(0, path.gmst_c[i] - 1)        // metres a year: a guess with the usual shape
    sea.push(rise)
    const phys = physical(path, i, e[i], rise)
    for (const k of things) if (isPhysical(k)) shared[k][i] = k.startsWith('tipping:') ? phys.temperature : phys[k]
    for (const c of live) {
      const s = state[c.id]
      const drivers = c.shared.filter(isPhysical), markets = c.shared.filter((k) => !isPhysical(k))
      const stress = drivers.length ? drivers.reduce((a, k) => a + shared[k][i], 0) / drivers.length : 0
      const m = markets.length ? markets.reduce((a, k) => a + (market[k] ?? 0), 0) / markets.length : 0
      const at = pulled[c.id]
      const era = clamp((y - ERA_FROM) / (ERA_FULL - ERA_FROM))
      const action = c.global ? 0 : era * (at == null || y < at ? 1 : Math.max(FLOOR, 1 - ((1 - FLOOR) * (y - at)) / RAMP))
      const target = clamp(c.global ? stress + 0.1 * m : (drivers.length ? 0.4 * action + 0.5 * stress : 0.6 * action) + 0.1 * m)
      const next = s.now.slice()
      for (let k = 0; k < next.length; k++) {
        const toward = k === 0 ? target : s.now[k - 1], tau = k === 0 ? TAU0 : TAU
        next[k] += (toward - next[k]) / (toward > next[k] ? tau : tau * HEAL)
      }
      s.now = next; s.d.push(next); s.harm.push(next[next.length - 1])
    }
    // what the cards make of the shared things this year, felt by the others next year
    market = {}
    for (const k of things) if (!isPhysical(k)) {
      const who = live.filter((c) => c.shared.includes(k))
      market[k] = who.reduce((a, c) => a + state[c.id].harm[i], 0) / who.length
      shared[k][i] = market[k]
    }
  }
  return { path, enso: e, cards: state, shared, sea_level_m: sea }
}

// a region's two bottom lines at a year: 1 is intact, 0 is spent
export function regions(world, run, i) {
  const out = {}
  for (const c of world.cards) {
    if (c.past) continue
    const r = (out[c.region] ??= { nature: [], people: [], cards: [] })
    const h = run.cards[c.id].harm[i]
    r.cards.push(c.id)
    if (touchesNature(c)) r.nature.push(h)
    if (touchesPeople(c)) r.people.push(h)
  }
  const mean = (a) => (a.length ? 1 - a.reduce((x, y) => x + y, 0) / a.length : null)
  return Object.entries(out).map(([name, r]) => ({ name, nature: mean(r.nature), people: mean(r.people), cards: r.cards }))
}
