// Drawings of a pitch, as SVG text. Pure functions: the page and tools/figure.mjs both use them.
// Coordinates are StatsBomb's: 120 x 80 yards, the team in possession attacks towards x = 120.

const round = (number) => Math.round(number * 100) / 100
const escape = (text) => text.replace(/[&<>"]/g, (sign) => `&#${sign.charCodeAt(0)};`)

export const place = (upright) => (upright ? ([x, y]) => [y, 120 - x] : ([x, y]) => [x, y])

const path = (points, to) => points.map((point, i) => (i ? 'L' : 'M') + to(point).map(round).join(' ')).join('')

const box = (x1, y1, x2, y2) => [[x1, y1], [x2, y1], [x2, y2], [x1, y2], [x1, y1]]

function arc([cx, cy], radius, from, until) {
  const steps = Array.from({ length: 33 }, (_, i) => from + ((until - from) * i) / 32)
  return steps.map((angle) => [cx + radius * Math.cos(angle), cy + radius * Math.sin(angle)])
}

export function pitch(inside, { upright = false, label = '', seen = null } = {}) {
  const to = place(upright)
  const bend = Math.acos(0.6)
  const markings = [
    box(0, 0, 120, 80), [[60, 0], [60, 80]], arc([60, 40], 10, 0, 2 * Math.PI),
    box(0, 18, 18, 62), box(102, 18, 120, 62), box(0, 30, 6, 50), box(114, 30, 120, 50),
    arc([12, 40], 10, -bend, bend), arc([108, 40], 10, Math.PI - bend, Math.PI + bend),
    box(-1.5, 36, 0, 44), box(120, 36, 121.5, 44),
  ]
  const [width, height] = upright ? [80, 120] : [120, 80]
  const view = upright ? '-1 -2 82 124' : '-2 -1 124 82'
  const unseen = seen
    ? `<rect class="unseen" width="${width}" height="${height}"/><path class="seen" d="${path(seen, to)}Z"/>`
    : ''
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${view}" role="img" aria-label="${escape(label)}">` +
    `${unseen}<path class="marking" d="${markings.map((line) => path(line, to)).join('')}"/>${inside}</svg>`
}

export function arrow(from, until, name, to) {
  const [[x1, y1], [x2, y2]] = [to(from), to(until)]
  const angle = Math.atan2(y2 - y1, x2 - x1)
  const barb = (turn) => [x2 - 2.2 * Math.cos(angle + turn), y2 - 2.2 * Math.sin(angle + turn)].map(round).join(' ')
  const d = `M${round(x1)} ${round(y1)}L${round(x2)} ${round(y2)}M${barb(0.45)}L${round(x2)} ${round(y2)}L${barb(-0.45)}`
  return `<path class="${name}" d="${d}"/>`
}

// Where a switch ended, with a larger clear circle around it to click on
export function mark(spot, followed, to, id) {
  const [x, y] = to(spot).map(round)
  const sign = followed === 'failed'
    ? `<path class="failed" d="M${round(x - 0.8)} ${round(y - 0.8)}l1.6 1.6m0 -1.6l-1.6 1.6"/>`
    : `<circle class="${followed}" cx="${x}" cy="${y}" r="${followed === 'box' ? 1.2 : 1}"/>`
  return `<g class="mark" data-id="${id}">${sign}<circle class="hit" cx="${x}" cy="${y}" r="2.2"/></g>`
}

// A name goes on the side of its player where it covers the fewest others.
function name(player, text, others, to, upright) {
  const [x, y] = to(player)
  const [wide, tall] = upright ? [80, 120] : [120, 80]
  const length = text.length * 1.75
  const sides = [[2.6, 1, 0, 'start'], [3, 4.4, 0, 'start'], [-2.6, 1, -length, 'end'], [0, -2.8, -length / 2, 'middle'], [0, 5, -length / 2, 'middle']]
  const covered = ([dx, dy, left]) => {
    const [x1, y2] = [x + dx + left, y + dy]
    const off = x1 < 0 || x1 + length > wide || y2 < 3 || y2 > tall
    return (off ? 100 : 0) + others.filter(([ox, oy]) => ox > x1 - 1 && ox < x1 + length + 1 && oy > y2 - 4 && oy < y2 + 1.5).length
  }
  const [dx, dy, , anchor] = sides.reduce((best, side) => (covered(side) < covered(best) ? side : best))
  return `<text x="${round(x + dx)}" y="${round(y + dy)}" text-anchor="${anchor}">${escape(text)}</text>`
}

// frame: StatsBomb's visible_area and freeze_frame for one event
export function moment(frame, { from, until, who, box, upright, label }) {
  const to = place(upright)
  const seen = []
  for (let i = 0; i < frame.visible_area.length; i += 2) {
    seen.push([frame.visible_area[i], frame.visible_area[i + 1]].map((n, axis) => Math.min(axis ? 80 : 120, Math.max(0, n))))
  }
  const players = frame.freeze_frame.map(({ location, teammate, actor }) => {
    const [x, y] = to(location).map(round)
    if (teammate) return `<circle class="ours" cx="${x}" cy="${y}" r="${actor ? 1.7 : 1.25}"/>`
    return `<rect class="theirs" x="${round(x - 1.15)}" y="${round(y - 1.15)}" width="2.3" height="2.3"/>`
  })
  const pass = from && until ? arrow(from, until, box ? 'way box' : 'way', to) : ''
  const actor = frame.freeze_frame.find((player) => player.actor)
  const others = frame.freeze_frame.filter((player) => player !== actor).map((player) => to(player.location))
  const named = actor && who ? name(actor.location, who, others, to, upright) : ''
  return pitch(pass + players.join('') + named, { upright, label, seen })
}
