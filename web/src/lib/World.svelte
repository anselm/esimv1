<script>
  // /world: a planet of objects. Every card (a human action with consequences downstream) is a pin on a globe, its
  // actors float above it on lines, and the cards it shares a market or a pressure with are joined to it by arcs
  // when it is chosen. The planet's warming is the engine's (four Earth 2100 runs); the cards run in the page by
  // one arranged rule (world/sim.js). A lever is a choice: pull it and the years replay.
  import * as THREE from 'three'
  import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
  import { link } from './router.svelte.js'
  import { simulate, regions, isPhysical, FIRST, LAST, PLAY_FROM } from './world/sim.js'

  const q = new URLSearchParams(location.search)
  let world = $state(null)
  let error = $state(null)
  let pathId = $state(q.get('path') ?? 'held')
  let year = $state(Math.max(FIRST, Math.min(LAST, Number(q.get('y')) || PLAY_FROM)))
  let seed = $state(Number(q.get('seed')) || 1)
  let pulled = $state(Object.fromEntries((q.get('pulled') ?? '').split(',').filter(Boolean).map((s) => { const [id, y] = s.split(':'); return [id, Number(y) || PLAY_FROM] })))
  let chosen = $state(q.get('card'))
  let playing = $state(false)
  let openRegion = $state(null)

  $effect(() => { document.title = 'A planet of objects · esim' })
  $effect(() => {
    fetch('/world/world.json').then((r) => r.json()).then((w) => { world = w }).catch((e) => { error = e.message })
  })
  // the address carries the state, so a played world can be sent to someone
  $effect(() => {
    const p = new URLSearchParams()
    if (pathId !== 'held') p.set('path', pathId)
    if (year !== PLAY_FROM) p.set('y', year)
    if (seed !== 1) p.set('seed', seed)
    const pl = Object.entries(pulled).map(([id, y]) => `${id}:${y}`).join(',')
    if (pl) p.set('pulled', pl)
    if (chosen) p.set('card', chosen)
    const s = p.toString()
    history.replaceState({}, '', location.pathname + (s ? `?${s}` : ''))
  })
  $effect(() => {
    if (!playing) return
    const id = setInterval(() => { if (year >= LAST) playing = false; else year += 1 }, 120)
    return () => clearInterval(id)
  })

  const run = $derived(world ? simulate(world, pathId, pulled, seed) : null)
  const untouched = $derived(world ? simulate(world, pathId, {}, seed) : null)   // the same world with no lever pulled
  const i = $derived(year - FIRST)
  const byId = $derived(world ? Object.fromEntries(world.cards.map((c) => [c.id, c])) : {})
  const card = $derived(chosen ? byId[chosen] : null)
  const regionRows = $derived(run ? regions(world, run, i) : [])
  function peopleOf(name) {            // the region's people and years of life in the year shown, between the run's five-year steps
    const p = world?.people, r = p?.regions[name]
    if (!r) return null
    const x = Math.max(0, Math.min(p.years.length - 1, (year - p.years[0]) / 5)), k = Math.min(p.years.length - 2, Math.floor(x)), f = x - k
    return { people: r.people[k] + (r.people[k + 1] - r.people[k]) * f, life: r.life[k] + (r.life[k + 1] - r.life[k]) * f }
  }
  const harmOf = (id, at = i, r = run) => r?.cards[id]?.harm[at] ?? null
  const tips = $derived(run ? run.path.tipping.filter((t) => t.year <= year) : [])
  const linked = $derived.by(() => {
    if (!card || !world) return []
    const out = []
    for (const k of card.shared) if (!isPhysical(k)) for (const c of world.cards) if (c.id !== card.id && !c.past && c.shared.includes(k)) out.push({ thing: k, card: c })
    return out
  })
  const pulledCount = $derived(Object.keys(pulled).length)
  const worldHarm = $derived.by(() => {
    if (!run) return null
    const mean = (r) => { const v = Object.values(r.cards).map((c) => c.harm[i]); return v.reduce((a, b) => a + b, 0) / v.length }
    return { now: mean(run), alone: mean(untouched) }
  })

  function pull(c) {
    if (pulled[c.id] != null) { const { [c.id]: _, ...rest } = pulled; pulled = rest }
    else pulled = { ...pulled, [c.id]: Math.max(PLAY_FROM, year) }
  }
  const pct = (x) => (x == null ? '' : Math.round(x * 100))
  function tone(h) {               // green through amber to red; always shown beside a number
    const a = [58, 157, 106], b = [224, 164, 58], c = [208, 64, 47]
    const mix = (p, q, t) => p.map((v, k) => Math.round(v + (q[k] - v) * t))
    const v = h < 0.5 ? mix(a, b, h * 2) : mix(b, c, (h - 0.5) * 2)
    return `rgb(${v[0]},${v[1]},${v[2]})`
  }

  // ---- the globe -------------------------------------------------------------------------------------------
  let box = $state(null), canvas = $state(null), width = $state(640)
  const height = $derived(Math.round(Math.min(width, 720) * (width < 520 ? 1 : 0.86)))
  let labels = $state([])           // [{ text, x, y, kind }] laid over the canvas each frame
  let three = null
  let ready = $state(0)             // raised when the scene exists, so the effects below run after it
  const R = 1, ACTOR_R = 1.2

  function xyz(lat, lon, r = R) {
    const phi = ((90 - lat) * Math.PI) / 180, theta = ((lon + 180) * Math.PI) / 180
    return new THREE.Vector3(-r * Math.sin(phi) * Math.cos(theta), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(theta))
  }
  function actorSpots(c) {          // the actors fanned out above the card
    const n = xyz(c.at[0], c.at[1]).normalize()
    const u = new THREE.Vector3(0, 1, 0).cross(n).normalize(), v = n.clone().cross(u)
    return c.actors.map((name, k) => {
      const a = (k / c.actors.length) * Math.PI * 2 + 0.6
      return { name, p: n.clone().addScaledVector(u, 0.13 * Math.cos(a)).addScaledVector(v, 0.13 * Math.sin(a)).normalize().multiplyScalar(ACTOR_R + 0.025 * (k % 2)) }
    })
  }
  function landTexture(rings, dark) {
    const W = 4096, H = 2048, cv = document.createElement('canvas'); cv.width = W; cv.height = H
    const ctx = cv.getContext('2d')
    ctx.fillStyle = dark ? '#12161b' : '#dfe8f0'; ctx.fillRect(0, 0, W, H)
    ctx.fillStyle = dark ? '#2a2e33' : '#f5f2eb'; ctx.strokeStyle = dark ? '#6a7078' : '#8d959e'; ctx.lineWidth = 2
    for (const list of Object.values(rings)) for (const ring of list) {
      ctx.beginPath()
      ring.forEach(([lon, lat], k) => { const x = ((lon + 180) / 360) * W, y = ((90 - lat) / 180) * H; k ? ctx.lineTo(x, y) : ctx.moveTo(x, y) })
      ctx.closePath(); ctx.fill(); ctx.stroke()
    }
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4
    return tex
  }

  $effect(() => {
    if (!box) return
    const ro = new ResizeObserver(() => { width = box.clientWidth })
    ro.observe(box); width = box.clientWidth
    return () => ro.disconnect()
  })

  $effect(() => {
    if (!canvas || !world) return
    const dark = matchMedia('(prefers-color-scheme: dark)').matches
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true })
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
    const scene = new THREE.Scene()
    const camera = new THREE.PerspectiveCamera(36, 1, 0.05, 50)
    const start = byId[chosen] ?? { at: [5, -70] }
    camera.position.copy(xyz(start.at[0] * 0.6, start.at[1], 3.7))
    scene.add(new THREE.AmbientLight(0xffffff, dark ? 1.0 : 1.2))
    const sun = new THREE.DirectionalLight(0xffffff, 0.7); sun.position.set(-3, 2, 4); scene.add(sun)
    const sphere = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 96), new THREE.MeshStandardMaterial({ color: dark ? 0x1c1c1c : 0xe9edf2, roughness: 1, metalness: 0 }))
    scene.add(sphere)
    fetch('/docs/country-outlines.json').then((r) => (r.ok ? r.json() : null)).then((rings) => {
      if (!rings || !three) return
      sphere.material.map = landTexture(rings, dark); sphere.material.color.set(0xffffff); sphere.material.needsUpdate = true
      // the bioregions' edges, drawn over the land: every tenth of a degree whose neighbour is another bioregion
      const img = new Image()
      img.onload = () => {
        if (!three) return
        const W = img.width, H = img.height, cv = document.createElement('canvas'); cv.width = W; cv.height = H
        const ctx = cv.getContext('2d'); ctx.drawImage(img, 0, 0)
        const px = ctx.getImageData(0, 0, W, H), d = px.data, id = new Uint16Array(W * H)
        for (let k = 0; k < W * H; k++) id[k] = d[k * 4] + d[k * 4 + 1] * 256
        const [r, g, b] = dark ? [120, 200, 190] : [14, 122, 116]
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
          const k = y * W + x, me = id[k], edge = me && ((x + 1 < W && id[k + 1] && id[k + 1] !== me) || (y + 1 < H && id[k + W] && id[k + W] !== me))
          d[k * 4] = r; d[k * 4 + 1] = g; d[k * 4 + 2] = b; d[k * 4 + 3] = edge ? 170 : 0
        }
        ctx.putImageData(px, 0, 0)
        const base = sphere.material.map.image; base.getContext('2d').drawImage(cv, 0, 0, base.width, base.height)
        sphere.material.map.needsUpdate = true
      }
      img.src = '/world/bioregions.png'
    }).catch(() => {})

    // one stalk and head per card, and its actors as small points on thin lines
    const pins = new THREE.Group(); scene.add(pins)
    const headGeo = new THREE.SphereGeometry(0.013, 12, 12), stalkGeo = new THREE.CylinderGeometry(0.0025, 0.0025, 1, 6)
    stalkGeo.translate(0, 0.5, 0)
    const grey = dark ? 0x7a7f86 : 0x8a9097
    const lineGeo = [], dotGeo = []
    for (const c of world.cards) {
      const n = xyz(c.at[0], c.at[1]).normalize()
      const mat = new THREE.MeshBasicMaterial({ color: grey })
      const head = new THREE.Mesh(headGeo, mat), stalk = new THREE.Mesh(stalkGeo, mat)
      stalk.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n); stalk.position.copy(n)
      head.userData.id = c.id; stalk.userData.id = c.id
      const g = new THREE.Group(); g.add(head, stalk); g.userData = { id: c.id, n, head, stalk, mat }
      pins.add(g)
      for (const a of actorSpots(c)) { lineGeo.push(n.x, n.y, n.z, a.p.x, a.p.y, a.p.z); dotGeo.push(a.p.x, a.p.y, a.p.z) }
    }
    const faint = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(lineGeo, 3)),
      new THREE.LineBasicMaterial({ color: grey, transparent: true, opacity: 0.22 }))
    const dots = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(dotGeo, 3)),
      new THREE.PointsMaterial({ color: grey, size: 0.012, transparent: true, opacity: 0.7 }))
    scene.add(faint, dots)
    const focus = new THREE.Group(); scene.add(focus)    // the chosen card's bright lines and arcs

    const controls = new OrbitControls(camera, canvas)
    controls.enableDamping = true; controls.enablePan = false; controls.minDistance = 1.5; controls.maxDistance = 6
    controls.autoRotate = !chosen; controls.autoRotateSpeed = 0.35
    const stop = () => { controls.autoRotate = false }
    canvas.addEventListener('pointerdown', stop)

    const raycaster = new THREE.Raycaster(); raycaster.params.Points = { threshold: 0.02 }
    let down = null
    const onDown = (ev) => { down = [ev.clientX, ev.clientY] }
    const onUp = (ev) => {
      if (!down || Math.hypot(ev.clientX - down[0], ev.clientY - down[1]) > 5) return
      const r = canvas.getBoundingClientRect()
      const m = new THREE.Vector2(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1)
      // the nearest pin head to the click on screen, among those facing the camera
      let best = null
      for (const g of pins.children) {
        const p = g.userData.head.getWorldPosition(new THREE.Vector3())
        if (p.clone().normalize().dot(camera.position.clone().normalize()) < 0.15) continue
        const s = p.project(camera), d = Math.hypot((s.x - m.x) * r.width / 2, (s.y - m.y) * r.height / 2)
        if (d < 22 && (!best || d < best.d)) best = { d, id: g.userData.id }
      }
      chosen = best ? best.id : null
    }
    canvas.addEventListener('pointerdown', onDown); canvas.addEventListener('pointerup', onUp)

    three = { renderer, scene, camera, controls, pins, focus, dark, want: null, marks: [] }
    ready = Date.now()
    let raf
    const tick = () => {
      raf = requestAnimationFrame(tick)
      if (three.want) {                 // turn toward a chosen card
        const to = three.want.clone().multiplyScalar(camera.position.length())
        camera.position.lerp(to, 0.08).setLength(to.length())
        if (camera.position.distanceTo(to) < 0.01) three.want = null
      }
      controls.update(); renderer.render(scene, camera)
      const r = canvas.getBoundingClientRect(), cam = camera.position.clone().normalize(), out = []
      for (const mk of three.marks) {
        if (mk.p.clone().normalize().dot(cam) < 0.2) continue
        const s = mk.p.clone().project(camera)
        out.push({ text: mk.text, kind: mk.kind, x: ((s.x + 1) / 2) * r.width, y: ((1 - s.y) / 2) * r.height })
      }
      labels = out
    }
    tick()
    return () => { cancelAnimationFrame(raf); canvas.removeEventListener('pointerdown', stop); canvas.removeEventListener('pointerdown', onDown); canvas.removeEventListener('pointerup', onUp); controls.dispose(); renderer.dispose(); three = null }
  })

  $effect(() => {
    if (!ready || !three) return
    three.renderer.setSize(width, height, false); three.camera.aspect = width / height; three.camera.updateProjectionMatrix()
  })

  // pins follow the year: height and colour by the card's harm; a card of the past stays grey and short
  $effect(() => {
    if (!ready || !three || !run) return
    for (const g of three.pins.children) {
      const c = byId[g.userData.id], h = c.past ? null : run.cards[c.id].harm[i]
      const len = h == null ? 0.03 : 0.03 + 0.16 * h
      g.userData.stalk.scale.set(1, len, 1)
      g.userData.head.position.copy(g.userData.n).multiplyScalar(R + len)
      g.userData.head.scale.setScalar(g.userData.id === chosen ? 1.9 : pulled[c.id] != null ? 1.4 : 1)
      if (h != null) g.userData.mat.color.set(tone(h))
    }
  })

  // the chosen card: its actors named, its lines bright, arcs to the cards it shares something with
  $effect(() => {
    if (!ready || !three || !world) return
    const f = three.focus
    for (const o of [...f.children]) { f.remove(o); o.geometry.dispose(); o.material.dispose() }
    three.marks = []
    if (!card) return
    const n = xyz(card.at[0], card.at[1]).normalize()
    three.want = n.clone(); three.controls.autoRotate = false
    const ink = three.dark ? 0xf0f0f0 : 0x1a1a1a
    const seg = []
    for (const a of actorSpots(card)) { seg.push(n.x, n.y, n.z, a.p.x, a.p.y, a.p.z); three.marks.push({ text: a.name, p: a.p, kind: 'actor' }) }
    f.add(new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(seg, 3)), new THREE.LineBasicMaterial({ color: ink, transparent: true, opacity: 0.85 })))
    const seen = new Set()
    for (const l of linked) {
      if (seen.has(l.card.id)) continue
      seen.add(l.card.id)
      const m = xyz(l.card.at[0], l.card.at[1]).normalize(), lift = 0.12 + 0.35 * (1 - n.dot(m)) / 2, pts = []
      for (let k = 0; k <= 40; k++) { const t = k / 40; pts.push(n.clone().lerp(m, t).normalize().multiplyScalar(R + 0.01 + lift * Math.sin(Math.PI * t))) }
      f.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0x0e9aa6, transparent: true, opacity: 0.75 })))
      if (width >= 520 && seen.size <= 6) three.marks.push({ text: l.card.title, p: m.clone().multiplyScalar(R + 0.03), kind: 'card' })   // names only where there is room
    }
  })
