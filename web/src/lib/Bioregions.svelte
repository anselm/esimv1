<script>
  // The page at /bioregions: the globe of bioregions (the viewer's component) on its own, with its year bar and runs.
  import Globe from 'esimv1-viewer/Bioregions.svelte'
  import { link } from './router.svelte.js'
  $effect(() => { document.title = 'The land in bioregions · esim' })
</script>

<a use:link={{}} class="floating left-3 top-3 hover:text-brand">← esim</a>
<Globe />
