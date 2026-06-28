import { ref } from 'vue'

/**
 * Count-up number animation using requestAnimationFrame + easeOutCubic.
 *
 * @returns {{ countUpProgress: Ref<number>, startCountUp: () => void, formatAnimatedValue: (card: { value: number|string }) => string }}
 */
export function useCountUp() {
  const countUpProgress = ref(1)
  let countUpRaf = null

  function startCountUp() {
    if (countUpRaf) cancelAnimationFrame(countUpRaf)
    countUpProgress.value = 0
    const startTime = performance.now()
    const duration = 900

    function tick(now) {
      const elapsed = now - startTime
      const p = Math.min(elapsed / duration, 1)
      countUpProgress.value = p
      if (p < 1) countUpRaf = requestAnimationFrame(tick)
      else countUpRaf = null
    }

    countUpRaf = requestAnimationFrame(tick)
  }

  function formatAnimatedValue(card) {
    const p = countUpProgress.value
    const val = card.value
    if (typeof val === 'number' && !isNaN(val)) {
      const eased = 1 - Math.pow(1 - p, 3)
      return Math.round(val * eased).toLocaleString()
    }
    return p >= 0.98 ? (val ?? '—') : '—'
  }

  return { countUpProgress, startCountUp, formatAnimatedValue }
}
