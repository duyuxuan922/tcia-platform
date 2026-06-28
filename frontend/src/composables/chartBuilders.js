/**
 * chartBuilders.js — All 14 ECharts chart option builders.
 *
 * Each builder receives chartData (from the API) and returns
 * an ECharts option object ready for setOption().
 *
 * Shared styling constants (CHART_COLORS, tooltipTheme) are re-imported
 * from useECharts to keep builder functions pure.
 */

import * as echarts from 'echarts'
import { CHART_COLORS, tooltipTheme } from './useECharts'

/* ===================================================================
   1. Modality Distribution — Donut Chart
   =================================================================== */
export function buildModalityOption(data) {
  const items = data.modality_distribution || []
  const total = items.reduce((s, d) => s + d.dataset_count, 0)
  return {
    tooltip: { ...tooltipTheme, trigger: 'item',
      formatter: ({ name, value, percent }) =>
        `<strong>${name}</strong><br/>数据集数：${value} 个 (${percent}%)<br/>病例总数：${items.find(d => d.modality === name)?.total_patients ?? '-'} 例`,
    },
    legend: { bottom: 0, textStyle: { color: '#94a3b8', fontSize: 11 } },
    series: [{
      type: 'pie', radius: ['38%', '68%'], center: ['50%', '44%'],
      avoidLabelOverlap: true,
      itemStyle: { borderRadius: 6, borderColor: 'rgba(15,23,42,0.8)', borderWidth: 2 },
      label: { formatter: '{b}\n{d}%', color: '#cbd5e1', fontSize: 11 },
      labelLine: { lineStyle: { color: '#475569' } },
      emphasis: {
        label: { fontSize: 13, fontWeight: 'bold' },
        itemStyle: { shadowBlur: 10, shadowColor: 'rgba(99,102,241,0.4)' },
      },
      animationDuration: 800,
      animationEasing: 'cubicOut',
      data: items.map((d, i) => ({
        name: d.modality, value: d.dataset_count,
        itemStyle: { color: CHART_COLORS[i % CHART_COLORS.length] },
      })),
    }],
    graphic: total ? [{
      type: 'text', left: 'center', top: '36%',
      style: {
        text: `共 ${total} 个\n数据集`,
        textAlign: 'center', fill: '#e2e8f0', fontSize: 14, lineHeight: 22,
        fontFamily: 'Space Grotesk, Inter, sans-serif',
        fontWeight: 600,
      },
    }] : [],
  }
}

/* ===================================================================
   2. Body Part Distribution — Horizontal Bar
   =================================================================== */
export function buildBodyPartOption(data) {
  const items = [...(data.body_part_distribution || [])]
    .sort((a, b) => b.dataset_count - a.dataset_count)
  return {
    tooltip: { ...tooltipTheme, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: ([p]) =>
        `<strong>${p.name}</strong><br/>数据集数：${p.value} 个<br/>病例总数：${items.find(d => d.body_part === p.name)?.total_patients ?? '-'} 例`,
    },
    grid: { left: 20, right: 40, top: 20, bottom: 30, containLabel: true },
    xAxis: { type: 'value', axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: 'rgba(71,85,105,0.2)', type: 'dashed' } } },
    yAxis: { type: 'category', data: items.map(d => d.body_part), axisLabel: { color: '#94a3b8', fontSize: 11 }, axisLine: { show: false }, axisTick: { show: false } },
    series: [{
      type: 'bar',
      data: items.map((d, i) => ({
        value: d.dataset_count,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: CHART_COLORS[i % CHART_COLORS.length] },
            { offset: 1, color: CHART_COLORS[(i + 2) % CHART_COLORS.length] },
          ]),
          borderRadius: [0, 4, 4, 0],
        },
      })),
      barMaxWidth: 32,
      animationDuration: 600,
      animationEasing: 'cubicOut',
      label: { show: true, position: 'right', color: '#94a3b8', fontSize: 11 },
    }],
  }
}

/* ===================================================================
   3. Top 10 Collections — Horizontal Bar
   =================================================================== */
