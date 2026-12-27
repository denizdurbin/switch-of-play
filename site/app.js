import { arrow, moment, pitch, place } from './pitch.js'

const RAW = `https://raw.githubusercontent.com/statsbomb/open-data/${document.body.dataset.commit}/data/`
const AT_ONCE = 4
const FOLLOWED = { box: 'into the box', none: 'not into the box', failed: 'not completed' }

const $ = (id) => document.getElementById(id)
const [picker, status, map, view, list] = ['team', 'status', 'map', 'moment', 'list'].map($)
const narrow = matchMedia('(max-width: 640px)')

let matches, switches, loading
let team = '', chosen = '', found = new Map() // event id -> what the lists and drawings need

async function read(path, signal) {
  for (let attempt = 0; ; attempt++) {
    try {
      const limit = AbortSignal.any([signal, AbortSignal.timeout(20000)])
      const reply = await fetch(RAW + path, { signal: limit })
      if (!reply.ok) throw new Error(`${reply.status} for ${path}`)
      return await reply.json()
    } catch (error) {
      if (signal.aborted || attempt === 1) throw error
    }
  }
}

function element(tag, text = '', attributes = {}) {
  const made = Object.assign(document.createElement(tag), attributes)
  made.append(text)
  return made
}

const day = (date) => new Date(`${date}T12:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })
const title = (m) => `${m.home} ${m.score.join('–')} ${m.away}`
const count = (number, noun) => `${number} ${noun}${number === 1 ? '' : 'es'}`
const all = (name = team) => Object.values(switches[name]).flat()

function describe() {
  const every = all()
  const arrived = every.filter(([, followed]) => followed !== 'failed')
  const box = arrived.filter(([, followed]) => followed === 'box').length
  const games = Object.keys(switches[team]).length
  let text = `${count(every.length, 'switch')} in ${count(games, 'match')}. ${arrived.length} arrived, and ${box} of those were followed by the ball in the box.`
  if (every.length < 30) text += ' Too few to read a pattern into.'
  $('summary').textContent = text
}

function drawMap() {
  const to = place(narrow.matches)
  const order = { failed: 0, none: 1, box: 2 }
  const drawn = all()
    .filter(([id]) => found.has(id))
    .sort((a, b) => order[a[1]] - order[b[1]])
    .map(([id, followed]) => arrow(found.get(id).from, found.get(id).until, `switch ${followed}${id === chosen ? ' chosen' : ''}`, to, id))
  map.innerHTML = pitch(drawn.join(''), { upright: narrow.matches, label: `Every switch by ${team}, attacking ${narrow.matches ? 'up' : 'to the right'}` })
}

function link(id) {
  return `?${new URLSearchParams(id ? { team, switch: id } : { team })}`
}

function fill(match) {
  const rows = switches[team][match].map(([id, followed, shot]) => {
    const row = element('tr')
    const event = found.get(id)
    if (!event) return row.append(element('td', 'Not found in StatsBomb’s file', { colSpan: 4 })), row
    const open = element('a', event.clock, { href: link(id) })
    open.dataset.id = id
    if (id === chosen) open.setAttribute('aria-current', 'true')
    const after = FOLLOWED[followed] + (shot ? ', shot' : '')
    for (const cell of [open, event.passer, event.receiver ?? '', after]) row.append(element('td', cell))
    return row
  })
  const table = element('table')
  const head = element('tr')
  for (const label of ['Time', 'From', 'To', 'Next 15 seconds']) head.append(element('th', label, { scope: 'col' }))
  table.append(element('thead', head), element('tbody'))
  table.tBodies[0].append(...rows)
  const section = $(`match-${match}`)
  section.querySelector('table, p')?.remove()
  if (rows.length) section.append(table)
}

function outline() {
  list.replaceChildren(
    ...Object.entries(switches[team]).map(([id, events]) => {
      const box = events.filter(([, followed]) => followed === 'box').length
      const section = element('details', '', { id: `match-${id}` })
      const { stage, tournament, date } = matches[id]
      section.append(element('summary', `${title(matches[id])}: ${count(events.length, 'switch')}, ${box} into the box`))
      section.append(element('p', events.length ? 'Loading' : 'None in open play', {}))
      section.title = `${tournament}, ${stage}, ${day(date)}`
      return section
    }),
  )
}

async function loadMatch(match, signal) {
  const wanted = new Set(switches[team][match].map(([id]) => id))
  if (!wanted.size) return
  const [events, lineups] = await Promise.all([read(`events/${match}.json`, signal), read(`lineups/${match}.json`, signal)])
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
}

async function loadTeam() {
  loading?.abort()
  loading = new AbortController()
  const { signal } = loading
  found = new Map()
  view.replaceChildren()
  describe()
  outline()
  drawMap()
  const waiting = Object.keys(switches[team])
  const total = waiting.length
  const missing = []
  let done = 0
  const report = () => {
    if (signal.aborted) return
    status.textContent = done < total ? `${done} of ${total} matches loaded from StatsBomb.` : ''
    if (done < total || !missing.length) return
    const lost = missing.map((id) => title(matches[id])).join(', ')
    status.textContent = `This map is incomplete. ${missing.length} of ${total} matches did not load: ${lost}. `
    const again = element('button', 'Try again', { type: 'button', onclick: loadTeam })
    status.append(again)
  }
  report()
  const work = async () => {
    for (let match; (match = waiting.shift()); ) {
      try {
        await loadMatch(match, signal)
        if (signal.aborted) return
        fill(match)
        drawMap()
        if (found.has(chosen) && found.get(chosen).match === match) show()
      } catch {
        if (signal.aborted) return
        missing.push(match)
        $(`match-${match}`).querySelector('p').textContent = 'Did not load'
      }
      done++
      report()
    }
  }
  await Promise.all(Array.from({ length: AT_ONCE }, work))
}

async function show() {
  const event = found.get(chosen)
  const { signal } = loading
  const id = chosen
  $(`match-${event.match}`).open = true
  const m = matches[event.match]
  const [, followed, shot] = all().find(([other]) => other === id)
  const heading = element('h3', `${event.passer}${event.receiver ? ` to ${event.receiver}` : ''}, ${event.clock}`, { tabIndex: -1 })
  const facts = element('p', `${title(m)}, ${day(m.date)}. The next 15 seconds: ${FOLLOWED[followed]}${shot ? ', with a shot' : ''}.`)
  const pictures = element('div', 'Loading the players’ positions, about 1 MB', { className: 'pair' })
  view.replaceChildren(heading, facts, pictures)
  heading.focus({ preventScroll: true })
  view.scrollIntoView({ block: 'nearest' })
  try {
    const frames = new Map((await read(`three-sixty/${event.match}.json`, signal)).map((frame) => [frame.event_uuid, frame]))
    if (id !== chosen) return
    const upright = narrow.matches
    const opponent = m.home === team ? m.away : m.home
    const made = [
      [frames.get(id), { from: event.from, until: event.until, who: event.passer }, 'The pass'],
      [frames.get(event.receipt), { who: event.receiver ?? '' }, `The arrival, ${event.seconds.toFixed(1)} seconds later`],
    ].filter(([frame]) => frame)
    if (!made.length) return pictures.replaceChildren('StatsBomb has no player positions for this moment.')
    pictures.replaceChildren(
      ...made.map(([frame, options, caption]) => {
        const figure = element('figure')
        figure.innerHTML = moment(frame, { ...options, upright, label: `${caption}: players on camera` })
        figure.append(element('figcaption', caption))
        return figure
      }),
    )
    facts.append(` Filled circles are ${team}, open squares ${opponent}. Grey is out of the camera’s view.`)
  } catch {
    if (!signal.aborted && id === chosen) pictures.replaceChildren('The players’ positions did not load.')
  }
}

function choose(id) {
  chosen = id
  drawMap()
  for (const open of list.querySelectorAll('a')) open.toggleAttribute('aria-current', open.dataset.id === id)
  if (found.has(id)) show()
  else view.replaceChildren()
}

function follow() {
  const asked = new URLSearchParams(location.search)
  const next = switches[asked.get('team')] ? asked.get('team') : ''
  const moved = next !== team
  team = picker.value = next
  $('browse').hidden = !team
  if (!team) return
  if (moved) {
    chosen = asked.get('switch') ?? ''
    loadTeam()
  } else choose(asked.get('switch') ?? '')
}

function go(id) {
  history.pushState(null, '', link(id))
  follow()
}

picker.addEventListener('change', () => {
  history.pushState(null, '', picker.value ? `?${new URLSearchParams({ team: picker.value })}` : location.pathname)
  follow()
})
document.addEventListener('click', (event) => {
  const open = event.target.closest('a[data-id]')
  if (open && !event.metaKey && !event.ctrlKey && !event.shiftKey) {
    event.preventDefault()
    go(open.dataset.id)
  }
  const line = event.target.closest('#map path[data-id]')
  if (line) go(line.dataset.id)
})
addEventListener('popstate', follow)
narrow.addEventListener('change', () => team && (drawMap(), found.has(chosen) && show()))

;[matches, switches] = await Promise.all(['matches', 'switches'].map(async (name) => (await fetch(`data/${name}.json`)).json()))
for (const name of Object.keys(switches)) {
  picker.append(element('option', `${name} (${all(name).length})`, { value: name }))
}
picker.disabled = false
follow()
