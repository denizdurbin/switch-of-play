// Draws the opening example, the switch before the winning goal of the 2023 final: node tools/figure.mjs
import { readFile, writeFile } from 'node:fs/promises'
import { moment } from '../site/pitch.js'

const MATCH = 3906390
const read = async (kind) => JSON.parse(await readFile(new URL(`../data/raw/${kind}/${MATCH}.json`, import.meta.url)))
const site = new URL('../site/', import.meta.url)

const events = await read('events')
const pass = events.find((event) => event.pass?.switch && event.minute === 28 && event.second === 22)
const arrival = events.find((event) => event.type.name === 'Ball Receipt*' && event.related_events?.includes(pass.id))
const frames = new Map((await read('three-sixty')).map((frame) => [frame.event_uuid, frame]))
const style = `<style>${(await readFile(new URL('style.css', site), 'utf8')).split('\n').filter((line) => /^(:root|\.(marking|unseen|seen|way|ours|theirs)|svg text)/.test(line)).join('')}</style>`

const drawings = {
  'final-pass.svg': [pass.id, { from: pass.location, until: pass.pass.end_location, who: 'Abelleira', box: true }],
  'final-arrival.svg': [arrival.id, { who: 'Caldentey' }],
}
for (const [file, [id, options]] of Object.entries(drawings)) {
  await writeFile(new URL(file, site), moment(frames.get(id), options).replace('>', `>${style}`) + '\n')
}
