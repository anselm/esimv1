<script>
  // The land in bioregions on a globe, with the world model's runs played over them. What is measured: the
  // bioregions (grouped from RESOLVE's ecoregions), the people in each (WorldPop), the states that share each, the
  // state of nature (RESOLVE's classes), today's life expectancy and income (statistics of states, carried to the
  // bioregion by where people live). What is arranged: how the one-world model's rise and fall is shared out
  // between places (`lifeAt` below). The page says which is which.
  import * as THREE from 'three'
  import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
  import { link } from './router.svelte.js'

  const q = new URLSearchParams(location.search)
  const FIRST = 1900, LAST = 2099, TODAY = 2023
  let data = $state(null), limits = $state(null), error = $state(null)
  let runId = $state(q.get('run') ?? 'standard')
  let year = $state(Math.max(FIRST, Math.min(LAST, Number(q.get('y')) || TODAY)))
  let mode = $state(['life', 'nature', 'states'].includes(q.get('show')) ? q.get('show') : 'life')
  let chosen = $state(Number(q.get('r')) || null)
  let playing = $state(false)
  let canvas = $state(null), box = $state(null), width = $state(600), ready = $state(0)
  let three = null
  const height = $derived(Math.max(320, Math.min(width, 620)))

  $effect(() => { document.title = 'The land in bioregions · esim' })
  $effect(() => {
    Promise.all(['/world/bioregions.json', '/world/limits.json'].map((u) => fetch(u).then((r) => r.json())))
      .then(([b, l]) => { data = b; limits = l }).catch((e) => { error = e.message })
  })
  $effect(() => {
    const p = new URLSearchParams()
    if (runId !== 'standard') p.set('run', runId)
    if (year !== TODAY) p.set('y', year)
    if (mode !== 'life') p.set('show', mode)
    if (chosen) p.set('r', chosen)
    const s = p.toString(); history.replaceState(null, '', location.pathname + (s ? '?' + s : ''))
  })
  $effect(() => {
    if (!playing) return
    const id = setInterval(() => { if (year >= LAST) playing = false; else year += 1 }, 110)
    return () => clearInterval(id)
  })

  const run = $derived(limits?.runs.find((r) => r.id === runId) ?? limits?.runs[0] ?? null)
  const standard = $derived(limits?.runs.find((r) => r.id === 'standard') ?? limits?.runs[0] ?? null)
  const byId = $derived(data ? Object.fromEntries(data.regions.map((r) => [r.id, r])) : {})
  const region = $derived(chosen ? byId[chosen] ?? null : null)
  const i = $derived(year - FIRST)

  // How hard a change in the world's average falls on each bioregion: 1.5 for the poorest person's region, 0.5 for
  // the richest, 1 on average over people. A guess, stated on the page: when the world has less, the poor are outbid.
  const weight = $derived.by(() => {
    if (!data) return {}
    const rows = data.regions.filter((r) => r.income != null && r.people > 0).sort((a, b) => a.income - b.income)
    const total = rows.reduce((s, r) => s + r.people, 0), out = {}
    let below = 0
    for (const r of rows) { out[r.id] = 1.5 - (below + r.people / 2) / total; below += r.people }
    return out
  })
  // Today's measured figure for the place, moved by the model's change since today. The standard run stands for today.
  function lifeAt(r, k = i, of = run) {
    if (!r || r.life == null || !of || !standard) return null
    return Math.max(20, Math.min(90, r.life + (of.life[k] - standard.life[TODAY - FIRST]) * (weight[r.id] ?? 1)))
  }

  const VIRIDIS = [[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]]
  const NATURE = { 1: [26, 127, 90], 2: [127, 191, 123], 3: [230, 196, 92], 4: [192, 96, 58] }
  const NATURE_WORDS = { 1: 'half or more is protected', 2: 'could reach half protected', 3: 'could recover', 4: 'imperiled' }
  const ramp = (stops, t) => { const x = Math.max(0, Math.min(0.9999, t)) * (stops.length - 1), k = Math.floor(x), f = x - k; return stops[k].map((v, j) => Math.round(v + (stops[k + 1][j] - v) * f)) }
  const LIFE_LO = 30, LIFE_HI = 85
  const css = (c) => `rgb(${c[0]},${c[1]},${c[2]})`
  function colourOf(r) {
    if (mode === 'nature') return NATURE[Math.max(1, Math.min(4, Math.round(r.nature)))]
    if (mode === 'states') { const top = r.countries[0]; return r.people > 0 && top ? ramp([[236, 240, 240], [14, 154, 166], [10, 60, 80]], (1 - top.people / r.people) / 0.75) : null }
    const v = lifeAt(r); return v == null ? null : ramp(VIRIDIS, (v - LIFE_LO) / (LIFE_HI - LIFE_LO))
  }

  function xyz(lat, lon, r = 1) {
    const phi = ((90 - lat) * Math.PI) / 180, theta = ((lon + 180) * Math.PI) / 180
    return new THREE.Vector3(-r * Math.sin(phi) * Math.cos(theta), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(theta))
  }

  $effect(() => {
    if (!box) return
    const ro = new ResizeObserver(() => { width = box.clientWidth })
    ro.observe(box); width = box.clientWidth
    return () => ro.disconnect()
  })

  $effect(() => {
    if (!canvas || !data) return
    const dark = matchMedia('(prefers-color-scheme: dark)').matches
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true })
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
    const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(36, 1, 0.05, 50)
    const start = byId[chosen]?.at ?? [20, 60]
    camera.position.copy(xyz(start[0] * 0.7, start[1], 3.4))
    const [W, H] = data.grid
    const lut = new THREE.DataTexture(new Uint8Array(1024 * 4), 1024, 1, THREE.RGBAFormat); lut.magFilter = lut.minFilter = THREE.NearestFilter
    const uniforms = { ids: { value: null }, lut: { value: lut }, texel: { value: new THREE.Vector2(1 / W, 1 / H) }, sel: { value: 0 }, has: { value: 0 },
      sea: { value: new THREE.Color(dark ? 0x12161b : 0xdfe8f0) }, ink: { value: new THREE.Color(dark ? 0xffffff : 0x111111) }, edge: { value: new THREE.Color(dark ? 0x0c0f12 : 0xffffff) } }
    const material = new THREE.ShaderMaterial({ uniforms,
      vertexShader: 'varying vec2 vUv; varying float vFace; void main(){ vUv = uv; vec4 p = modelViewMatrix * vec4(position, 1.0); vFace = max(dot(normalize(normalMatrix * normal), normalize(-p.xyz)), 0.0); gl_Position = projectionMatrix * p; }',
      fragmentShader: `uniform sampler2D ids, lut; uniform vec2 texel; uniform float sel, has; uniform vec3 sea, ink, edge; varying vec2 vUv; varying float vFace;
        float idAt(vec2 uv){ vec4 c = texture2D(ids, uv); return floor(c.r * 255.0 + 0.5) + floor(c.g * 255.0 + 0.5) * 256.0; }
        void main(){
          if (has < 0.5) { gl_FragColor = vec4(sea, 1.0); return; }
          float id = idAt(vUv), a = idAt(vUv + vec2(texel.x, 0.0)), b = idAt(vUv + vec2(0.0, texel.y)), c = idAt(vUv - vec2(texel.x, 0.0)), d = idAt(vUv - vec2(0.0, texel.y));
          vec3 col = id < 0.5 ? sea : texture2D(lut, vec2((id + 0.5) / 1024.0, 0.5)).rgb;
          if (id > 0.5 && (a != id || b != id)) col = mix(col, edge, 0.55);
          if (sel > 0.5) {
            bool me = abs(id - sel) < 0.5;
            bool rim = (abs(a - sel) < 0.5) != me || (abs(b - sel) < 0.5) != me || (abs(c - sel) < 0.5) != me || (abs(d - sel) < 0.5) != me;
            if (rim) col = ink; else if (!me && id > 0.5) col = mix(col, sea, 0.35);
          }
          gl_FragColor = vec4(col * (0.80 + 0.20 * vFace), 1.0);
        }` })
    scene.add(new THREE.Mesh(new THREE.SphereGeometry(1, 128, 96), material))

    // the bioregion of every tenth of a degree: the picture's red and green are the id
    const img = new Image(); let pixels = null
    img.onload = () => {
      if (!three) return
      const tex = new THREE.Texture(img); tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.colorSpace = THREE.NoColorSpace; tex.needsUpdate = true
      uniforms.ids.value = tex; uniforms.has.value = 1
      const cv = document.createElement('canvas'); cv.width = W; cv.height = H
      const ctx = cv.getContext('2d', { willReadFrequently: true }); ctx.drawImage(img, 0, 0); pixels = ctx
      ready = Date.now()
    }
    img.src = '/world/bioregions.png'

    // the states, as thin lines over the bioregions
    fetch('/docs/country-outlines.json').then((r) => (r.ok ? r.json() : null)).then((rings) => {
      if (!rings || !three) return
      const seg = []
      for (const list of Object.values(rings)) for (const ring of list) for (let k = 0; k + 1 < ring.length; k++) {
        const a = xyz(ring[k][1], ring[k][0], 1.0015), b = xyz(ring[k + 1][1], ring[k + 1][0], 1.0015); seg.push(a.x, a.y, a.z, b.x, b.y, b.z)
      }
      scene.add(new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(seg, 3)), new THREE.LineBasicMaterial({ color: dark ? 0xffffff : 0x000000, transparent: true, opacity: dark ? 0.5 : 0.55 })))
    }).catch(() => {})

    const controls = new OrbitControls(camera, canvas)
    controls.enableDamping = true; controls.enablePan = false; controls.minDistance = 1.25; controls.maxDistance = 6; controls.rotateSpeed = 0.6
    controls.autoRotate = !chosen; controls.autoRotateSpeed = 0.3
    const raycaster = new THREE.Raycaster(); let down = null
    const onDown = (ev) => { controls.autoRotate = false; down = [ev.clientX, ev.clientY] }
    const onUp = (ev) => {
      if (!down || !pixels || Math.hypot(ev.clientX - down[0], ev.clientY - down[1]) > 5) return
      const r = canvas.getBoundingClientRect()
      raycaster.setFromCamera(new THREE.Vector2(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1), camera)
      const hit = raycaster.intersectObject(scene.children[0])[0]
      if (!hit) { chosen = null; return }
      const px = pixels.getImageData(Math.min(W - 1, Math.floor(hit.uv.x * W)), Math.min(H - 1, Math.floor((1 - hit.uv.y) * H)), 1, 1).data
      chosen = px[0] + px[1] * 256 || null
    }
    canvas.addEventListener('pointerdown', onDown); canvas.addEventListener('pointerup', onUp)
    three = { renderer, camera, controls, lut, uniforms, want: null }
    let raf
    const tick = () => {
      raf = requestAnimationFrame(tick)
      if (three.want) { const to = three.want.clone().multiplyScalar(camera.position.length()); camera.position.lerp(to, 0.08).setLength(to.length()); if (camera.position.distanceTo(to) < 0.01) three.want = null }
      controls.update(); renderer.render(scene, camera)
    }
    tick()
    return () => { cancelAnimationFrame(raf); canvas.removeEventListener('pointerdown', onDown); canvas.removeEventListener('pointerup', onUp); controls.dispose(); renderer.dispose(); three = null }
  })

  $effect(() => {
    void ready
    if (!three) return
    three.renderer.setSize(width, height, false); three.camera.aspect = width / height; three.camera.updateProjectionMatrix()
  })
  $effect(() => {                         // the colours of the year, one per bioregion
    void ready; void i; void mode; void run
    if (!three || !data) return
    const dark = matchMedia('(prefers-color-scheme: dark)').matches, none = dark ? [58, 62, 68] : [200, 204, 208], px = three.lut.image.data
    for (const r of data.regions) { const c = colourOf(r) ?? none; px.set([c[0], c[1], c[2], 255], r.id * 4) }
    three.lut.needsUpdate = true
  })
  $effect(() => {
    void ready
    if (!three) return
    three.uniforms.sel.value = chosen ?? 0
    if (region) { three.want = xyz(region.at[0], region.at[1]).normalize(); three.controls.autoRotate = false }
  })

  const big = (n) => (n >= 1e9 ? (n / 1e9).toFixed(2) + ' billion' : n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 0 : 1) + ' million' : n >= 1e3 ? Math.round(n / 1e3) + ' thousand' : String(Math.round(n)))
  const said = $derived(run ? run.said.filter((s) => s[0] <= year).slice(-2).reverse() : [])
  const ranked = $derived.by(() => {
    if (!data || !run) return []
    return data.regions.filter((r) => r.life != null && r.people > 2e7).map((r) => ({ r, now: lifeAt(r), today: r.life })).sort((a, b) => (a.now - a.today) - (b.now - b.today))
  })
  const spark = $derived.by(() => {
    if (!region || region.life == null || !run) return null
    const X = (k) => (k / (LAST - FIRST)) * 280, Y = (v) => 70 - ((v - 20) / 70) * 70
    const path = (of) => of.life.map((_, k) => `${k ? 'L' : 'M'}${X(k).toFixed(1)},${Y(lifeAt(region, k, of)).toFixed(1)}`).join('')
    return { run: path(run), standard: run.id === 'standard' ? null : path(standard), x: X(i), y: Y(lifeAt(region)), today: X(TODAY - FIRST) }
  })
