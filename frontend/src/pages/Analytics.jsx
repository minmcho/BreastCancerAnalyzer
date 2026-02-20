import React, { useState, useEffect } from 'react'
import {
  AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell,
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import {
  TrendingUp, Package, FlaskConical, CheckCircle2,
  AlertTriangle, Loader2, RefreshCw, ArrowRight
} from 'lucide-react'
import StatsCard from '../components/StatsCard.jsx'
import { getAnalyticsOverview, getAnalyticsPipeline, getProductStats } from '../services/api.js'

const COLORS = ['#4F46E5', '#0D9488', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4']

// Simulated growth data (12 months)
const generateGrowthData = () => {
  const months = ['Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb']
  let total = 8
  return months.map((month) => {
    total += Math.floor(Math.random() * 3)
    return { month, products: total, clinical: Math.floor(total * 0.3), approved: Math.floor(total * 0.15) }
  })
}

const GROWTH_DATA = generateGrowthData()

const BUDGET_DATA = [
  { category: 'Medical Device', budget: 42.5, products: 8 },
  { category: 'Pharma', budget: 78.2, products: 5 },
  { category: 'Diagnostic', budget: 18.9, products: 4 },
  { category: 'Biotech', budget: 62.0, products: 3 },
  { category: 'Digital Health', budget: 9.5, products: 2 },
]

const RADAR_DATA = [
  { dimension: 'Technical', score: 72 },
  { dimension: 'Regulatory', score: 58 },
  { dimension: 'Market', score: 65 },
  { dimension: 'Clinical', score: 48 },
  { dimension: 'Financial', score: 80 },
  { dimension: 'Operational', score: 70 },
]

const STAGE_PIPELINE = [
  { stage: 'Research', count: 3, color: '#8b5cf6' },
  { stage: 'Preclinical', count: 5, color: '#4F46E5' },
  { stage: 'Clinical Trial', count: 4, color: '#0D9488' },
  { stage: 'Reg. Review', count: 2, color: '#f59e0b' },
  { stage: 'Approved', count: 3, color: '#10b981' },
  { stage: 'Market', count: 1, color: '#06b6d4' },
]

export default function Analytics() {
  const [overview, setOverview] = useState(null)
  const [pipeline, setPipeline] = useState(null)
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const [ov, pl, st] = await Promise.allSettled([
        getAnalyticsOverview(),
        getAnalyticsPipeline(),
        getProductStats(),
      ])
      if (ov.status === 'fulfilled') setOverview(ov.value)
      if (pl.status === 'fulfilled') setPipeline(pl.value)
      if (st.status === 'fulfilled') setStats(st.value)
    } catch (err) {
      setError('Some analytics data unavailable — showing sample data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadData() }, [])

  const totalProducts = stats?.total_products ?? overview?.total_products ?? 18
  const clinicalCount = stats?.clinical_trial_count ?? overview?.in_clinical_trials ?? 4
  const approvedCount = stats?.approved_count ?? overview?.approved_products ?? 3
  const highRiskCount = stats?.high_risk_count ?? overview?.high_risk_products ?? 7

  const stageData = overview?.stage_distribution
    ? Object.entries(overview.stage_distribution).map(([stage, count], i) => ({
        stage, count, color: COLORS[i % COLORS.length]
      }))
    : STAGE_PIPELINE

  const categoryPieData = overview?.category_distribution
    ? Object.entries(overview.category_distribution).map(([name, value]) => ({ name, value }))
    : BUDGET_DATA.map((d) => ({ name: d.category, value: d.products }))

  return (
    <div className="p-4 sm:p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Analytics</h2>
          <p className="text-sm text-gray-500 mt-0.5">Product pipeline performance and risk overview</p>
        </div>
        <button onClick={loadData} className="btn-secondary flex items-center gap-2 text-sm">
          <RefreshCw className="w-4 h-4" />
          <span className="hidden sm:inline">Refresh</span>
        </button>
      </div>

      {error && (
        <div className="flex items-center gap-2 text-amber-700 bg-amber-50 border border-amber-200 px-4 py-3 rounded-lg text-sm">
          <AlertTriangle className="w-4 h-4 flex-shrink-0" />
          {error}
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
        </div>
      ) : (
        <>
          {/* Stats row */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <StatsCard label="Total Products" value={totalProducts} icon={Package} color="indigo" change={12} changeLabel="vs last quarter" />
            <StatsCard label="In Clinical Trials" value={clinicalCount} icon={FlaskConical} color="teal" />
            <StatsCard label="Approved" value={approvedCount} icon={CheckCircle2} color="emerald" change={1} changeLabel="this month" />
            <StatsCard label="High Risk" value={highRiskCount} icon={AlertTriangle} color="amber" />
          </div>

          {/* Pipeline visualization */}
          <div className="card">
            <h3 className="text-sm font-semibold text-gray-700 mb-5">Pipeline Overview</h3>
            <div className="flex flex-wrap gap-2">
              {stageData.map((stage, i) => (
                <div key={stage.stage} className="flex flex-col items-center">
                  <div
                    className="w-full min-w-[80px] flex flex-col items-center justify-center rounded-xl p-4 text-white"
                    style={{ backgroundColor: stage.color }}
                  >
                    <span className="text-2xl font-bold">{stage.count}</span>
                    <span className="text-xs font-medium mt-1 opacity-90 text-center">{stage.stage}</span>
                  </div>
                  {i < stageData.length - 1 && (
                    <div className="hidden sm:flex items-center self-center">
                      <ArrowRight className="w-4 h-4 text-gray-300 absolute" style={{ left: '100%' }} />
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Charts grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Growth Over Time */}
            <div className="card">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">Product Growth (12 Months)</h3>
              <ResponsiveContainer width="100%" height={220}>
                <AreaChart data={GROWTH_DATA} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorTotal" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#4F46E5" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#4F46E5" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="colorClinical" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#0D9488" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#0D9488" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                  <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 11 }} />
                  <Area type="monotone" dataKey="products" stroke="#4F46E5" fill="url(#colorTotal)" strokeWidth={2} name="Total" />
                  <Area type="monotone" dataKey="clinical" stroke="#0D9488" fill="url(#colorClinical)" strokeWidth={2} name="Clinical" />
                  <Area type="monotone" dataKey="approved" stroke="#10b981" fill="none" strokeWidth={2} strokeDasharray="4 2" name="Approved" />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            {/* Budget by Category */}
            <div className="card">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">Budget Allocation by Category ($M)</h3>
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={BUDGET_DATA} layout="vertical" margin={{ top: 0, right: 20, left: 20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" horizontal={false} />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis type="category" dataKey="category" tick={{ fontSize: 11 }} width={80} />
                  <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} formatter={(v) => [`$${v}M`, 'Budget']} />
                  <Bar dataKey="budget" fill="#4F46E5" radius={[0, 4, 4, 0]}>
                    {BUDGET_DATA.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Risk Radar */}
            <div className="card">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">Risk Dimension Analysis</h3>
              <ResponsiveContainer width="100%" height={260}>
                <RadarChart data={RADAR_DATA}>
                  <PolarGrid stroke="#e2e8f0" />
                  <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 11 }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10 }} />
                  <Radar name="Risk Score" dataKey="score" stroke="#4F46E5" fill="#4F46E5" fillOpacity={0.25} strokeWidth={2} />
                  <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} formatter={(v) => [`${v}%`, 'Risk Score']} />
                </RadarChart>
              </ResponsiveContainer>
            </div>

            {/* Stage Distribution Pie */}
            <div className="card">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">Stage Distribution</h3>
              <ResponsiveContainer width="100%" height={260}>
                <PieChart>
                  <Pie
                    data={stageData}
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    innerRadius={50}
                    paddingAngle={3}
                    dataKey="count"
                    nameKey="stage"
                  >
                    {stageData.map((entry, index) => (
                      <Cell key={entry.stage} fill={entry.color || COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                  <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 11 }} formatter={(v) => v} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Key Metrics Table */}
          <div className="card overflow-hidden">
            <h3 className="text-sm font-semibold text-gray-700 mb-4">Pipeline Stage Metrics</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-100">
                    <th className="text-left py-2 px-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Stage</th>
                    <th className="text-right py-2 px-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Products</th>
                    <th className="text-right py-2 px-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">% of Total</th>
                    <th className="text-left py-2 px-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Distribution</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {stageData.map((s) => (
                    <tr key={s.stage} className="hover:bg-gray-50 transition-colors">
                      <td className="py-3 px-3">
                        <div className="flex items-center gap-2">
                          <div className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: s.color }} />
                          <span className="font-medium text-gray-800">{s.stage}</span>
                        </div>
                      </td>
                      <td className="py-3 px-3 text-right font-semibold text-gray-900">{s.count}</td>
                      <td className="py-3 px-3 text-right text-gray-500">{((s.count / totalProducts) * 100).toFixed(1)}%</td>
                      <td className="py-3 px-3">
                        <div className="h-2 bg-gray-100 rounded-full w-24">
                          <div
                            className="h-2 rounded-full"
                            style={{
                              width: `${(s.count / Math.max(...stageData.map((x) => x.count))) * 100}%`,
                              backgroundColor: s.color,
                            }}
                          />
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