export function buildTop10Option(data) {
  const items = [...(data.top10_collections || [])]
    .sort((a, b) => b.patient_count - a.patient_count)
  return {
    tooltip: { ...tooltipTheme, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: ([p]) => {
        const item = items.find(d => d.collection_name === p.name)
        return `<strong>${p.name}</strong><br/>病例数：${p.value.toLocaleString()} 例<br/>模态：${item?.modality ?? '-'}<br/>部位：${item?.body_part ?? '-'}`
      },
    },
    grid: { left: 20, right: 60, top: 20, bottom: 30, containLabel: true },
    xAxis: {
      type: 'value',
      axisLabel: { color: '#64748b', formatter: v => v >= 1000 ? (v / 1000).toFixed(0) + 'k' : v },
      splitLine: { lineStyle: { color: 'rgba(71,85,105,0.2)', type: 'dashed' } },
    },
    yAxis: { type: 'category', data: items.map(d => d.collection_name), axisLabel: { color: '#94a3b8', fontSize: 10 }, axisLine: { show: false }, axisTick: { show: false } },
    series: [{
      type: 'bar',
      data: items.map((d, i) => ({
        value: d.patient_count,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: CHART_COLORS[i % CHART_COLORS.length] },
            { offset: 1, color: '#1e293b' },
          ]),
          borderRadius: [0, 4, 4, 0],
        },
      })),
      barMaxWidth: 26,
      animationDuration: 700,
      animationEasing: 'cubicOut',
      label: {
        show: true, position: 'right', color: '#94a3b8', fontSize: 10,
        formatter: p => p.value >= 1000 ? (p.value / 1000).toFixed(1) + 'k' : p.value,
      },
    }],
  }
}

/* ===================================================================
   4. Lung CT Recommendations — Vertical Bar
   =================================================================== */
export function buildLungOption(data) {
  const items = [...(data.lung_ct_recommendations || [])]
    .sort((a, b) => b.patient_count - a.patient_count)
  return {
    tooltip: { ...tooltipTheme, trigger: 'axis', axisPointer: { type: 'shadow' },
      formatter: ([p]) => {
        const item = items.find(d => d.collection_name === p.name)
        return `<strong>${p.name}</strong><br/>病例数：${p.value.toLocaleString()} 例<br/>影像系列：${item?.series_count?.toLocaleString() ?? '-'}<br/>总影像数：${item?.image_count?.toLocaleString() ?? '-'}`
      },
    },
    grid: { left: 20, right: 40, top: 30, bottom: 90, containLabel: true },
    xAxis: { type: 'category', data: items.map(d => d.collection_name), axisLabel: { color: '#94a3b8', fontSize: 10, interval: 0, rotate: 30 }, axisLine: { show: false } },
    yAxis: { type: 'value', axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: 'rgba(71,85,105,0.2)', type: 'dashed' } } },
    series: [{
      type: 'bar',
      data: items.map((d, i) => ({
        value: d.patient_count,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: CHART_COLORS[i % CHART_COLORS.length] },
            { offset: 1, color: '#1e293b' },
          ]),
          borderRadius: [4, 4, 0, 0],
        },
      })),
      barMaxWidth: 38,
      animationDuration: 600,
      animationEasing: 'cubicOut',
      label: { show: true, position: 'top', color: '#94a3b8', fontSize: 10 },
    }],
  }
}

/* ===================================================================
   5. Treemap — Body Parts Tree Map
   =================================================================== */
export function buildTreemapOption(data) {
  const items = (data.body_part_distribution || [])
    .sort((a, b) => b.dataset_count - a.dataset_count)
  return {
    tooltip: { ...tooltipTheme, trigger: 'item',
      formatter: ({ name, value }) => {
        const item = items.find(d => d.body_part === name)
        return `<strong>${name}</strong><br/>数据集数：${value} 个<br/>病例总数：${item?.total_patients?.toLocaleString() ?? '-'} 例`
      },
    },
    series: [{
      type: 'treemap',
      roam: false,
      width: '94%', height: '88%',
      top: 10,
      label: {
        show: true,
        formatter: ({ name, value }) => `${name}\n${value} 个`,
        color: '#e2e8f0',
        fontSize: 12,
        fontFamily: 'Space Grotesk, Inter, sans-serif',
        fontWeight: 500,
      },
      itemStyle: { borderRadius: 6, borderColor: 'rgba(15,23,42,0.6)', borderWidth: 2 },
      emphasis: {
        label: { fontSize: 14, fontWeight: 'bold' },
        itemStyle: { shadowBlur: 10, shadowColor: 'rgba(99,102,241,0.3)' },
      },
      animationDuration: 800,
      animationEasing: 'cubicOut',
      levels: [{ colorMappingBy: 'value', color: CHART_COLORS.slice(0, 8) }],
      data: items.map((d, i) => ({
        name: d.body_part,
        value: d.dataset_count,
        itemStyle: { color: CHART_COLORS[i % CHART_COLORS.length] },
      })),
    }],
  }
}

