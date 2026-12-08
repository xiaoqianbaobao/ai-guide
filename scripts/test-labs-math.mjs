import test from 'node:test'
import assert from 'node:assert/strict'
import { rotate2d, attention, cacheProjectionCount, topKProbabilities, sampleIndex, relianceMetrics, projectQuoteEstimate } from '../docs/.vitepress/theme/utils/labs-math.mjs'

test('project quote estimate accounts for delivery costs without treating difference as profit', () => {
  assert.deepEqual(projectQuoteEstimate([30, 160, 400, 500, 500, 7500]), { cost: 6200, difference: 1300 })
  assert.deepEqual(projectQuoteEstimate([45, 160, 400, 500, 500, 7500]), { cost: 8600, difference: -1100 })
  assert.equal(projectQuoteEstimate([1, -1, 0, 0, 0, 0]), null)
  assert.equal(projectQuoteEstimate([1, 1.5, 0, 0, 0, 0]), null)
  assert.equal(projectQuoteEstimate([1, 2]), null)
})

test('reliance metrics preserve denominators and reject invalid counts', () => {
  assert.deepEqual(relianceMetrics([9, 3, 3, 5]), { total: 20, adoption: .6, wrongAdoption: .375, correctRejection: .25, agreement: .7 })
  assert.equal(relianceMetrics([9, 3, 0, 0]).wrongAdoption, null)
  assert.equal(relianceMetrics([0, 0, 0, 0]).adoption, null)
  assert.equal(relianceMetrics([1, -1, 0, 0]), null)
  assert.equal(relianceMetrics([1, 1.5, 0, 0]), null)
})

const close = (a, b, tolerance = 1e-12) => assert.ok(Math.abs(a - b) < tolerance, `${a} != ${b}`)

test('rotation preserves vector length and zero angle', () => {
  assert.deepEqual(rotate2d([1, 0], 0), [1, 0])
  const [x, y] = rotate2d([1, 0], 1.2)
  close(x, Math.cos(1.2)); close(y, Math.sin(1.2)); close(Math.hypot(x, y), 1)
})

test('causal attention masks future positions and renormalizes', () => {
  const keys = [[1, 0], [0, 1], [1, 1]]
  const masked = attention([0, 1], keys, keys, 1, true)
  const open = attention([0, 1], keys, keys, 1, false)
  assert.equal(masked.scores[2], null); assert.equal(masked.weights[2], 0)
  close(masked.weights.reduce((a, b) => a + b, 0), 1)
  close(masked.output[0], 0.3302384506733431)
  assert.ok(open.weights[2] > 0)
  const lastMasked = attention([1, 1], keys, keys, 2, true)
  assert.deepEqual(lastMasked, attention([1, 1], keys, keys, 2, false))
})

test('cache counts follow the stated toy model', () => {
  for (const n of [1, 8, 64]) {
    assert.equal(cacheProjectionCount(n, true), n)
    assert.equal(cacheProjectionCount(n, false), Array.from({ length: n }, (_, i) => i + 1).reduce((a, b) => a + b, 0))
  }
})

test('top-k excludes lower logits and normalizes retained probabilities', () => {
  const logits = [1.2, 0.7, -0.3]
  for (const t of [0.2, 1, 2]) {
    assert.deepEqual(topKProbabilities(logits, t, 1), [1, 0, 0])
    const two = topKProbabilities(logits, t, 2)
    assert.equal(two[2], 0); close(two[0] + two[1], 1)
  }
  const p = topKProbabilities(logits, 1, 3)
  close(p.reduce((a, b) => a + b, 0), 1)
  assert.ok(p[0] > p[1] && p[1] > p[2])
})

test('sampling never falls back to a filtered candidate on rounding error', () => {
  assert.equal(sampleIndex([1, 0, 0], 0.9), 0)
  assert.equal(sampleIndex([0.2, 0.7999999999999997, 0], 1 - Number.EPSILON), 1)
})
