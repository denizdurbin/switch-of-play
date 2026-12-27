import { arrow, mark, moment, pitch, place } from './pitch.js'

const AT_ONCE = 2
const PATIENCE = 60000
const FOLLOWED = { box: 'into the box', none: 'not into the box', failed: 'not completed' }

const $ = (id) => document.getElementById(id)
const [picker, status, map, view, list] = ['team', 'status', 'map', 'moment', 'list'].map($)
const narrow = matchMedia('(max-width: 640px)')

let source, matches, teams
let team = '', chosen = '', arriving = false, loading = new AbortController()
let failed = [] // matches that did not load
let found = new Map() // event id -> what the list and the drawings need from StatsBomb

const pause = (time) => new Promise((done) => setTimeout(done, time))

async function read(path, signal) {
  for (let attempt = 0; ; attempt++) {
    try {
      const reply = await fetch(source + path, { signal: AbortSignal.any([signal, AbortSignal.timeout(PATIENCE)]) })
      if (!reply.ok) throw new Error(`${reply.status} for ${path}`)
      return await reply.json()
    } catch (error) {
      if (signal.aborted || attempt === 1) throw error
      await pause(1000)
    }
  }
}

function element(tag, text = '', attributes = {}) {
  const made = Object.assign(document.createElement(tag), attributes)
  made.append(text)
  return made
}

