import React, { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Plus, Search, Filter, Package, Loader2, AlertCircle, RefreshCw } from 'lucide-react'
import ProductCard from '../components/ProductCard.jsx'
import { getProducts } from '../services/api.js'

const CATEGORIES = ['Medical Device', 'Pharmaceutical', 'Diagnostic', 'Biotechnology', 'Digital Health', 'In Vitro Diagnostic', 'Combination Product', 'Other']
const STAGES = ['Research', 'Preclinical', 'Clinical Trial', 'Regulatory Review', 'Approved', 'Market']
const RISK_LEVELS = ['Low', 'Medium', 'High', 'Critical']

export default function Products() {
  const navigate = useNavigate()
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [filters, setFilters] = useState({
    search: '',
    category: '',
    stage: '',
    risk_level: '',
  })

  const loadProducts = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const params = {}
      if (filters.search) params.search = filters.search
      if (filters.category) params.category = filters.category
      if (filters.stage) params.stage = filters.stage
      if (filters.risk_level) params.risk_level = filters.risk_level
      const data = await getProducts(params)
      const list = Array.isArray(data)
        ? data
        : (data?.items || data?.products || data?.data || [])
      setProducts(list)
    } catch (err) {
      setError(err.message || 'Failed to load products')
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => {
    const timer = setTimeout(() => { loadProducts() }, 300)
    return () => clearTimeout(timer)
  }, [loadProducts])

  const handleFilterChange = (key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }))
  }

  const clearFilters = () => {
    setFilters({ search: '', category: '', stage: '', risk_level: '' })
  }

  const hasFilters = Object.values(filters).some(Boolean)

  return (
    <div className="p-4 sm:p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Products</h2>
          <p className="text-sm text-gray-500 mt-0.5">
            {loading ? 'Loading...' : `${products.length} product${products.length !== 1 ? 's' : ''} found`}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={loadProducts} className="btn-secondary flex items-center gap-2 text-sm">
            <RefreshCw className="w-4 h-4" />
            <span className="hidden sm:inline">Refresh</span>
          </button>
          <button
            onClick={() => navigate('/products/new')}
            className="btn-primary flex items-center gap-2 text-sm"
          >
            <Plus className="w-4 h-4" />
            Add Product
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="card !p-4">
        <div className="flex flex-col sm:flex-row gap-3">
          {/* Search */}
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search products..."
              value={filters.search}
              onChange={(e) => handleFilterChange('search', e.target.value)}
              className="input pl-9"
            />
          </div>
          {/* Category */}
          <select
            value={filters.category}
            onChange={(e) => handleFilterChange('category', e.target.value)}
            className="input sm:w-40"
          >
            <option value="">All Categories</option>
            {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          {/* Stage */}
          <select
            value={filters.stage}
            onChange={(e) => handleFilterChange('stage', e.target.value)}
            className="input sm:w-44"
          >
            <option value="">All Stages</option>
            {STAGES.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
          {/* Risk */}
          <select
            value={filters.risk_level}
            onChange={(e) => handleFilterChange('risk_level', e.target.value)}
            className="input sm:w-36"
          >
            <option value="">All Risks</option>
            {RISK_LEVELS.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
          {hasFilters && (
            <button onClick={clearFilters} className="btn-secondary text-sm flex-shrink-0">
              Clear
            </button>
          )}
        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="flex items-center gap-2 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
          <button onClick={loadProducts} className="ml-auto text-red-700 hover:text-red-800 font-medium underline text-xs">
            Retry
          </button>
        </div>
      )}

      {/* Loading */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <Loader2 className="w-8 h-8 text-indigo-600 animate-spin mx-auto mb-3" />
            <p className="text-gray-500 text-sm">Loading products...</p>
          </div>
        </div>
      ) : products.length === 0 ? (
        /* Empty state */
        <div className="flex flex-col items-center justify-center py-16 text-center">
          <div className="w-16 h-16 bg-gray-100 rounded-2xl flex items-center justify-center mb-4">
            <Package className="w-8 h-8 text-gray-400" />
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            {hasFilters ? 'No matching products' : 'No products yet'}
          </h3>
          <p className="text-gray-500 text-sm mb-6 max-w-sm">
            {hasFilters
              ? 'Try adjusting your filters to find what you\'re looking for.'
              : 'Get started by adding your first healthcare product to the pipeline.'}
          </p>
          {hasFilters ? (
            <button onClick={clearFilters} className="btn-secondary">Clear Filters</button>
          ) : (
            <button onClick={() => navigate('/products/new')} className="btn-primary flex items-center gap-2">
              <Plus className="w-4 h-4" />
              Add First Product
            </button>
          )}
        </div>
      ) : (
        /* Product grid */
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </div>
  )
}