/* ===================================================================
   6. Scatter / Bubble — Multi-dimensional
   =================================================================== */
export function buildScatterOption(data) {
  // Use lung_ct_recommendations which has complete series_count/image_count fields
  const items = (data.lung_ct_recommendations || data.top10_collections || [])
    .sort((a, b) => b.patient_count - a.patient_count)
  if (!items.length) return {}
  const byModality = {}
  items.forEach(d => {
    if (!byModality[d.modality]) byModality[d.modality] = []
    byModality[d.modality].push(d)
  })
  const modalities = Object.keys(byModality)
  const maxImg = Math.max(...items.map(x => x.image_count || 1), 1)

  return {
    tooltip: { ...tooltipTheme, trigger: 'item',
      formatter: ({ data: pt }) =>
        `<strong>${pt[3]}</strong><br/>病例数：${(pt[0] || 0).toLocaleString()} 例<br/>序列数：${(pt[1] || 0).toLocaleString()} 个<br/>影像数：${(pt[2] || 0).toLocaleString()} 张<br/>模态：${pt[4] || '-'}`,
    },
    legend: { data: modalities, bottom: 0, textStyle: { color: '#94a3b8', fontSize: 11 } },
    grid: { left: 50, right: 30, top: 20, bottom: 50, containLabel: true },
    xAxis: {
      name: '病例数', nameTextStyle: { color: '#64748b', fontSize: 11 },
      type: 'value', axisLabel: { color: '#64748b', formatter: v => v >= 1000 ? (v / 1000).toFixed(0) + 'k' : v },
      splitLine: { lineStyle: { color: 'rgba(71,85,105,0.15)', type: 'dashed' } },
    },
    yAxis: {
      name: '序列数', nameTextStyle: { color: '#64748b', fontSize: 11 },
      type: 'value', axisLabel: { color: '#64748b' },
      splitLine: { lineStyle: { color: 'rgba(71,85,105,0.15)', type: 'dashed' } },
    },
    series: modalities.map((mod, mi) => ({
      name: mod,
      type: 'scatter',
      data: byModality[mod].map(d => [
        d.patient_count,
        d.series_count || 0,
        d.image_count || 0,
        d.collection_name,
        d.modality,
      ]),
      symbolSize: d => {
        const img = d[2] || 1
        return (img / maxImg) * 40 + 12
      },
      itemStyle: { color: CHART_COLORS[mi % CHART_COLORS.length], shadowBlur: 4, shadowColor: 'rgba(0,0,0,0.2)', opacity: 0.85 },
      emphasis: {
        itemStyle: { shadowBlur: 10, shadowColor: 'rgba(99,102,241,0.4)', opacity: 1 },
        label: { show: true, formatter: ({ data }) => data[3], color: '#e2e8f0', fontSize: 12 },
      },
      animationDuration: 800,
      animationEasing: 'elasticOut',
    })),
  }
}

/* ===================================================================
   7. Radar — Multi-dimension Comparison
   =================================================================== */
export function buildRadarOption(data) {
  const items = (data.lung_ct_recommendations || data.top10_collections || [])
    .sort((a, b) => b.patient_count - a.patient_count)
    .slice(0, 5)
  if (!items.length) return {}

  const maxP = Math.max(...items.map(d => d.patient_count)) || 1
  const maxS = Math.max(...items.map(d => d.series_count || 0)) || 1
  const maxI = Math.max(...items.map(d => d.image_count || 0)) || 1

  return {
    tooltip: { ...tooltipTheme, trigger: 'item' },
    legend: { data: items.map(d => d.collection_name), bottom: 0, textStyle: { color: '#94a3b8', fontSize: 10 }, type: 'scroll' },
    radar: {
      indicator: [
        { name: '病例数', max: 100 },
        { name: '序列数', max: 100 },
        { name: '影像数', max: 100 },
      ],
      radius: '60%',
      axisName: { color: '#94a3b8', fontSize: 11 },
      splitArea: { areaStyle: { color: ['rgba(15,98,254,0.02)', 'rgba(78,167,255,0.02)'] } },
      splitLine: { lineStyle: { color: 'rgba(71,85,105,0.2)' } },
      axisLine: { lineStyle: { color: 'rgba(71,85,105,0.2)' } },
    },
    series: [{
      type: 'radar',
      data: items.map((d, i) => ({
        name: d.collection_name,
        value: [
          Math.round((d.patient_count / maxP) * 100),
          Math.round((d.series_count / maxS) * 100),
          Math.round((d.image_count ? d.image_count / maxI * 100 : 50)),
        ],
        lineStyle: { color: CHART_COLORS[i % CHART_COLORS.length], width: 2 },
        areaStyle: { color: CHART_COLORS[i % CHART_COLORS.length], opacity: 0.08 },
        itemStyle: { color: CHART_COLORS[i % CHART_COLORS.length] },
      })),
      symbol: 'circle',
      symbolSize: 4,
      animationDuration: 800,
      animationEasing: 'cubicOut',
    }],
  }
}