</script>

<a use:link={{}} class="floating left-3 top-3 hover:text-brand">← esim</a>

<h1 class="text-xl font-medium">A planet of objects</h1>
<p class="mt-1 max-w-3xl text-sm muted">Each pin is something people do to a living system, with the people involved floating above it and the consequences running down a chain. The warming is the simulator's own, on four assumptions about emissions. The cards are a sketch: {world?.cards.length ?? ''} cases written from memory and moved by one simple rule, so the numbers show the shape of an argument and are not estimates. Choose a pin, pull its lever, and play the years. The faint teal lines on the land are bioregions and the grey lines are states: <a class="text-brand hover:underline" href="/anselm/world-in-bioregions/base">see the world by bioregion</a>.</p>

{#if error}<p class="mt-6 text-sm text-leak">{error}</p>{/if}

<div class="mt-4 grid gap-6 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
  <div>
    <div bind:this={box} class="relative select-none overflow-hidden">
      <canvas bind:this={canvas} style="width:100%;height:{height}px;touch-action:none" aria-label="A globe with a pin for every card"></canvas>
      {#each labels as l}
        <span class="pointer-events-none absolute -translate-x-1/2 whitespace-nowrap rounded-[3px] px-1 text-[11px] leading-4 {l.kind === 'actor' ? 'bg-neutral-900 text-white dark:bg-neutral-100 dark:text-neutral-900 -translate-y-full' : 'bg-white/80 text-brand dark:bg-neutral-950/80'}" style="left:{l.x}px;top:{l.y}px">{l.text}</span>
      {/each}
    </div>

    <div class="mt-2 flex flex-wrap items-center gap-x-3 gap-y-2 text-sm">
      <button class="rounded-[3px] border border-neutral-300 px-2 py-0.5 hover:border-brand hover:text-brand dark:border-neutral-700" onclick={() => { if (year >= LAST) year = PLAY_FROM; playing = !playing }}>{playing ? 'pause' : 'play'}</button>
      <span class="mono text-lg">{year}</span>
      <input class="min-w-40 flex-1 accent-[var(--color-brand)]" type="range" min={FIRST} max={LAST} bind:value={year} aria-label="year" />
    </div>
    <div class="mt-2 flex flex-wrap gap-1.5 text-xs">
      {#each world?.paths ?? [] as p}
        <button class="rounded-[3px] border px-2 py-0.5 {p.id === pathId ? 'border-brand text-brand' : 'border-neutral-300 hover:border-brand dark:border-neutral-700'}" onclick={() => (pathId = p.id)}>{p.title}</button>
      {/each}
    </div>
    {#if run}
      <p class="mt-2 text-sm">
        <span class="mono">+{run.path.gmst_c[i].toFixed(2)} °C</span> <span class="muted">since pre-industrial,</span>
        <span class="mono">{Math.round(run.path.ppm[i])} ppm</span> <span class="muted">CO₂, from the simulator's run</span>
        <a class="text-brand hover:underline" href={run.path.run}>{run.path.id}</a><span class="muted">.</span>
        {#if run.enso[i] > 0.6}<span class="ml-1 rounded-[3px] bg-brand-soft px-1 text-xs">a strong El Niño year</span>{/if}
      </p>
      {#if tips.length}
        <p class="mt-1 text-xs muted">Tipping thresholds passed on this path by {year} (central estimates): {tips.map((t) => `${t.title.toLowerCase()} (${t.year})`).join(', ')}.</p>
      {/if}
      <p class="mt-1 text-xs muted">Across the cards, harm stands at <span class="mono">{pct(worldHarm.now)}</span> of 100{#if pulledCount}, against <span class="mono">{pct(worldHarm.alone)}</span> with no lever pulled ({pulledCount} pulled){/if}.</p>
    {/if}
  </div>

  <div class="min-w-0">
    {#if card}
      <div class="label">{card.region}{card.past ? ' · history' : ''}</div>
      <h2 class="text-lg font-medium">{card.title}</h2>
      <p class="text-sm muted">{card.where}</p>
      <p class="mt-2 text-sm">{card.action}.</p>
      <div class="mt-2 flex flex-wrap gap-1">
        {#each card.actors as a}<span class="rounded-[3px] border border-neutral-300 px-1.5 text-xs dark:border-neutral-700">{a}</span>{/each}
      </div>

      <ol class="mt-3 space-y-1">
        {#each card.chain as step, k}
          {@const d = card.past ? null : run?.cards[card.id].d[i][k]}
          <li class="grid grid-cols-[1fr_auto] items-center gap-2 text-sm">
            <span><span class="muted mono text-xs">{k + 1}</span> {step}</span>
            {#if d != null}
              <span class="flex items-center gap-1"><span class="block h-1.5 w-16 rounded-[2px] bg-neutral-200 dark:bg-neutral-800"><span class="block h-1.5 rounded-[2px]" style="width:{pct(d)}%;background:{tone(d)}"></span></span><span class="mono w-6 text-right text-xs">{pct(d)}</span></span>
            {/if}
          </li>
        {/each}
      </ol>

      {#if card.past}
        <p class="mt-3 text-sm muted">This one has already been played. The choice that would have changed it: <span class="text-neutral-900 dark:text-neutral-100">{card.lever}.</span></p>
      {:else if card.global}
        <p class="mt-3 text-sm muted">No local lever stops this. It follows the warming: choose another emissions path under the globe. {card.lever.replace(/^Global emissions;?\s*/, '')}</p>
      {:else}
        <button class="mt-3 w-full rounded-[3px] border px-3 py-2 text-left text-sm {pulled[card.id] != null ? 'border-brand bg-brand-soft' : 'border-neutral-300 hover:border-brand dark:border-neutral-700'}" onclick={() => pull(card)}>
          <span class="label">{pulled[card.id] != null ? `chosen in ${pulled[card.id]} · undo` : `choose otherwise, from ${Math.max(PLAY_FROM, year)}`}</span><br />{card.lever}
        </button>
        <p class="mt-1 text-xs muted">The last step of the chain in {LAST}: <span class="mono">{pct(harmOf(card.id, LAST - FIRST))}</span>{#if pulled[card.id] != null}, against <span class="mono">{pct(harmOf(card.id, LAST - FIRST, untouched))}</span> had it been left{/if}. Harm heals four times slower than it builds, so an early choice is worth more than a late one.</p>
      {/if}

      <div class="mt-3 text-xs">
        <span class="label">through</span>
        {#each card.shared as k}
          <span class="ml-1 inline-block rounded-[3px] px-1 {isPhysical(k) ? 'bg-neutral-100 dark:bg-neutral-800' : 'bg-brand-soft'}">{k}{#if run?.shared[k]}<span class="mono ml-1">{pct(run.shared[k][i])}</span>{/if}</span>
        {/each}
      </div>
      {#if linked.length}
        <p class="mt-2 text-xs muted">Joined by the arcs:
          {#each [...new Map(linked.map((l) => [l.card.id, l])).values()] as l, k}{k ? ', ' : ' '}<button class="text-brand hover:underline" onclick={() => (chosen = l.card.id)}>{l.card.title}</button> ({l.thing}){/each}.
        </p>
      {/if}
      {#if card.note}<p class="mt-2 text-xs muted">Note: {card.note}</p>{/if}
      <p class="mt-2 text-xs muted">Written from memory and not checked against a source. Bottom lines: {card.bottom.join(', ')}.</p>
      <button class="mt-2 text-xs text-brand hover:underline" onclick={() => (chosen = null)}>← the regions</button>
    {:else}
      <div class="label">The regions in {year}</div>
      <p class="mt-1 text-xs muted">Living systems: how intact, out of 100, by the cards in the region (an arranged score). People: how many live there and how long, from the simulator's run of <a class="text-brand hover:underline" href="/anselm/world-in-bioregions">the world in bioregions and states</a>, which does not feel the cards or the warming.</p>
      <div class="mt-2 space-y-1.5">
        {#each regionRows as r}
          <div>
            <button class="grid w-full grid-cols-[1fr_auto_auto] items-center gap-2 text-left text-sm hover:text-brand" onclick={() => (openRegion = openRegion === r.name ? null : r.name)}>
              <span>{r.name}</span>
              {#each [['living systems', r.nature]] as [name, v]}
                <span class="flex items-center gap-1" title={name}><span class="text-[10px] muted">{name}</span><span class="block h-1.5 w-12 rounded-[2px] bg-neutral-200 dark:bg-neutral-800"><span class="block h-1.5 rounded-[2px]" style="width:{pct(v)}%;background:{tone(1 - (v ?? 1))}"></span></span><span class="mono w-6 text-right text-xs">{pct(v)}</span></span>
              {/each}
              <span class="mono w-36 text-right text-xs tabular-nums">{#if peopleOf(r.name)}{peopleOf(r.name).people >= 1e9 ? (peopleOf(r.name).people / 1e9).toFixed(2) + ' bn' : Math.round(peopleOf(r.name).people / 1e6) + ' M'} · {Math.round(peopleOf(r.name).life)} yrs{/if}</span>
            </button>
            {#if openRegion === r.name}
              <div class="mb-2 ml-2 mt-1 flex flex-wrap gap-1">
                {#each world.cards.filter((c) => c.region === r.name) as c}
                  <button class="rounded-[3px] border border-neutral-300 px-1.5 text-xs hover:border-brand hover:text-brand dark:border-neutral-700" onclick={() => (chosen = c.id)}>{c.title}{#if !c.past} <span class="mono">{pct(harmOf(c.id))}</span>{/if}</button>
                {/each}
              </div>
            {/if}
          </div>
        {/each}
      </div>
      <p class="mt-4 text-xs muted">What is computed and what is arranged. The warming, the carbon dioxide and the tipping thresholds come from the simulator's Earth 2100 runs. The El Niño years are drawn from a seed (<button class="text-brand hover:underline" onclick={() => (seed += 1)}>draw again</button>, seed {seed}). Everything about the cards is arranged: one rule for all of them, with guessed constants, and the cases themselves are recalled. A pin's height and colour are the harm at the end of its chain. Grey pins are history.</p>
    {/if}
  </div>
</div>
