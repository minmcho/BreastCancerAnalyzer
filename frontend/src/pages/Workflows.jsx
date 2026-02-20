import React, { useState, useEffect } from 'react'
import {
  Plus, Loader2, AlertCircle, RefreshCw, GitBranch,
  Filter, X, Save, ChevronDown
} from 'lucide-react'
import WorkflowCard from '../components/WorkflowCard.jsx'
import { getWorkflows, createWorkflow, updateWorkflow, deleteWorkflow, getProducts } from '../services/api.js'

const COLUMNS = [
  { id: 'pending', label: 'Pending', color: 'bg-gray-100 text-gray-700', dot: 'bg-gray-400' },
  { id: 'in_progress', label: 'In Progress', color: 'bg-blue-100 text-blue-700', dot: 'bg-blue-500' },
  { id: 'review', label: 'Review', color: 'bg-amber-100 text-amber-700', dot: 'bg-amber-500' },
  { id: 'completed', label: 'Completed', color: 'bg-emerald-100 text-emerald-700', dot: 'bg-emerald-500' },
  { id: 'blocked', label: 'Blocked', color: 'bg-red-100 text-red-700', dot: 'bg-red-500' },
]

const DEFAULT_FORM = {
  title: '',
  description: '',
  status: 'pending',
  priority: 'medium',
  assigned_to: '',
  due_date: '',
  product_id: '',
  completion_percentage: 0,
}

export default function Workflows() {
  const [workflows, setWorkflows] = useState([])
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState(DEFAULT_FORM)
  const [saving, setSaving] = useState(false)
  const [filterProduct, setFilterProduct] = useState('')

  const loadData = async () => {
    setLoading(true)
    setError(null)
    try {
      const params = filterProduct ? { product_id: filterProduct } : {}
      const [wfData, prodData] = await Promise.allSettled([
        getWorkflows(params),
        getProducts(),
      ])
      if (wfData.status === 'fulfilled') {
        const list = Array.isArray(wfData.value)
          ? wfData.value
          : (wfData.value?.items || wfData.value?.workflows || [])
        setWorkflows(list)
      } else {
        setWorkflows([])
      }
      if (prodData.status === 'fulfilled') {
        const list = Array.isArray(prodData.value)
          ? prodData.value
          : (prodData.value?.items || prodData.value?.products || [])
        setProducts(list)
      }
    } catch (err) {
      setError(err.message || 'Failed to load workflows')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadData() }, [filterProduct])

  const handleCreate = async () => {
    if (!form.title.trim()) return
    setSaving(true)
    try {
      const payload = {
        ...form,
        product_id: form.product_id || null,
        completion_percentage: parseInt(form.completion_percentage) || 0,
      }
      await createWorkflow(payload)
      setShowModal(false)
      setForm(DEFAULT_FORM)
      loadData()
    } catch (err) {
      setError(err.message || 'Failed to create workflow')
    } finally {
      setSaving(false)
    }
  }

  const getColumnWorkflows = (columnId) => {
    return workflows.filter((wf) => {
      const status = (wf.status || '').toLowerCase().replace(' ', '_')
      return status === columnId
    })
  }

  return (
    <div className="p-4 sm:p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Workflows</h2>
          <p className="text-sm text-gray-500 mt-0.5">
            {loading ? 'Loading...' : `${workflows.length} workflow${workflows.length !== 1 ? 's' : ''}`}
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
            Add Workflow
          </button>
        </div>
      </div>

      {/* Filter bar */}
      <div className="flex items-center gap-3">
        <Filter className="w-4 h-4 text-gray-400 flex-shrink-0" />
        <select
          value={filterProduct}
          onChange={(e) => setFilterProduct(e.target.value)}
          className="input sm:w-60"
        >
          <option value="">All Products</option>
          {products.map((p) => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>
        {filterProduct && (
          <button onClick={() => setFilterProduct('')} className="text-gray-400 hover:text-gray-600">
            <X className="w-4 h-4" />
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
      ) : (
        /* Kanban board */
        <div className="flex gap-4 overflow-x-auto pb-4">
          {COLUMNS.map((col) => {
            const colWorkflows = getColumnWorkflows(col.id)
            return (
              <div key={col.id} className="flex-shrink-0 w-72">
                {/* Column header */}
                <div className="flex items-center gap-2 mb-3">
                  <div className={`w-2.5 h-2.5 rounded-full ${col.dot}`} />
                  <span className={`badge ${col.color}`}>{col.label}</span>
                  <span className="text-xs text-gray-400 font-medium ml-auto">{colWorkflows.length}</span>
                </div>

                {/* Column cards */}
                <div className="space-y-3 min-h-[200px]">
                  {colWorkflows.length === 0 ? (
                    <div className="flex flex-col items-center justify-center h-24 bg-white border-2 border-dashed border-gray-200 rounded-xl text-gray-300 text-xs">
                      <GitBranch className="w-5 h-5 mb-1" />
                      No workflows
                    </div>
                  ) : (
                    colWorkflows.map((wf) => (
                      <WorkflowCard key={wf.id} workflow={wf} />
                    ))
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Create Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-lg max-h-[90vh] overflow-y-auto">
            {/* Modal header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
              <h3 className="text-lg font-bold text-gray-900">Create Workflow</h3>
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
                  placeholder="e.g. FDA Pre-submission Meeting"
                />
              </div>
              <div>
                <label className="label">Description</label>
                <textarea
                  className="input resize-none"
                  rows={2}
                  value={form.description}
                  onChange={(e) => setForm((p) => ({ ...p, description: e.target.value }))}
                  placeholder="Brief description of this workflow..."
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Status</label>
                  <select
                    className="input"
                    value={form.status}
                    onChange={(e) => setForm((p) => ({ ...p, status: e.target.value }))}
                  >
                    {COLUMNS.map((c) => (
                      <option key={c.id} value={c.id}>{c.label}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="label">Priority</label>
                  <select
                    className="input"
                    value={form.priority}
                    onChange={(e) => setForm((p) => ({ ...p, priority: e.target.value }))}
                  >
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                    <option value="critical">Critical</option>
                  </select>
                </div>
              </div>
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
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Assigned To</label>
                  <input
                    className="input"
                    value={form.assigned_to}
                    onChange={(e) => setForm((p) => ({ ...p, assigned_to: e.target.value }))}
                    placeholder="e.g. Dr. Smith"
                  />
                </div>
                <div>
                  <label className="label">Due Date</label>
                  <input
                    type="date"
                    className="input"
                    value={form.due_date}
                    onChange={(e) => setForm((p) => ({ ...p, due_date: e.target.value }))}
                  />
                </div>
              </div>
              <div>
                <label className="label">Completion % ({form.completion_percentage}%)</label>
                <input
                  type="range"
                  min="0"
                  max="100"
                  step="5"
                  value={form.completion_percentage}
                  onChange={(e) => setForm((p) => ({ ...p, completion_percentage: e.target.value }))}
                  className="w-full accent-indigo-600"
                />
              </div>
            </div>

            {/* Modal footer */}
            <div className="flex items-center justify-end gap-3 px-6 py-4 border-t border-gray-200">
              <button onClick={() => setShowModal(false)} className="btn-secondary">Cancel</button>
              <button
                onClick={handleCreate}
                disabled={!form.title.trim() || saving}
                className="btn-primary flex items-center gap-2"
              >
                {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
                {saving ? 'Creating...' : 'Create Workflow'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
