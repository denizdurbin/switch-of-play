import assert from 'node:assert/strict'
import { test } from 'node:test'
import { arrow, mark, moment, pitch, place } from '../site/pitch.js'

test('attacking right becomes attacking up on a narrow screen', () => {
  assert.deepEqual(place(true)([120, 40]), [40, 0])
  assert.deepEqual(place(false)([120, 40]), [120, 40])
})

test('an arrow starts and ends where the ball did', () => {
  assert.match(arrow([10, 20], [30, 60], 'way', place(false)), /d="M10 20L30 60/)
})

test('names cannot break the drawing', () => {
  const frame = { visible_area: [0, 0, 120, 0, 120, 80], freeze_frame: [{ location: [50, 40], teammate: true, actor: true }] }
  assert.ok(!moment(frame, { who: '<b>"&' }).includes('<b>'))
  assert.ok(!pitch('', { label: '"><script>' }).includes('<script>'))
})

test('a failed switch is a cross, never a circle like the others', () => {
  assert.match(mark([50, 40], 'failed', place(false), 'abc'), /data-id="abc"><path class="failed"/)
  assert.match(mark([50, 40], 'box', place(false), 'abc'), /<circle class="box"/)
})