</script>

<a use:link={{}} class="floating left-3 top-3 hover:text-brand">← esim</a>

<h1 class="text-xl font-medium">The land in bioregions</h1>
<p class="mt-1 max-w-3xl text-sm muted">The coloured patches are {data?.regions.length ?? ''} bioregions: stretches of land that share a climate and a kind of living cover. The thin lines are states. People live in the first and are counted, taxed and fed by the second. Tap a patch to see who lives there and which states share it, then move the year to see one run of a world model fall on it. This is a sketch.</p>

{#if error}<p class="mt-6 text-sm text-leak">{error}</p>{/if}

<div class="mt-4 grid gap-6 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
  <div>
    <div bind:this={box} class="relative select-none overflow-hidden">
      <canvas bind:this={canvas} style="width:100%;height:{height}px;touch-action:none" aria-label="A globe of the land in bioregions, with the outlines of states"></canvas>
    </div>

    <div class="mt-2 flex flex-wrap items-center gap-1.5 text-xs">
      <span class="label mr-1">colour by</span>
      {#each [['life', 'years of life'], ['nature', 'state of nature'], ['states', 'how many states share it']] as [id, words]}
        <button class="rounded-[3px] border px-2 py-0.5 {mode === id ? 'border-brand text-brand' : 'border-neutral-300 hover:border-brand dark:border-neutral-700'}" onclick={() => (mode = id)}>{words}</button>
      {/each}
    </div>
    <div class="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs">
      {#if mode === 'life'}
        <span class="muted">a life of</span>
        <span class="flex items-center gap-1"><span class="mono">{LIFE_LO}</span><span class="block h-2 w-40 rounded-[2px]" style="background:linear-gradient(to right,{VIRIDIS.map(css).join(',')})"></span><span class="mono">{LIFE_HI} years</span></span>
        <span class="flex items-center gap-1"><span class="block h-2 w-3 rounded-[2px] bg-neutral-300 dark:bg-neutral-600"></span><span class="muted">no figure</span></span>
      {:else if mode === 'nature'}
        {#each [1, 2, 3, 4] as k}<span class="flex items-center gap-1"><span class="block h-2 w-3 rounded-[2px]" style="background:{css(NATURE[k])}"></span>{NATURE_WORDS[k]}</span>{/each}
      {:else}
        <span class="flex items-center gap-1"><span class="muted">one state holds nearly everyone</span><span class="block h-2 w-32 rounded-[2px]" style="background:linear-gradient(to right,rgb(236,240,240),rgb(14,154,166),rgb(10,60,80))"></span><span class="muted">no state holds more than a quarter</span></span>
      {/if}
    </div>

    {#if mode === 'life'}
      <div class="mt-3 flex flex-wrap items-center gap-x-3 gap-y-2 text-sm">
        <button class="rounded-[3px] border border-neutral-300 px-2 py-0.5 hover:border-brand hover:text-brand dark:border-neutral-700" onclick={() => { if (year >= LAST) year = TODAY; playing = !playing }}>{playing ? 'pause' : 'play'}</button>
        <span class="mono text-lg">{year}</span>
        <input class="min-w-40 flex-1 accent-[var(--color-brand)]" type="range" min={FIRST} max={LAST} bind:value={year} aria-label="year" />
      </div>
      <div class="mt-2 flex flex-wrap gap-1.5 text-xs">
        {#each limits?.runs ?? [] as r}
          <button class="rounded-[3px] border px-2 py-0.5 text-left {r.id === runId ? 'border-brand text-brand' : 'border-neutral-300 hover:border-brand dark:border-neutral-700'}" onclick={() => (runId = r.id)}>{r.title}</button>
        {/each}
      </div>
      {#if run}
        <p class="mt-2 text-sm">
          <span class="muted">In {year}, in the run</span> <a class="text-brand hover:underline" href={run.run}>{run.id}</a><span class="muted">, the model's world has</span>
          <span class="mono">{big(run.people[i])}</span> <span class="muted">people,</span>
          <span class="mono">{Math.round((run.food[i] / 230) * 100)}%</span> <span class="muted">of the food a person needs, and</span>
          <span class="mono">{Math.round(run.resources[i] * 100)}%</span> <span class="muted">of its resources left.</span>
        </p>
        {#each said as s, k}<p class="mt-1 text-sm {k ? 'muted' : ''}">{s[1]}</p>{/each}
      {/if}
    {/if}
  </div>

  <div class="min-w-0">
    {#if region}
      <div class="label">{region.realm} · {region.biome}</div>
      <h2 class="text-lg font-medium">{region.name}</h2>
      <p class="text-sm muted">{big(region.people)} people on {big(region.area_km2)} square kilometres{region.ecoregions > 1 ? `, ${region.ecoregions} ecoregions, among them ${region.largest.slice(1, 3).join(' and ')}` : ''}.</p>

      {#if region.life != null && run}
        <div class="mt-3 grid grid-cols-2 gap-3">
          <div><span class="mono block text-2xl">{Math.round(lifeAt(region))}</span><span class="block text-xs muted">years of life here in {year}, in this run</span></div>
          <div><span class="mono block text-2xl">{Math.round(region.life)}</span><span class="block text-xs muted">years today, as its states report</span></div>
        </div>
        {#if spark}
          <svg viewBox="0 0 280 74" class="mt-2 block w-full max-w-sm" role="img" aria-label="Years of life in this bioregion from 1900 to 2099 in this run">
            <line x1={spark.today} x2={spark.today} y1="0" y2="70" stroke="currentColor" stroke-opacity="0.25" stroke-dasharray="2 3" />
            {#if spark.standard}<path d={spark.standard} fill="none" stroke="currentColor" stroke-opacity="0.35" stroke-width="1" />{/if}
            <path d={spark.run} fill="none" stroke="var(--color-brand)" stroke-width="1.5" />
            <circle cx={spark.x} cy={spark.y} r="3" fill="var(--color-brand)" />
          </svg>
          <p class="text-xs muted">1900 to 2099. The dashed line is today.{spark.standard ? ' The grey line is the standard run.' : ''}</p>
        {/if}
      {:else}
        <p class="mt-3 text-sm muted">The states that share this place report no life expectancy for most of its people, so the model's run is not drawn here.</p>
      {/if}

      <div class="mt-4 label">The states that share it, by people</div>
      <div class="mt-1 space-y-1">
        {#each region.countries.filter((c) => c.people > 0) as c}
          <div class="grid grid-cols-[minmax(0,9rem)_1fr_auto] items-center gap-2 text-sm">
            <span class="truncate">{c.name}</span>
            <span class="block h-1.5 rounded-[2px] bg-neutral-200 dark:bg-neutral-800"><span class="block h-1.5 rounded-[2px] bg-brand" style="width:{Math.max(1, (c.people / region.people) * 100)}%"></span></span>
            <span class="mono text-xs tabular-nums">{Math.round((c.people / region.people) * 100)}%</span>
          </div>
        {/each}
      </div>
      <p class="mt-3 text-sm"><span class="label">nature</span> <span class="ml-1 inline-block h-2 w-3 rounded-[2px] align-middle" style="background:{css(NATURE[Math.max(1, Math.min(4, Math.round(region.nature)))])}"></span> {NATURE_WORDS[Math.max(1, Math.min(4, Math.round(region.nature)))]} <span class="muted">(the mapmakers' own class, averaged by area: {region.nature.toFixed(1)} on a scale from 1, half protected, to 4, imperiled)</span></p>
      {#if region.income != null}<p class="mt-1 text-sm"><span class="label">income</span> about <span class="mono">${big(region.income)}</span> a person a year, as its states report. <span class="muted">When the world has less, this run takes {(weight[region.id] ?? 1) > 1.1 ? 'more than the average' : (weight[region.id] ?? 1) < 0.9 ? 'less than the average' : 'about the average'} from here ({(weight[region.id] ?? 1).toFixed(2)} times).</span></p>{/if}
      <p class="mt-2 text-xs muted">The name is that of the largest ecoregion in the group, which is not always where most of its people live.</p>
      <button class="mt-2 text-xs text-brand hover:underline" onclick={() => (chosen = null)}>← all bioregions</button>
    {:else if data}
      {#if mode === 'life' && ranked.length}
        <div class="label">Where this run falls hardest by {year}</div>
        <p class="mt-1 text-xs muted">Years of life against today, among bioregions with more than 20 million people.</p>
        <div class="mt-2 space-y-1">
          {#each [...ranked.slice(0, 7), ...ranked.slice(-3)] as row, k}
            {#if k === 7}<div class="label pt-2">and least</div>{/if}
            <button class="grid w-full grid-cols-[1fr_auto_auto] items-baseline gap-2 text-left text-sm hover:text-brand" onclick={() => (chosen = row.r.id)}>
              <span class="truncate">{row.r.name}</span>
              <span class="text-xs muted">{row.r.countries.slice(0, 2).map((c) => c.iso3).join(', ')}</span>
              <span class="mono w-24 text-right tabular-nums">{Math.round(row.today)} → {Math.round(row.now)}</span>
            </button>
          {/each}
        </div>
      {:else}
        <div class="label">The most crowded bioregions</div>
        <div class="mt-2 space-y-1">
          {#each [...data.regions].sort((a, b) => b.people - a.people).slice(0, 10) as r}
            <button class="grid w-full grid-cols-[1fr_auto] items-baseline gap-2 text-left text-sm hover:text-brand" onclick={() => (chosen = r.id)}>
              <span class="truncate">{r.name}</span><span class="mono text-xs tabular-nums">{big(r.people)} · {r.countries.filter((c) => c.people > 0.05 * r.people).length} state{r.countries.filter((c) => c.people > 0.05 * r.people).length === 1 ? '' : 's'}</span>
            </button>
          {/each}
        </div>
      {/if}
      <p class="mt-4 text-xs muted">What is measured and what is arranged. The bioregions are this project's own grouping, by a stated rule, of the 846 ecoregions of RESOLVE Ecoregions 2017; they are not One Earth's bioregions. The people are WorldPop's count for 2020, placed by where they live. Life expectancy and income are statistics of states (World Bank), carried to a bioregion as the average over the people in it: that is what the states donate, and it hides every difference inside a state. The state of nature is the ecoregion map's own class.</p>
      <p class="mt-2 text-xs muted">The run is a model of the world as one place, <a class="text-brand hover:underline" href="/anselm/limits-to-growth">The limits to growth, replayed</a>. It has no places in it. This page shares its rise and fall out between bioregions by one rule: each starts from today's reported figure and moves by the model's change since 2023, one and a half times as much for the poorest and half as much for the richest. That rule is a guess. The model itself is already behind the record: it has 58 years of life in 2023 where the world has 73. Nothing here is a forecast for a place.</p>
      <p class="mt-2 text-xs muted">Sources: {data.source}</p>
    {/if}
  </div>
</div>
