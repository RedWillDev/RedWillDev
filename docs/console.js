const projects = [
  ['TypeScript', 'MCP Betterway', 'mcp-betterway', 'Connecter plusieurs serveurs MCP et choisir les outils accessibles à un assistant depuis un seul point d’entrée.'],
  ['C', 'push_swap', 'pushswap', 'Trier des nombres avec deux piles et un jeu limité d’opérations. Un défi du cursus de 42.'],
  ['Python', 'Python et jardinage', 'Python-Fundamentals-Through-Garden-Data', 'Explorer les bases de Python en manipulant des données de jardin.']
]
const get = id => document.getElementById(id)
let index = 0
function show(step) {
  index = (index + step + projects.length) % projects.length
  const [language, name, repo, description] = projects[index]
  get('counter').textContent = (index + 1) + ' / ' + projects.length
  get('language').textContent = language
  get('project').textContent = name
  get('description').textContent = description
  get('link').href = 'https://github.com/RedWillDev/' + repo
}
show(0)
get('prev').onclick = () => show(-1)
get('next').onclick = () => show(1)
document.addEventListener('keydown', event => {
  if (event.altKey || event.metaKey || event.ctrlKey) return
  if (event.key === 'ArrowRight') show(1)
  if (event.key === 'ArrowLeft') show(-1)
})
function toggle(id, off, on, className) {
  const button = get(id)
  button.onclick = () => {
    const active = button.getAttribute('aria-pressed') !== 'true'
    button.setAttribute('aria-pressed', active)
    if (className) document.body.classList.toggle(className, active)
    const label = button.querySelector('b') || button
    label.textContent = active ? on : off
    if (id === 'reactor') button.setAttribute('aria-label', label.textContent + ' le réacteur')
  }
}
toggle('night', 'Nuit', 'Crépuscule', 'night')
toggle('motion', 'Pause', 'Reprendre', 'paused')
toggle('reactor', 'Activer', 'Éteindre')
if (matchMedia('(prefers-reduced-motion: reduce)').matches) get('motion').click()