/* ===================================================================
   8. Gauge — Dual Gauge + Total Count
   =================================================================== */
export function buildGaugeOption(data) {
  const ctPct = Math.round(data.ct_collections_pct || 0)
  const lungPct = Math.round(data.lung_related_pct || 0)
  const totalCols = data.total_collections || 0

  return {
    tooltip: { ...tooltipTheme, trigger: 'item' },
    series: [
      {
        type: 'gauge',
        center: ['25%', '50%'], radius: '75%',
        startAngle: 220, endAngle: -40,
        min: 0, max: 100, splitNumber: 5,
        progress: { show: true, width: 10, roundCap: true },
        axisLine: {
          lineStyle: {
            width: 10,
            color: [[1, new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: '#6366f1' }, { offset: 0.5, color: '#8b5cf6' }, { offset: 1, color: '#ec4899' },
            ])]],
          },
        },
        axisTick: { show: false },
        splitLine: { length: 8, lineStyle: { color: '#475569', width: 1 } },
        axisLabel: { color: '#64748b', fontSize: 9, distance: 12 },
        pointer: { show: false },
        anchor: { show: false },
        title: { show: true, offsetCenter: [0, '40%'], color: '#94a3b8', fontSize: 11 },
        detail: {
          valueAnimation: true, formatter: '{value}%',
          color: '#e2e8f0', fontSize: 20,
          fontFamily: 'Space Grotesk, Inter, sans-serif',
          fontWeight: 700, offsetCenter: [0, '20%'],
        },
        data: [{ value: ctPct, name: 'CT 占比' }],
        animationDuration: 1200, animationEasing: 'cubicOut',
      },
      {
        type: 'gauge',
        center: ['75%', '50%'], radius: '75%',
        startAngle: 220, endAngle: -40,
        min: 0, max: 100, splitNumber: 5,
        progress: { show: true, width: 10, roundCap: true },
        axisLine: {
          lineStyle: {
            width: 10,
            color: [[1, new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: '#06b6d4' }, { offset: 0.5, color: '#10b981' }, { offset: 1, color: '#84cc16' },
            ])]],
          },
        },
        axisTick: { show: false },
        splitLine: { length: 8, lineStyle: { color: '#475569', width: 1 } },
        axisLabel: { color: '#64748b', fontSize: 9, distance: 12 },
        pointer: { show: false },
        anchor: { show: false },
        title: { show: true, offsetCenter: [0, '40%'], color: '#94a3b8', fontSize: 11 },
        detail: {
          valueAnimation: true, formatter: '{value}%',
          color: '#e2e8f0', fontSize: 20,
          fontFamily: 'Space Grotesk, Inter, sans-serif',
          fontWeight: 700, offsetCenter: [0, '20%'],
        },
        data: [{ value: lungPct, name: '肺/胸部' }],
        animationDuration: 1200, animationEasing: 'cubicOut',
      },
      {
        type: 'pie', center: ['50%', '50%'], radius: ['0%', '0%'],
        silent: true,
        label: {
          show: true, position: 'center',
          formatter: `{total|${totalCols}}\n{label|数据集总数}`,
          rich: {
            total: { color: '#e2e8f0', fontSize: 14, fontFamily: 'Space Grotesk, Inter, sans-serif', fontWeight: 700, lineHeight: 22 },
            label: { color: '#94a3b8', fontSize: 10, lineHeight: 16 },
          },
        },
        data: [{ value: 1 }],
      },
    ],
  }
}

