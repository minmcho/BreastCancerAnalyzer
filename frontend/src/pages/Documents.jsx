import React, { useState, useEffect } from 'react'
import {
  Plus, FileText, Search, Filter, Loader2, AlertCircle,
  RefreshCw, X, Save, Download, Eye, Calendar, Tag
} from 'lucide-react'
import { getDocuments, createDocument, getProducts } from '../services/api.js'

const DOC_TYPES = [
  'Clinical Study Report', 'Regulatory Submission', 'Risk Assessment',
  'Technical File', 'Quality Manual', 'SOP', 'Protocol', 'Trial Consent Form',
  'Market Analysis', 'Preclinical Report', 'Safety Report', 'Other'
]

const STATUS_CONFIG = {
  draft: { label: 'Draft', className: 'bg-gray-100 text-gray-700' },
  review: { label: 'In Review', className: 'bg-amber-100 text-amber-700' },
  approved: { label: 'Approved', className: 'bg-emerald-100 text-emerald-700' },
  archived: { label: 'Archived', className: 'bg-red-100 text-red-700' },
}

const DEFAULT_FORM = {
  title: '',
  doc_type: '',
  product_id: '',
  status: 'draft',
  content: '',
  version: '1.0',
}

export default function Documents() {
  const [documents, setDocuments] = useState([])
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState(DEFAULT_FORM)
  const [saving, setSaving] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [filterType, setFilterType] = useState('')

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const params = {}
      if (filterType) params.doc_type = filterType
      const [docsData, prodsData] = await Promise.allSettled([
        getDocuments(params),
        getProducts(),
      ])
      if (docsData.status === 'fulfilled') {
        const list = Array.isArray(docsData.value)
          ? docsData.value
          : (docsData.value?.items || docsData.value?.documents || [])
        setDocuments(list)
      } else {
        setDocuments([])
      }
      if (prodsData.status === 'fulfilled') {
        const list = Array.isArray(prodsData.value)
          ? prodsData.value
          : (prodsData.value?.items || prodsData.value?.products || [])
        setProducts(list)
      }
    } catch (err) {
      setError(err.message || 'Failed to load documents')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadData() }, [filterType])

  const handleCreate = async () => {
    if (!form.title.trim() || !form.doc_type) return
    setSaving(true)
    try {
      await createDocument({
        ...form,
        product_id: form.product_id || null,
      })
      setShowModal(false)
      setForm(DEFAULT_FORM)
      loadData()
    } catch (err) {
      setError(err.message || 'Failed to create document')
    } finally {
      setSaving(false)
    }
  }

  const filteredDocs = documents.filter((doc) => {
    if (!searchQuery) return true
    const q = searchQuery.toLowerCase()
    return (
      (doc.title || '').toLowerCase().includes(q) ||
      (doc.doc_type || '').toLowerCase().includes(q)
    )
  })

  const getProductName = (productId) => {
    const product = products.find((p) => String(p.id) === String(productId))
    return product?.name || '—'
  }

  return (
    <div className="p-4 sm:p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Documents</h2>
          <p className="text-sm text-gray-500 mt-0.5">
            {loading ? 'Loading...' : `${filteredDocs.length} document${filteredDocs.length !== 1 ? 's' : ''}`}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={loadData} className="btn-secondary flex items-center gap-2 text-sm">
            <RefreshCw className="w-4 h-4" />
            <span className="hidden sm:inline">Refresh</span>
          </button>
          <button
            onClick={() => setShowModal(true)}
            className="btn-primary flex items-center gap-2 text-sm"
          >
            <Plus className="w-4 h-4" />
            Add Document
          </button>
        </div>
      </div>

      {/* Filter bar */}
      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search documents..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="input pl-9"
          />
        </div>
        <select
          value={filterType}
          onChange={(e) => setFilterType(e.target.value)}
          className="input sm:w-52"
        >
          <option value="">All Types</option>
          {DOC_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
        </select>
        {(searchQuery || filterType) && (
          <button
            onClick={() => { setSearchQuery(''); setFilterType('') }}
            className="btn-secondary text-sm flex-shrink-0"
          >
            Clear
          </button>
        )}
      </div>

      {/* Error */}
      {error && (
        <div className="flex items-center gap-2 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
          <button onClick={() => setError(null)} className="ml-auto">✕</button>
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
        </div>
      ) : filteredDocs.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-16 text-center">
          <div className="w-16 h-16 bg-gray-100 rounded-2xl flex items-center justify-center mb-4">
            <FileText className="w-8 h-8 text-gray-400" />
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No documents found</h3>
          <p className="text-gray-500 text-sm mb-6 max-w-sm">
            {searchQuery || filterType
              ? 'Try adjusting your search or filter criteria.'
              : 'Start by adding regulatory submissions, clinical reports, and technical documents.'}
          </p>
          {!(searchQuery || filterType) && (
            <button onClick={() => setShowModal(true)} className="btn-primary flex items-center gap-2">
              <Plus className="w-4 h-4" />
              Add First Document
            </button>
          )}
        </div>
      ) : (
        /* Documents table */
        <div className="card !p-0 overflow-hidden">
          {/* Table header - desktop */}
          <div className="hidden sm:grid grid-cols-12 px-6 py-3 border-b border-gray-100 bg-gray-50">
            <div className="col-span-4 text-xs font-semibold text-gray-500 uppercase tracking-wide">Title</div>
            <div className="col-span-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Type</div>
            <div className="col-span-2 text-xs font-semibold text-gray-500 uppercase tracking-wide">Product</div>
            <div className="col-span-2 text-xs font-semibold text-gray-500 uppercase tracking-wide">Status</div>
            <div className="col-span-1 text-xs font-semibold text-gray-500 uppercase tracking-wide">Date</div>
          </div>

          {/* Rows */}
          <div className="divide-y divide-gray-50">
            {filteredDocs.map((doc) => {
              const statusCfg = STATUS_CONFIG[doc.status] || STATUS_CONFIG.draft
              const dateStr = doc.created_at
                ? new Date(doc.created_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: '2-digit' })
                : '—'

              return (
                <div
                  key={doc.id}
                  className="flex flex-col sm:grid sm:grid-cols-12 items-start sm:items-center gap-2 sm:gap-0 px-6 py-4 hover:bg-gray-50 transition-colors cursor-pointer group"
                >
                  {/* Title */}
                  <div className="sm:col-span-4 flex items-start gap-3 w-full">
                    <div className="w-8 h-8 rounded-lg bg-indigo-50 flex items-center justify-center flex-shrink-0 mt-0.5">
                      <FileText className="w-4 h-4 text-indigo-500" />
                    </div>
                    <div className="min-w-0">
                      <p className="text-sm font-semibold text-gray-900 group-hover:text-indigo-600 truncate transition-colors">
                        {doc.title}
                      </p>
                      {doc.version && (
                        <p className="text-xs text-gray-400">v{doc.version}</p>
                      )}
                    </div>
                  </div>

                  {/* Type */}
                  <div className="sm:col-span-3 flex items-center gap-1 text-xs text-gray-600">
                    <Tag className="w-3.5 h-3.5 text-gray-400 sm:hidden" />
                    <span>{doc.doc_type || '—'}</span>
                  </div>

                  {/* Product */}
                  <div className="sm:col-span-2 text-xs text-gray-500 truncate">
                    {doc.product_id ? getProductName(doc.product_id) : '—'}
                  </div>

                  {/* Status */}
                  <div className="sm:col-span-2">
                    <span className={`badge ${statusCfg.className}`}>{statusCfg.label}</span>
                  </div>

                  {/* Date */}
                  <div className="sm:col-span-1 flex items-center gap-1 text-xs text-gray-400">
                    <Calendar className="w-3.5 h-3.5 sm:hidden" />
                    {dateStr}
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Create Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-lg max-h-[90vh] overflow-y-auto">
            {/* Modal header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
              <h3 className="text-lg font-bold text-gray-900">Add Document</h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal body */}
            <div className="px-6 py-5 space-y-4">
              <div>
                <label className="label">Title *</label>
                <input
                  className="input"
                  value={form.title}
                  onChange={(e) => setForm((p) => ({ ...p, title: e.target.value }))}
                  placeholder="e.g. FDA 510(k) Submission - CardioScan"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Document Type *</label>
                  <select
                    className="input"
                    value={form.doc_type}
                    onChange={(e) => setForm((p) => ({ ...p, doc_type: e.target.value }))}
                  >
                    <option value="">Select type</option>
                    {DOC_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>
                <div>
                  <label className="label">Status</label>
                  <select
                    className="input"
                    value={form.status}
                    onChange={(e) => setForm((p) => ({ ...p, status: e.target.value }))}
                  >
                    {Object.entries(STATUS_CONFIG).map(([k, v]) => (
                      <option key={k} value={k}>{v.label}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Product</label>
                  <select
                    className="input"
                    value={form.product_id}
                    onChange={(e) => setForm((p) => ({ ...p, product_id: e.target.value }))}
                  >
                    <option value="">No product</option>
                    {products.map((p) => (
                      <option key={p.id} value={p.id}>{p.name}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="label">Version</label>
                  <input
                    className="input"
                    value={form.version}
                    onChange={(e) => setForm((p) => ({ ...p, version: e.target.value }))}
                    placeholder="e.g. 1.0"
                  />
                </div>
              </div>
              <div>
                <label className="label">Content / Abstract</label>
                <textarea
                  className="input resize-none"
                  rows={4}
                  value={form.content}
                  onChange={(e) => setForm((p) => ({ ...p, content: e.target.value }))}
                  placeholder="Document summary or content..."
                />
              </div>
            </div>

            {/* Modal footer */}
            <div className="flex items-center justify-end gap-3 px-6 py-4 border-t border-gray-200">
              <button onClick={() => setShowModal(false)} className="btn-secondary">Cancel</button>
              <button
                onClick={handleCreate}
                disabled={!form.title.trim() || !form.doc_type || saving}
                className="btn-primary flex items-center gap-2"
              >
                {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
                {saving ? 'Saving...' : 'Add Document'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
