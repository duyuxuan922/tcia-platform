/**
 * Chart type definitions and insight text generator.
 * Used by AnalyticsPage to render the pill selector and context descriptions.
 */

export const chartTypes = [
  { value: 'modality', label: '模态分布', icon: '🥧', desc: '各模态的数据集分布占比' },
  { value: 'treemap',  label: '部位树图', icon: '🌳', desc: '身体部位数据集树形分布' },
  { value: 'bodypart', label: '部位分布', icon: '📊', desc: '各部位数据集数量统计' },
  { value: 'top10',    label: '病例 Top10', icon: '🏆', desc: '病例数最多的数据集排行' },
  { value: 'lung',     label: '肺部研究', icon: '🫁', desc: '肺部 CT 研究推荐数据集' },
  { value: 'scatter',  label: '散点气泡', icon: '💠', desc: '数据集规模的多维散点图' },
  { value: 'radar',    label: '多维画像', icon: '🕸️', desc: 'Top5 数据集多维度对比' },
  { value: 'gauge',    label: '数据总览', icon: '🎯', desc: 'CT 覆盖率等关键仪表' },
  /* ---- NEW: 4 more chart types ---- */
  { value: 'rose',     label: '玫瑰图',   icon: '🥀', desc: 'Nightingale 玫瑰图展示模态比例' },
  { value: 'pareto',   label: '帕累托图', icon: '📈', desc: 'Top10 累积百分比 "80/20" 分析' },
  { value: 'heatmap',  label: '热力图',   icon: '🔥', desc: '模态×身体部位交叉热力矩阵' },
  { value: 'boxplot',  label: '箱线图',   icon: '📦', desc: '病例数/序列数/影像数分布统计' },
  { value: 'sankey',   label: '桑基图',   icon: '🌊', desc: '模态→部位→数据集流量流向' },
  { value: 'funnel',   label: '漏斗图',   icon: '🔻', desc: '数据流水线各阶段量级递减' },
]

/** Chart types that support click drill-down */
export const DRILLABLE_TYPES = ['modality', 'bodypart', 'treemap']

/**
 * Generate contextual insight text for the current chart type and data.
 * @param {string} type — chart type value
 * @param {object} d — chart data from API
 * @returns {string}
 */
export function getInsightText(type, d) {
  if (!d) return ''
  switch (type) {
    case 'modality':
      return `共 ${d.modality_distribution?.length ?? 0} 种模态，以 CT 为主（${d.ct_collections ?? 0} 个数据集，${d.ct_collections_pct ?? 0}%）。点击扇形可查看各模态详情。`
    case 'treemap':
    case 'bodypart':
      return `涵盖 ${d.body_part_distribution?.length ?? 0} 个身体部位。肺部/胸部相关数据集 ${d.lung_related_collections ?? 0} 个（${d.lung_related_pct ?? 0}%）。点击方块/条形可查看详情。`
    case 'top10':
      return `最大数据集为 ${d.top10_collections?.[0]?.collection_name ?? '-'}（${(d.top10_collections?.[0]?.patient_count ?? 0).toLocaleString()} 例）。全部 ${d.total_collections ?? 0} 个数据集共 ${(d.total_patients ?? 0).toLocaleString()} 例病例。`
    case 'lung':
      return `推荐肺部 CT 研究数据集 ${d.lung_ct_recommendations?.length ?? 0} 个，涵盖 ${(d.lung_ct_recommendations?.reduce?.((s, x) => s + x.patient_count, 0) ?? 0).toLocaleString()} 例病例。`
    case 'scatter':
      return `气泡大小代表影像数，颜色代表模态。鼠标悬停查看各数据集详情。共 ${d.top10_collections?.length ?? 0} 个数据集参与对比。`
    case 'radar':
      return `Top 5 数据集多维对比：病例数、序列数、影像数三项指标归一化显示。面积越大表示综合数据规模越大。`
    case 'gauge':
      return `CT 占比 ${d.ct_collections_pct ?? 0}%，肺部相关占比 ${d.lung_related_pct ?? 0}%。数据集总数 ${d.total_collections ?? 0}，总病例数 ${(d.total_patients ?? 0).toLocaleString()}。`
    case 'rose':
      return `玫瑰图以花瓣面积展示各模态数据集占比，角度相同、半径代表数值。CT 模态 ${d.ct_collections_pct ?? 0}% 占据主导。`
    case 'pareto': {
      const top = d.top10_collections?.[0]
      return `前 3 个数据集占全部病例的 ${top ? ((d.top10_collections?.slice(0, 3).reduce((s, x) => s + x.patient_count, 0) / (d.total_patients || 1)) * 100).toFixed(0) : 0}%。折线展示累积百分比趋势。`
    }
    case 'heatmap':
      return `热力图展示各模态在不同身体部位的数据集分布密度。颜色越深表示该交叉区域数据集越多。`
    case 'boxplot':
      return `箱线图展示各数据集的病例数/序列数/影像数分布范围。箱体=Q1-Q3，中线=中位数，须=1.5×IQR。`
    case 'sankey':
      return `桑基图展示从成像模态到身体部位再到具体数据集的流量流向。连线越宽表示该路径的数据集越多。`
    case 'funnel':
      return `漏斗图展示从全部数据集到关键子集的逐级筛选过程。每一级代表一个筛选维度，宽度代表剩余数量。`
    default:
      return ''
  }
}