const day = (date) => new Date(`${date}T12:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })
const title = ({ home, score, away }) => `${home} ${score.join('–')} ${away}`
const surname = (name = '') => name.split(' ').slice(1).join(' ') || name
const count = (number, noun) => `${number} ${noun}${number === 1 ? '' : 'es'}`
const all = (name = team) => Object.values(teams[name]).flat()
const address = (id) => `?${new URLSearchParams(id ? { team, switch: id } : { team })}`

function describe() {
  const every = all()
  const arrived = every.filter(([, followed]) => followed !== 'failed')
  const box = arrived.filter(([, followed]) => followed === 'box').length
  const few = every.length < 30 ? ' Too few to show a pattern.' : ''
  $('summary').textContent = `${count(every.length, 'switch')} in ${count(Object.keys(teams[team]).length, 'match')}. ` +
    `${arrived.length} arrived. After ${box} of those the ball was in the box within 15 seconds.${few}`
}

const direction = () => (narrow.matches ? 'up the page' : 'to the right')

function drawMap() {
  const upright = narrow.matches
  const to = place(upright)
  const drawn = all().filter(([id]) => found.has(id))
  drawn.sort(([, a], [, b]) => (a === 'box') - (b === 'box'))
  const marks = drawn.map(([id, followed]) => mark(found.get(id).until, followed, to))
  const open = drawn.find(([id]) => id === chosen)
  if (open) marks.push(arrow(found.get(chosen).from, found.get(chosen).until, open[1] === 'box' ? 'way box' : 'way', to))
  const way = direction()
  $('way').textContent = way
  map.innerHTML = pitch(marks.join(''), { upright, label: `Where the switches by ${team} ended, attacking ${way}. The list below has them all.` })
}

function outline() {
  list.replaceChildren(
    ...Object.entries(teams[team]).map(([id, events]) => {
      const box = events.filter(([, followed]) => followed === 'box').length
      const section = element('details', '', { id: `match-${id}` })
      section.append(
        element('summary', `${matches[id].tournament}, ${matches[id].stage}: ${title(matches[id])}. ${count(events.length, 'switch')}, ${box} into the box`),
        element('div', events.length ? 'Loading' : 'No switches in open play.'),
      )
      return section
    }),
  )
}

function fill(match) {
  const table = element('table')
  const head = element('tr')
  for (const label of ['Time', 'From', 'To', 'Next 15 seconds']) head.append(element('th', label, { scope: 'col' }))
  table.append(element('thead', head), element('tbody'))
  for (const [id, followed, shot] of teams[team][match]) {
    const event = found.get(id)
    const row = element('tr')
    if (event) {
      const open = element('a', event.clock, { href: address(id) })
      open.dataset.id = id
      for (const cell of [open, event.passer, event.receiver ?? '', FOLLOWED[followed] + (shot ? ', shot' : '')]) row.append(element('td', cell))
    } else row.append(element('td', 'Not found in StatsBomb’s file', { colSpan: 4 }))
    table.tBodies[0].append(row)
  }
  $(`match-${match}`).querySelector('div').replaceChildren(table)
}

async function loadMatch(match, signal) {
  const wanted = new Set(teams[team][match].map(([id]) => id))
  if (!wanted.size) return
  const [events, lineups] = await Promise.all([read(`events/${match}.json`, signal), read(`lineups/${match}.json`, signal)])
  if (signal.aborted) return
  const names = new Map(lineups.flatMap((side) => side.lineup.map((p) => [p.player_id, p.player_nickname ?? p.player_name])))
  const receipts = new Map()
  for (const event of events) {
    if (event.type.name === 'Ball Receipt*') for (const id of event.related_events ?? []) receipts.set(id, event.id)
  }
  for (const event of events) {
    if (!wanted.has(event.id)) continue
    found.set(event.id, {
      match,
      clock: `${event.minute}:${String(event.second).padStart(2, '0')}`,
      from: event.location,
      until: event.pass.end_location,
      seconds: event.duration,
      passer: names.get(event.player.id),
      receiver: names.get(event.pass.recipient?.id),
      receipt: receipts.get(event.id),
    })
  }
  fill(match)
}

async function load(waiting) {
  loading.abort()
  loading = new AbortController()
  const { signal } = loading
  const total = Object.keys(teams[team]).length
  failed = []
  let left = waiting.length
  const report = () => {
    if (signal.aborted) return
    const lost = failed.length ? ` Not loaded: ${failed.map((id) => title(matches[id])).join(', ')}. ` : ''
    const loaded = `${total - left - failed.length} of ${total} matches loaded from StatsBomb.`
    status.replaceChildren(left ? loaded + lost : lost && `This map is incomplete. ${loaded}${lost}`)
    if (!left && lost) {
      const again = () => (status.focus(), load([...failed]))
      status.append(element('button', 'Try again', { type: 'button', onclick: again }))
    }
  }
  const work = async () => {
    for (let match; (match = waiting.shift()); ) {
      try {
        await loadMatch(match, signal)
      } catch {
        if (!signal.aborted) {
          failed.push(match)
          $(`match-${match}`).querySelector('div').replaceChildren('Not loaded.')
        }
      }
      if (signal.aborted) return
      left--
      report()
      drawMap()
      if (chosen && match === home(chosen)) show()
    }
  }
  report()
  await Promise.all(Array.from({ length: AT_ONCE }, work))
}

const home = (id) => Object.keys(teams[team]).find((match) => teams[team][match].some(([other]) => other === id))

function say(text) {
  view.replaceChildren(text && element('p', text))
}

async function show(moveThere = false) {
  for (const open of list.querySelectorAll('a')) {
    if (open.dataset.id === chosen) open.setAttribute('aria-current', 'true')
    else open.removeAttribute('aria-current')
  }
  if (!chosen) return say('')
  const match = home(chosen)
  if (!match) return say(`This link points to a switch that is not one of ${team}’s.`)
  const event = found.get(chosen)
  if (!event) return say(failed.includes(match) ? 'The match with this switch did not load.' : 'Loading this switch.')

  const { signal } = loading
  const id = chosen
  const [, followed, shot] = all().find(([other]) => other === id)
  const opponent = matches[match].home === team ? matches[match].away : matches[match].home
  const heading = element('h3', `${event.passer}${event.receiver ? ` to ${event.receiver}` : ''}, ${event.clock}`, { tabIndex: -1 })
  const next = followed === 'failed' ? 'The switch was not completed.' : `In the next 15 seconds: ${FOLLOWED[followed]}${shot ? ', with a shot' : ''}.`
  const facts = element('p', `${title(matches[match])}, ${day(matches[match].date)}. ${next}`)
  const back = element('a', 'Back to its place in the list', { href: `#match-${match}` })
  back.onclick = (click) => {
    click.preventDefault()
    list.querySelector(`a[data-id="${id}"]`).focus()
  }
  const pictures = element('div', 'Loading the players’ positions, about 1 MB.', { className: 'pair' })
  view.replaceChildren(heading, facts, pictures, element('p', back))
  $(`match-${match}`).open = true
  if (moveThere) heading.focus({ preventScroll: true })
  if (moveThere || arriving) view.scrollIntoView({ block: arriving ? 'start' : 'nearest' })
  arriving = false

  let frames
  try {
    frames = new Map((await read(`three-sixty/${match}.json`, signal)).map((frame) => [frame.event_uuid, frame]))
  } catch (error) {
    if (signal.aborted || id !== chosen) return
    if (error instanceof SyntaxError) return pictures.replaceChildren('StatsBomb’s file of positions for this match is damaged.')
    const again = element('button', 'Try again', { type: 'button', onclick: () => show() })
    return pictures.replaceChildren('The players’ positions did not load. ', again)
  }
  if (id !== chosen) return
  const drawings = [['The pass', frames.get(id), { from: event.from, until: event.until, box: followed === 'box', who: surname(event.passer) }]]
  // After a failed pass StatsBomb's next frame is often drawn from the opponent's side, so it is left out.
  if (followed !== 'failed') {
    drawings.push([`The arrival, ${event.seconds.toFixed(1)} seconds later`, frames.get(event.receipt), { who: surname(event.receiver) }])
  }
  pictures.replaceChildren(
    ...drawings.map(([caption, frame, options]) => {
      const figure = element('figure')
      if (frame) figure.innerHTML = moment(frame, { ...options, upright: narrow.matches, label: `${caption}: the players on camera` })
      figure.append(element('figcaption', frame ? caption : `${caption}. StatsBomb has no player positions for this.`))
      return figure
    }),
  )
  facts.append(` Filled circles are ${team}, open squares ${opponent}. ${team} attack ${direction()}. Grey is off camera.`)
}