/* ===================================================================
   NEW: 9. Rose — Nightingale Rose Chart
   =================================================================== */
export function buildRoseOption(data) {
  const items = data.modality_distribution || []
  const total = items.reduce((s, d) => s + d.dataset_count, 0)
  return {
    tooltip: { ...tooltipTheme, trigger: 'item',
      formatter: ({ name, value }) => {
        const item = items.find(d => d.modality === name)
        return `<strong>${name}</strong><br/>数据集数：${value} 个 (${((value / total) * 100).toFixed(1)}%)<br/>病例总数：${item?.total_patients?.toLocaleString() ?? '-'} 例`
      },
    },
    legend: { bottom: 0, textStyle: { color: '#94a3b8', fontSize: 11 } },
    series: [{
      type: 'pie',
      radius: ['20%', '75%'],
      center: ['50%', '44%'],
      roseType: 'area',
      itemStyle: { borderRadius: 4, borderColor: 'rgba(15,23,42,0.8)', borderWidth: 1.5 },
      label: { formatter: '{b}\n{d}%', color: '#cbd5e1', fontSize: 11 },
      labelLine: { lineStyle: { color: '#475569' } },
      emphasis: {
        label: { fontSize: 13, fontWeight: 'bold' },
        itemStyle: { shadowBlur: 10, shadowColor: 'rgba(99,102,241,0.4)' },
      },
      animationDuration: 900,
      animationEasing: 'cubicOut',
      data: items.map((d, i) => ({
        name: d.modality, value: d.dataset_count,
        itemStyle: { color: CHART_COLORS[i % CHART_COLORS.length] },
      })),
    }],
  }
}

/* ===================================================================
   NEW: 10. Pareto — Bar + Cumulative Line
   =================================================================== */
export function buildParetoOption(data) {
  const items = [...(data.top10_collections || [])]
    .sort((a, b) => b.patient_count - a.patient_count)
  const total = items.reduce((s, d) => s + d.patient_count, 0) || 1
  let cumSum = 0
  const cumData = items.map(d => {
    cumSum += d.patient_count
    return +((cumSum / total) * 100).toFixed(1)
  })

  return {
    tooltip: { ...tooltipTheme, trigger: 'axis',
      formatter: (params) => {
        const bar = params.find(p => p.seriesName === '病例数')
        const line = params.find(p => p.seriesName === '累积占比')
        return `<strong>${bar?.name ?? ''}</strong><br/>病例数：${bar?.value?.toLocaleString() ?? '-'} 例<br/>累积占比：${line?.value ?? 0}%`
      },
    },
    grid: { left: 20, right: 50, top: 30, bottom: 80, containLabel: true },
    xAxis: {
      type: 'category',
      data: items.map(d => {
        const label = d.collection_name.length > 10 ? d.collection_name.slice(0, 10) + '…' : d.collection_name
        return label
      }),
      axisLabel: { color: '#94a3b8', fontSize: 10, interval: 0, rotate: 35 },
      axisLine: { show: false },
    },
    yAxis: [
      {
        type: 'value',
        name: '病例数',
        nameTextStyle: { color: '#64748b', fontSize: 11 },
        axisLabel: { color: '#64748b', formatter: v => v >= 1000 ? (v / 1000).toFixed(0) + 'k' : v },
        splitLine: { lineStyle: { color: 'rgba(71,85,105,0.15)', type: 'dashed' } },
      },
      {
        type: 'value',
        name: '累积占比 %',
        nameTextStyle: { color: '#64748b', fontSize: 11 },
        min: 0, max: 100,
        axisLabel: { color: '#64748b', formatter: '{value}%' },
        splitLine: { show: false },
      },
    ],
    series: [
      {
        name: '病例数',
        type: 'bar',
        yAxisIndex: 0,
        data: items.map((d, i) => ({
          value: d.patient_count,
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: CHART_COLORS[i % CHART_COLORS.length] },
              { offset: 1, color: '#1e293b' },
            ]),
            borderRadius: [3, 3, 0, 0],
          },
        })),
        barMaxWidth: 32,
        animationDuration: 600,
        animationEasing: 'cubicOut',
      },
      {
        name: '累积占比',
        type: 'line',
        yAxisIndex: 1,
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: cumData,
        lineStyle: { color: '#f59e0b', width: 2 },
        itemStyle: { color: '#f59e0b' },
        areaStyle: { color: 'rgba(245, 158, 11, 0.08)' },
        label: { show: true, formatter: p => p.value + '%', color: '#f59e0b', fontSize: 10 },
        animationDuration: 800,
        animationEasing: 'cubicOut',
      },
    ],
  }
}

