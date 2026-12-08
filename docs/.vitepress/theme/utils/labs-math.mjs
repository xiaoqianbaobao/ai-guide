/** Small, fixed-input calculations used by the Transformer teaching experiments. */
export function rotate2d([x, y], angle) {
  return [x * Math.cos(angle) - y * Math.sin(angle), x * Math.sin(angle) + y * Math.cos(angle)]
}

export function attention(query, keys, values, queryIndex, causal) {
  const scores = keys.map((key, i) => causal && i > queryIndex
    ? null : (query[0] * key[0] + query[1] * key[1]) / Math.sqrt(2))
  const max = Math.max(...scores.filter(score => score !== null))
  const exp = scores.map(score => score === null ? 0 : Math.exp(score - max))
  const total = exp.reduce((sum, value) => sum + value, 0)
  const weights = exp.map(value => value / total)
  const output = [0, 1].map(i => weights.reduce((sum, weight, j) => sum + weight * values[j][i], 0))
  return { scores, weights, output }
}

export function cacheProjectionCount(length, cached) {
  return cached ? length : length * (length + 1) / 2
}

export function topKProbabilities(logits, temperature, topK) {
  const selected = new Set(logits.map((_, i) => i).sort((a, b) => logits[b] - logits[a]).slice(0, topK))
  const scaled = logits.map((value, i) => selected.has(i) ? value / temperature : -Infinity)
  const max = Math.max(...scaled)
  const weights = scaled.map(value => Math.exp(value - max))
  const total = weights.reduce((a, b) => a + b, 0)
  return weights.map(value => value / total)
}

export function sampleIndex(probabilities, random) {
  let sum = 0
  let lastPositive = -1
  for (let i = 0; i < probabilities.length; i++) {
    if (probabilities[i] > 0) lastPositive = i
    sum += probabilities[i]
    if (random < sum) return i
  }
  // Floating-point rounding may leave sum just below 1; do not select a filtered item.
  return lastPositive
}

export function relianceMetrics(counts) {
  if (counts.length !== 4 || counts.some(n => !Number.isInteger(n) || n < 0 || n > 100)) return null
  const [correctAccept, correctReject, wrongAccept, wrongReject] = counts
  const total = counts.reduce((a, b) => a + b, 0)
  const ratio = (n, d) => d ? n / d : null
  return {
    total,
    adoption: ratio(correctAccept + wrongAccept, total),
    wrongAdoption: ratio(wrongAccept, wrongAccept + wrongReject),
    correctRejection: ratio(correctReject, correctAccept + correctReject),
    agreement: ratio(correctAccept + wrongReject, total)
  }
}

/** Teaching estimate in whole hours and whole yuan; not a profit calculation. */
export function projectQuoteEstimate(values) {
  if (values.length !== 6 || values.some(n => !Number.isInteger(n) || n < 0 || n > 1000000)) return null
  const [hours, rate, expenses, support, reserve, quote] = values
  const cost = hours * rate + expenses + support + reserve
  return { cost, difference: quote - cost }
}
