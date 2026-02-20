import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Package, FlaskConical, ClipboardCheck, CheckCircle2,
  Plus, Bot, BarChart3, RefreshCw, AlertCircle, TrendingUp,
  Loader2
} from 'lucide-react'
import {
  BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis,
  CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import StatsCard from '../components/StatsCard.jsx'
import ProductCard from '../components/ProductCard.jsx'
import StageBadge from '../components/StageBadge.jsx'
import RiskBadge from '../components/RiskBadge.jsx'
import { getProductStats, getAnalyticsOverview, getProducts } from '../services/api.js'

const COLORS = ['#4F46E5', '#0D9488', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4']

const FALLBACK_STAGE_DATA = [
  { stage: 'Research', count: 3 },
  { stage: 'Preclinical', count: 5 },
  { stage: 'Clinical Trial', count: 4 },
  { stage: 'Regulatory', count: 2 },
  { stage: 'Approved', count: 3 },
  { stage: 'Market', count: 1 },
]

const FALLBACK_CATEGORY_DATA = [
  { name: 'Medical Device', value: 8 },
  { name: 'Pharmaceutical', value: 5 },
  { name: 'Diagnostic', value: 4 },
  { name: 'Biotechnology', value: 3 },
  { name: 'Digital Health', value: 2 },
]

const FALLBACK_RISK_DATA = [
  { risk: 'Low', count: 6 },
  { risk: 'Medium', count: 8 },
  { risk: 'High', count: 5 },
  { risk: 'Critical', count: 2 },
]

export default function Dashboard() {
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [overview, setOverview] = useState(null)
  const [recentProducts, setRecentProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const [statsData, overviewData, productsData] = await Promise.allSettled([
        getProductStats(),
        getAnalyticsOverview(),
        getProducts({ limit: 5 }),
      ])
      if (statsData.status === 'fulfilled') setStats(statsData.value)
      if (overviewData.status === 'fulfilled') setOverview(overviewData.value)
      if (productsData.status === 'fulfilled') {
        const pList = productsData.value
        setRecentProducts(Array.isArray(pList) ? pList.slice(0, 5) : (pList?.items || pList?.products || []).slice(0, 5))
      }
    } catch (err) {
      setError('Failed to load dashboard data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadData() }, [])

  const statsCards = [
    {
      label: 'Total Products',
      value: stats?.total_products ?? overview?.total_products ?? '--',
      icon: Package,
      color: 'indigo',
      change: stats?.growth_rate,
      changeLabel: 'vs last month',
    },
    {
      label: 'In Clinical Trials',
      value: stats?.clinical_trial_count ?? overview?.in_clinical_trials ?? '--',
      icon: FlaskConical,
      color: 'teal',
      change: null,
    },
    {
      label: 'Regulatory Review',
      value: stats?.regulatory_review_count ?? overview?.in_regulatory_review ?? '--',
      icon: ClipboardCheck,
      color: 'amber',
      change: null,
    },
    {
      label: 'Approved Products',
      value: stats?.approved_count ?? overview?.approved_products ?? '--',
      icon: CheckCircle2,
      color: 'emerald',
      change: null,
    },
  ]

  const stageChartData = overview?.stage_distribution
    ? Object.entries(overview.stage_distribution).map(([stage, count]) => ({ stage, count }))
    : FALLBACK_STAGE_DATA

  const categoryChartData = overview?.category_distribution
    ? Object.entries(overview.category_distribution).map(([name, value]) => ({ name, value }))
    : FALLBACK_CATEGORY_DATA

  const riskChartData = overview?.risk_distribution
    ? Object.entries(overview.risk_distribution).map(([risk, count]) => ({ risk, count }))
    : FALLBACK_RISK_DATA

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <Loader2 className="w-8 h-8 text-indigo-600 animate-spin mx-auto mb-3" />
          <p className="text-gray-500 text-sm">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="p-4 sm:p-6 space-y-6">
      {/* Page header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Overview</h2>
          <p className="text-sm text-gray-500 mt-0.5">Healthcare product pipeline at a glance</p>
        </div>
        <button
          onClick={loadData}
          className="btn-secondary flex items-center gap-2 text-sm"
        >
          <RefreshCw className="w-4 h-4" />
          <span className="hidden sm:inline">Refresh</span>
        </button>
      </div>

      {error && (
        <div className="flex items-center gap-2 bg-amber-50 border border-amber-200 text-amber-800 px-4 py-3 rounded-lg text-sm">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error} — showing sample data</span>
        </div>
      )}

      {/* Stats row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statsCards.map((card) => (
          <StatsCard key={card.label} {...card} />
        ))}
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Products by Stage */}
        <div className="card lg:col-span-2">
          <h3 className="text-sm font-semibold text-gray-700 mb-4">Products by Stage</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={stageChartData} margin={{ top: 0, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="stage" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip
                contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid #e2e8f0' }}
              />
              <Bar dataKey="count" fill="#4F46E5" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Products by Category */}
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-700 mb-4">By Category</h3>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie
                data={categoryChartData}
                cx="50%"
                cy="50%"
                innerRadius={55}
                outerRadius={85}
                paddingAngle={3}
                dataKey="value"
              >
                {categoryChartData.map((entry, index) => (
                  <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid #e2e8f0' }} />
              <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 11 }} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Risk Distribution */}
      <div className="card">
        <h3 className="text-sm font-semibold text-gray-700 mb-4">Risk Distribution</h3>
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={riskChartData} margin={{ top: 0, right: 10, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
            <XAxis dataKey="risk" tick={{ fontSize: 12 }} />
            <YAxis tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid #e2e8f0' }} />
            <Bar dataKey="count" radius={[4, 4, 0, 0]}>
              {riskChartData.map((entry, index) => {
                const colors = { Low: '#10b981', Medium: '#f59e0b', High: '#f97316', Critical: '#ef4444' }
                return <Cell key={entry.risk} fill={colors[entry.risk] || '#6366f1'} />
              })}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Bottom row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Recent Products */}
        <div className="lg:col-span-2 card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-gray-700">Recent Products</h3>
            <button
              onClick={() => navigate('/products')}
              className="text-xs text-indigo-600 hover:text-indigo-700 font-medium"
            >
              View all
            </button>
          </div>
          {recentProducts.length === 0 ? (
            <div className="text-center py-8 text-gray-400 text-sm">
              <Package className="w-8 h-8 mx-auto mb-2 text-gray-300" />
              No products yet.
              <button onClick={() => navigate('/products/new')} className="block mx-auto mt-2 text-indigo-600 hover:underline">
                Add your first product
              </button>
            </div>
          ) : (
            <div className="space-y-2">
              {recentProducts.map((product) => (
                <div
                  key={product.id}
                  className="flex items-center gap-3 py-2 px-3 rounded-lg hover:bg-gray-50 cursor-pointer transition-colors"
                  onClick={() => navigate(`/products/${product.id}`)}
                >
                  <div className="w-8 h-8 rounded-lg bg-indigo-100 flex items-center justify-center flex-shrink-0">
                    <Package className="w-4 h-4 text-indigo-600" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">{product.name}</p>
                    <p className="text-xs text-gray-500 truncate">{product.category} · {product.therapeutic_area}</p>
                  </div>
                  <div className="flex gap-2 flex-shrink-0">
                    <StageBadge stage={product.stage} />
                    <RiskBadge risk={product.risk_level} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-700 mb-4">Quick Actions</h3>
          <div className="space-y-2">
            <button
              onClick={() => navigate('/products/new')}
              className="w-full flex items-center gap-3 px-4 py-3 bg-indigo-50 text-indigo-700 rounded-lg hover:bg-indigo-100 transition-colors text-sm font-medium"
            >
              <Plus className="w-4 h-4" />
              Add New Product
            </button>
            <button
              onClick={() => navigate('/agents/risk')}
              className="w-full flex items-center gap-3 px-4 py-3 bg-teal-50 text-teal-700 rounded-lg hover:bg-teal-100 transition-colors text-sm font-medium"
            >
              <Bot className="w-4 h-4" />
              Run AI Analysis
            </button>
            <button
              onClick={() => navigate('/analytics')}
              className="w-full flex items-center gap-3 px-4 py-3 bg-purple-50 text-purple-700 rounded-lg hover:bg-purple-100 transition-colors text-sm font-medium"
            >
              <BarChart3 className="w-4 h-4" />
              View Pipeline
            </button>
            <button
              onClick={() => navigate('/workflows')}
              className="w-full flex items-center gap-3 px-4 py-3 bg-amber-50 text-amber-700 rounded-lg hover:bg-amber-100 transition-colors text-sm font-medium"
            >
              <TrendingUp className="w-4 h-4" />
              Manage Workflows
            </button>
          </div>

          {/* AI Insight teaser */}
          <div className="mt-4 pt-4 border-t border-gray-100">
            <h4 className="text-xs font-semibold text-gray-600 mb-2 uppercase tracking-wide">AI Insights</h4>
            <div className="bg-gradient-to-br from-indigo-50 to-teal-50 rounded-lg p-3 text-xs text-gray-600">
              <p className="font-medium text-indigo-800 mb-1">Pipeline Health</p>
              <p>Your pipeline shows a healthy distribution with focus on clinical and preclinical stages.</p>
              <button
                onClick={() => navigate('/agents/risk')}
                className="mt-2 text-indigo-600 font-medium hover:underline"
              >
                Get full AI analysis →
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