/* ===================================================================
   NEW: 11. Heatmap — Modality × Body Part Matrix
   =================================================================== */
function buildHeatmapData(data) {
  // Build a modality × body_part matrix from detail data
  const modalityDetail = data.modality_detail || {}
  const bodyPartDetail = data.body_part_detail || {}
  const modalities = Object.keys(modalityDetail)
  const bodyParts = Object.keys(bodyPartDetail)
  if (!modalities.length || !bodyParts.length) return null

  // Count cross occurrences
  const cross = {}
  modalities.forEach(m => { cross[m] = {} })
  modalities.forEach(mod => {
    const collections = modalityDetail[mod] || []
    collections.forEach(col => {
      const bp = col.body_part || 'Unknown'
      if (!cross[mod][bp]) cross[mod][bp] = 0
      cross[mod][bp]++
    })
  })

  const data3d = []
  let maxVal = 0
  modalities.forEach((mod, mi) => {
    bodyParts.forEach((bp, bi) => {
      const val = cross[mod]?.[bp] || 0
      data3d.push([mi, bi, val])
      if (val > maxVal) maxVal = val
    })
  })

  return { modalities, bodyParts, data3d, maxVal: maxVal || 1 }
}

export function buildHeatmapOption(data) {
  const matrix = buildHeatmapData(data)
  if (!matrix) return {}

  const { modalities, bodyParts, data3d, maxVal } = matrix

  return {
    tooltip: { ...tooltipTheme,
      formatter: (params) => {
        const [mi, bi, val] = params.data
        return `<strong>${modalities[mi]}</strong> × <strong>${bodyParts[bi]}</strong><br/>数据集数：${val} 个`
      },
    },
    grid: { left: 80, right: 30, top: 20, bottom: 80, containLabel: true },
    xAxis: {
      type: 'category',
      data: bodyParts,
      axisLabel: { color: '#94a3b8', fontSize: 10, interval: 0, rotate: 35 },
      axisLine: { show: false },
      splitArea: { show: true, areaStyle: { color: ['rgba(15,23,42,0.02)', 'rgba(15,23,42,0.04)'] } },
    },
    yAxis: {
      type: 'category',
      data: modalities,
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      axisLine: { show: false },
      splitArea: { show: true, areaStyle: { color: ['rgba(15,23,42,0.02)', 'rgba(15,23,42,0.04)'] } },
    },
    visualMap: {
      min: 0, max: maxVal,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 0,
      inRange: {
        color: ['rgba(15,23,42,0.02)', '#0f62fe', '#2b7dfe', '#4ea7ff', '#818cf8', '#a855f7'],
      },
      textStyle: { color: '#94a3b8', fontSize: 10 },
    },
    series: [{
      type: 'heatmap',
      data: data3d,
      label: {
        show: true,
        color: '#e2e8f0',
        fontSize: 11,
        formatter: (params) => params.data[2] || '',
      },
      emphasis: {
        itemStyle: { shadowBlur: 10, shadowColor: 'rgba(99,102,241,0.3)' },
      },
      animationDuration: 800,
      animationEasing: 'cubicOut',
    }],
  }
}

/* ===================================================================
   NEW: 12. Box Plot — Distribution Stats
   =================================================================== */
