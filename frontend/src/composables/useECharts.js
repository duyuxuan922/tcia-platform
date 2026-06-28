import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'

/**
 * Shared ECharts lifecycle composable.
 * Provides init/resize/destroy + common styling constants.
 */
/**
 * Medical-imaging chart palette — CT contrast / monitor phosphor inspired.
 * Designed for legibility on dark (#0b1628) backgrounds.
 * Sequence: iodine cyan → indigo lab → emerald lung → amber monitor →
 *           violet phosphor → teal workstation → warm alert → lime readout
 */
export const CHART_COLORS = [
  '#38bdf8', // iodine cyan (CT contrast dye)
  '#818cf8', // indigo lab (data highlight)
  '#10b981', // emerald lung (positive / lung-related)
  '#f59e0b', // monitor amber (alert / extreme)
  '#a78bfa', // violet phosphor
  '#06b6d4', // teal workstation
  '#f97316', // warm alert
  '#84cc16', // lime readout
  '#14b8a6', // teal-cyan
  '#e879f9', // pink phosphor
  '#60a5fa', // clinical blue
  '#fb7185', // soft critical
]

export const tooltipTheme = {
  backgroundColor: 'rgba(15, 23, 42, 0.90)',
  borderColor: 'rgba(78, 167, 255, 0.20)',
  borderWidth: 1,
  borderRadius: 8,
  padding: [10, 14],
  textStyle: { color: '#e2e8f0', fontSize: 12 },
}

/**
 * @param {import('vue').Ref} chartRef — template ref to the chart container
 * @param {Function} getOption — () => echarts option object
 * @param {Function} [onClick] — (params) => void, chart click handler
 */
export function useECharts(chartRef, getOption, onClick) {
  let myChart = null

  function initChart() {
    destroyChart()
    if (!chartRef.value) return
    myChart = echarts.init(chartRef.value, null, { renderer: 'canvas' })
    if (onClick) myChart.on('click', onClick)
    renderChart()
  }

  function handleResize() {
    myChart?.resize()
  }

  function destroyChart() {
    if (myChart) {
      if (onClick) myChart.off('click', onClick)
      myChart.dispose()
      myChart = null
    }
  }

  function renderChart() {
    if (!myChart) return
    const option = getOption()
    if (option) myChart.setOption(option, true)
  }

  return { initChart, handleResize, destroyChart, renderChart }
}
