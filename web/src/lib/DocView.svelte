<script>
  import Badge from './Badge.svelte'
  // One documentation page, rendered from its Markdown; an edit mode that saves through
  // the server. `doc=new` is the form for a new page.
  import { link, go } from './router.svelte.js'
  import { req, hello } from './socket.js'
  let writable = $state(false)
  hello().then((h) => { writable = !h.readonly })
  import { render, titleOf } from 'esimv1-viewer/markdown.js'
  import { stampOf, handleOf, day } from './stamp.js'

  let { path } = $props()
  const isNew = $derived(path === 'new')
  let md = $state(null)
  $effect(() => { if (md) { const t = titleOf(md); if (t) document.title = `${t} · esim` } })
  let error = $state(null)
  let editing = $state(false)
  let draft = $state('')
  let newPath = $state('')
  let busy = $state(false)
  let copied = $state(false)
  async function copy() { try { await navigator.clipboard.writeText(md); copied = true; setTimeout(() => (copied = false), 2000) } catch { copied = false } }

  async function load() {
    if (isNew) { md = ''; const today = new Date().toISOString().slice(0, 10); draft = `<!-- author: your name -->\n<!-- written: ${today} -->\n<!-- revised: ${today} -->\n<!-- revision: 1 -->\n# Title\n\nWhat this page is for, in a sentence.\n`; editing = true; return }
    try {
      const r = await fetch(`/docs/${path}.md`, { cache: 'no-store' })
      if (!r.ok) throw new Error(`no page at docs/${path}.md`)
      md = await r.text()
      draft = md
    } catch (e) { error = e.message }
  }
  async function save() {
    busy = true; error = null
    const p = isNew ? newPath.trim() : path
    try {
      await req('doc.save', { path: p, markdown: draft })
      if (isNew) go({ doc: p })
      else { md = draft; editing = false }
    } catch (e) { error = e.message } finally { busy = false }
  }
  $effect(() => { load() })
  const html = $derived(md === null ? '' : render(md))
  const stamp = $derived(md ? stampOf(md) : null)
  const pathOk = $derived(/^[a-z0-9][a-z0-9_-]*\/[a-z0-9][a-z0-9_-]*$/.test(newPath.trim()))
</script>

<a use:link={{ docs: true }} class="floating left-3 top-3 hover:text-brand">← docs</a>
<div class="floating right-3 top-3 flex items-center gap-3 mono text-xs select-none">
  {#if !isNew && md !== null && writable}
    <button class="hover:text-brand" onclick={() => { editing = !editing; draft = md }}>{editing ? 'cancel' : 'edit'}</button>
  {/if}
  <Badge />
</div>

{#if error && md === null}
  <p class="text-sm text-leak">{error}</p>
{:else if md === null}
  <p class="muted text-sm">loading…</p>
{:else if editing}
  <section class="max-w-3xl">
    {#if isNew}
      <h1 class="text-xl font-medium">New page</h1>
      <label class="mt-4 block text-sm">
        <span class="label">path</span>
        <input class="field mono mt-1 w-full" bind:value={newPath} placeholder="area/name" />
      </label>
      <p class="mono mt-1 text-xs {pathOk || !newPath ? 'muted' : 'text-leak'}">docs/{newPath || 'area/name'}.md · an area is yours once you write its first page</p>
    {:else}
      <div class="mono text-xs muted">docs/{path}.md</div>
    {/if}
    <textarea class="field mono mt-3 w-full min-h-[32rem] text-xs leading-relaxed" bind:value={draft} spellcheck="false"></textarea>
    {#if error}<p class="mt-2 text-sm text-leak">{error}</p>{/if}
    <div class="mt-3 flex items-center gap-3 text-sm">
      <button class="rounded-[3px] bg-brand px-3 py-1.5 text-white disabled:opacity-50" onclick={save} disabled={busy || !draft.trim() || (isNew && !pathOk)}>{busy ? 'saving…' : 'Save'}</button>
      <span class="text-xs muted">Markdown; the page is a file in the repo and nothing else</span>
    </div>
  </section>
{:else}
  <article class="doc max-w-3xl">
    <div class="mono mb-4 text-xs muted">
      <div>docs/{path}.md · <a href={`/docs/${path}.md`} target="_blank" rel="noopener" class="hover:text-brand" title="the plain Markdown file, to attach to a language model">plain file</a> · <button class="hover:text-brand" onclick={copy} title="copy the whole page as Markdown, to paste into a language model">{copied ? 'copied' : 'copy for a model'}</button></div>
      {#if stamp}
        {#snippet who(name)}{#if handleOf(name)}<a use:link={{ area: handleOf(name) }} class="hover:text-brand">@{handleOf(name)}</a>{:else}{name}{/if}{/snippet}
        <div class="mt-1" data-stamp>
          {#if stamp.author}written by {@render who(stamp.author)}{/if}{#if stamp.written}{' '}on {day(stamp.written)}{/if}{#if stamp.orderedBy}, ordered by {@render who(stamp.orderedBy)}{/if}{#if stamp.revisedBy}, revised by {@render who(stamp.revisedBy)}{/if}
          {#if stamp.revision} · revision {stamp.revision}{/if}{#if stamp.revised && stamp.revised !== stamp.written}, last changed {day(stamp.revised)}{/if}
        </div>
      {/if}
    </div>
    {@html html}
  </article>
{/if}