export function buildBoxplotOption(data) {
  const items = data.lung_ct_recommendations || data.top10_collections || []
  if (!items.length) return {}

  const values = items.map(d => d.patient_count).sort((a, b) => a - b)
  const n = values.length
  const min = values[0]
  const max = values[n - 1]
  const q1 = values[Math.round(n * 0.25)]
  const median = values[Math.round(n * 0.5)]
  const q3 = values[Math.round(n * 0.75)]
  const iqr = q3 - q1
  const lowerWhisker = Math.max(min, q1 - 1.5 * iqr)
  const upperWhisker = Math.min(max, q3 + 1.5 * iqr)

  const seriesCount = items.map(d => d.series_count || 0).sort((a, b) => a - b)
  const imgCount = items.map(d => d.image_count || 0).sort((a, b) => a - b)

  // Outlier detection for scatter overlay
  const q1Val = values[Math.round(n * 0.25)]
  const q3Val = values[Math.round(n * 0.75)]
  const iqrVal = q3Val - q1Val
  const lowerBound = q1Val - 1.5 * iqrVal
  const upperBound = q3Val + 1.5 * iqrVal
  const outliers = items
    .map((d, idx) => ({ name: d.collection_name, value: d.patient_count, idx }))
    .filter(d => d.value < lowerBound || d.value > upperBound)

  function boxData(arr) {
    const N = arr.length
    return [arr[0], arr[Math.round(N * 0.25)], arr[Math.round(N * 0.5)], arr[Math.round(N * 0.75)], arr[N - 1]]
  }

  return {
    tooltip: { ...tooltipTheme, trigger: 'item',
      formatter: (params) => {
        const d = params.data
        return `<strong>${params.name}</strong><br/>最小值：${d[0]?.toLocaleString() ?? '-'}<br/>Q1：${d[1]?.toLocaleString() ?? '-'}<br/>中位数：${d[2]?.toLocaleString() ?? '-'}<br/>Q3：${d[3]?.toLocaleString() ?? '-'}<br/>最大值：${d[4]?.toLocaleString() ?? '-'}`
      },
    },
    grid: { left: 30, right: 30, top: 30, bottom: 50 },
    xAxis: {
      type: 'category',
      data: ['病例数', '序列数', '影像数'],
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      axisLine: { show: false },
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#64748b', formatter: v => v >= 1000 ? (v / 1000).toFixed(0) + 'k' : v },
      splitLine: { lineStyle: { color: 'rgba(71,85,105,0.15)', type: 'dashed' } },
    },
    series: [
      {
        name: '分布统计',
        type: 'boxplot',
        data: [boxData(values), boxData(seriesCount), boxData(imgCount)],
        itemStyle: {
          color: '#0f62fe',
          borderColor: '#4ea7ff',
          borderWidth: 1.5,
        },
        emphasis: {
          itemStyle: { shadowBlur: 10, shadowColor: 'rgba(99,102,241,0.3)' },
        },
        animationDuration: 700,
        animationEasing: 'cubicOut',
      },
      {
        name: '异常值',
        type: 'scatter',
        data: outliers.map(d => ({
          name: d.name,
          value: [items.findIndex(i => i.collection_name === d.name), d.value],
        })),
        symbolSize: 8,
        itemStyle: { color: '#ef4444', opacity: 0.7 },
        label: {
          show: true,
          formatter: ({ data }) => data.name,
          color: '#ef4444',
          fontSize: 10,
          position: 'right',
        },
        emphasis: {
          itemStyle: { shadowBlur: 10, shadowColor: 'rgba(239,68,68,0.4)' },
        },
        animationDuration: 700,
        animationEasing: 'cubicOut',
      },
    ],
  }
}

/* ===================================================================
   NEW: 13. Sankey — Modality → Body Part → Collection Flow
   =================================================================== */
function buildSankeyData(data) {
  const modalityDetail = data.modality_detail || {}
  const bodyPartDetail = data.body_part_detail || {}
  const modalities = Object.keys(modalityDetail)
  const bodyParts = Object.keys(bodyPartDetail)
  if (!modalities.length || !bodyParts.length) return null

  // Count modality → body_part flows
  const modToBp = {}
  modalities.forEach(mod => {
    const collections = modalityDetail[mod] || []
    collections.forEach(col => {
      const bp = col.body_part || 'Unknown'
      const key = `${mod}||${bp}`
      modToBp[key] = (modToBp[key] || 0) + 1
    })
  })

  // Create nodes and links
  const nodes = []
  const nodeSet = new Set()
  const links = []

  modalities.forEach(mod => {
    if (!nodeSet.has(mod)) {
      nodes.push({ name: mod, itemStyle: { color: CHART_COLORS[nodes.length % CHART_COLORS.length] } })
      nodeSet.add(mod)
    }
  })
  bodyParts.forEach(bp => {
    const label = bp.length > 12 ? bp.slice(0, 12) + '…' : bp
    if (!nodeSet.has(label)) {
      nodes.push({ name: label, itemStyle: { color: CHART_COLORS[(nodes.length + 3) % CHART_COLORS.length] } })
      nodeSet.add(label)
    }
  })

  Object.entries(modToBp).forEach(([key, count]) => {
    const [mod, bp] = key.split('||')
    const bpLabel = bp.length > 12 ? bp.slice(0, 12) + '…' : bp
    links.push({ source: mod, target: bpLabel, value: count })
  })

  return { nodes, links }
}