function follow(moveThere = false) {
  const asked = new URLSearchParams(location.search)
  const next = Object.hasOwn(teams, asked.get('team') ?? '') ? asked.get('team') : ''
  chosen = asked.get('switch') ?? ''
  const moved = next !== team
  team = picker.value = next
  $('browse').hidden = !team
  if (!team) return loading.abort()
  if (moved) {
    found = new Map()
    describe()
    outline()
    load(Object.keys(teams[team]))
  }
  drawMap()
  show(moveThere)
}

function go(where) {
  if (where !== location.search) history.pushState(null, '', where || location.pathname)
  follow(true)
}

picker.addEventListener('change', () => go(picker.value && `?${new URLSearchParams({ team: picker.value })}`))

list.addEventListener('click', (event) => {
  const open = event.target.closest('tr')?.querySelector('a')
  if (!open || event.metaKey || event.ctrlKey || event.shiftKey) return
  event.preventDefault()
  go(address(open.dataset.id))
})

// The dots are small and close together, so a tap opens the nearest one.
map.addEventListener('click', (event) => {
  const drawing = map.firstChild
  const tap = new DOMPoint(event.clientX, event.clientY).matrixTransform(drawing.getScreenCTM().inverse())
  const to = place(narrow.matches)
  let [nearest, least] = ['', 5]
  for (const [id, { until }] of found) {
    const [x, y] = to(until)
    const away = Math.hypot(x - tap.x, y - tap.y)
    if (away < least) [nearest, least] = [id, away]
  }
  if (nearest) go(address(nearest))
})

addEventListener('popstate', () => follow())
narrow.addEventListener('change', () => team && follow())

try {
  const [games, ours] = await Promise.all(['matches', 'switches'].map(async (name) => (await fetch(`data/${name}.json`)).json()))
  matches = games
  teams = ours.teams
  source = `https://raw.githubusercontent.com/statsbomb/open-data/${ours.commit}/data/`
  for (const name of Object.keys(teams)) picker.append(element('option', `${name} (${all(name).length})`, { value: name }))
  picker.disabled = false
  follow()
  // A shared link is about a team or a moment, so go there, unless the reader has already started to scroll
  if (team) $('teams').scrollIntoView()
  arriving = Boolean(chosen)
  for (const kind of ['wheel', 'touchmove', 'keydown']) addEventListener(kind, () => (arriving = false), { once: true })
} catch {
  picker.after(element('p', 'The list of switches did not load. Reload the page to try again.'))
}