export function buildSankeyOption(data) {
  const graph = buildSankeyData(data)
  if (!graph) return {}

  return {
    tooltip: { ...tooltipTheme, trigger: 'item',
      formatter: (params) => {
        if (params.dataType === 'edge') {
          return `<strong>${params.data.source}</strong> → <strong>${params.data.target}</strong><br/>数据集数：${params.data.value} 个`
        }
        return `<strong>${params.name}</strong>`
      },
    },
    series: [{
      type: 'sankey',
      layout: 'none',
      layoutIterations: 32,
      emphasis: { focus: 'adjacency' },
      nodeAlign: 'left',
      nodeWidth: 18,
      nodeGap: 12,
      draggable: true,
      lineStyle: {
        color: 'gradient',
        curveness: 0.5,
        opacity: 0.25,
      },
      label: {
        color: '#94a3b8',
        fontSize: 11,
        fontFamily: 'Inter, sans-serif',
      },
      data: graph.nodes,
      links: graph.links,
      animationDuration: 1000,
      animationEasing: 'cubicOut',
    }],
  }
}

/* ===================================================================
   NEW: 14. Funnel — Data Pipeline Stages
   =================================================================== */
export function buildFunnelOption(data) {
  const total = data.total_collections || 0
  const ctCount = data.ct_collections || 0
  const lungCount = data.lung_related_collections || 0
  const totalPts = data.total_patients || 0

  const stages = [
    { name: '全部数据集', value: total },
    { name: 'CT 相关', value: Math.min(ctCount, total) },
    { name: '肺/胸部', value: Math.min(lungCount, ctCount) },
    { name: '总病例数', value: Math.round(totalPts / 1000) }, // scale down for visual
  ]

  return {
    tooltip: { ...tooltipTheme, trigger: 'item',
      formatter: (params) => {
        const stage = stages[params.dataIndex]
        const realValues = [total, ctCount, lungCount, totalPts]
        const realVal = realValues[params.dataIndex]?.toLocaleString() ?? params.value
        const unit = params.dataIndex === 3 ? ' 例' : ' 个'
        return `<strong>${params.name}</strong><br/>数量：${realVal}${unit}`
      },
    },
    series: [{
      type: 'funnel',
      left: '10%',
      right: '20%',
      top: 20,
      bottom: 20,
      minSize: '20%',
      maxSize: '100%',
      sort: 'descending',
      gap: 4,
      label: {
        show: true,
        position: 'inside',
        formatter: ({ name, value }) => `${name}\n${value.toLocaleString()}`,
        color: '#fff',
        fontSize: 13,
        fontWeight: 600,
        fontFamily: 'Inter, sans-serif',
      },
      labelLine: { show: false },
      itemStyle: {
        borderColor: 'rgba(15,23,42,0.6)',
        borderWidth: 1.5,
      },
      emphasis: {
        label: { fontSize: 15, fontWeight: 'bold' },
        itemStyle: { shadowBlur: 10, shadowColor: 'rgba(99,102,241,0.3)' },
      },
      data: stages.map((s, i) => ({
        ...s,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: CHART_COLORS[i % CHART_COLORS.length] },
            { offset: 1, color: CHART_COLORS[(i + 2) % CHART_COLORS.length] },
          ]),
        },
      })),
      animationDuration: 700,
      animationEasing: 'cubicOut',
    }],
  }
}

/* ===================================================================
   Builder Registry — map chart type → builder function
   =================================================================== */
export const chartBuilderMap = {
  modality:  buildModalityOption,
  treemap:   buildTreemapOption,
  bodypart:  buildBodyPartOption,
  top10:     buildTop10Option,
  lung:      buildLungOption,
  scatter:   buildScatterOption,
  radar:     buildRadarOption,
  gauge:     buildGaugeOption,
  rose:      buildRoseOption,
  pareto:    buildParetoOption,
  heatmap:   buildHeatmapOption,
  boxplot:   buildBoxplotOption,
  sankey:    buildSankeyOption,
  funnel:    buildFunnelOption,
}
