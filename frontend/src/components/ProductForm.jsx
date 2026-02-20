import React, { useState } from 'react'
import { Save, X } from 'lucide-react'

const CATEGORIES = [
  'Medical Device', 'Pharmaceutical', 'Diagnostic', 'Biotechnology',
  'Digital Health', 'In Vitro Diagnostic', 'Combination Product', 'Other'
]
const STAGES = [
  'Research', 'Preclinical', 'Clinical Trial', 'Regulatory Review', 'Approved', 'Market'
]
const REGULATORY_PATHWAYS = [
  '510(k)', 'PMA', 'De Novo', 'HDE', 'NDA', 'BLA', 'ANDA', 'CE Marking', 'Other'
]
const RISK_LEVELS = ['Low', 'Medium', 'High', 'Critical']
const PRIORITIES = [1, 2, 3, 4, 5]

const defaultValues = {
  name: '',
  category: '',
  stage: '',
  description: '',
  therapeutic_area: '',
  target_population: '',
  regulatory_pathway: '',
  regulatory_status: '',
  market_size: '',
  risk_level: '',
  priority: '',
  lead_researcher: '',
  team_size: '',
  budget: '',
  notes: '',
}

export default function ProductForm({ initialData, onSubmit, onCancel, isLoading }) {
  const [formData, setFormData] = useState({ ...defaultValues, ...initialData })
  const [errors, setErrors] = useState({})

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData((prev) => ({ ...prev, [name]: value }))
    if (errors[name]) setErrors((prev) => ({ ...prev, [name]: '' }))
  }

  const validate = () => {
    const newErrors = {}
    if (!formData.name.trim()) newErrors.name = 'Product name is required'
    if (!formData.category) newErrors.category = 'Category is required'
    if (!formData.stage) newErrors.stage = 'Stage is required'
    return newErrors
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    const newErrors = validate()
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors)
      return
    }
    const payload = { ...formData }
    if (payload.market_size) payload.market_size = parseFloat(payload.market_size)
    if (payload.team_size) payload.team_size = parseInt(payload.team_size)
    if (payload.budget) payload.budget = parseFloat(payload.budget)
    if (payload.priority) payload.priority = parseInt(payload.priority)
    onSubmit(payload)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Basic Info */}
      <div className="card">
        <h2 className="text-base font-semibold text-gray-900 mb-4">Basic Information</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2">
            <label className="label">Product Name *</label>
            <input
              name="name"
              value={formData.name}
              onChange={handleChange}
              className={`input ${errors.name ? 'border-red-500 ring-1 ring-red-500' : ''}`}
              placeholder="e.g. CardioScan AI Diagnostic System"
            />
            {errors.name && <p className="mt-1 text-xs text-red-600">{errors.name}</p>}
          </div>
          <div>
            <label className="label">Category *</label>
            <select
              name="category"
              value={formData.category}
              onChange={handleChange}
              className={`input ${errors.category ? 'border-red-500 ring-1 ring-red-500' : ''}`}
            >
              <option value="">Select category</option>
              {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
            {errors.category && <p className="mt-1 text-xs text-red-600">{errors.category}</p>}
          </div>
          <div>
            <label className="label">Development Stage *</label>
            <select
              name="stage"
              value={formData.stage}
              onChange={handleChange}
              className={`input ${errors.stage ? 'border-red-500 ring-1 ring-red-500' : ''}`}
            >
              <option value="">Select stage</option>
              {STAGES.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
            {errors.stage && <p className="mt-1 text-xs text-red-600">{errors.stage}</p>}
          </div>
          <div className="sm:col-span-2">
            <label className="label">Description</label>
            <textarea
              name="description"
              value={formData.description}
              onChange={handleChange}
              rows={3}
              className="input resize-none"
              placeholder="Describe the product, its purpose and key features..."
            />
          </div>
        </div>
      </div>

      {/* Clinical & Regulatory */}
      <div className="card">
        <h2 className="text-base font-semibold text-gray-900 mb-4">Clinical & Regulatory</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="label">Therapeutic Area</label>
            <input
              name="therapeutic_area"
              value={formData.therapeutic_area}
              onChange={handleChange}
              className="input"
              placeholder="e.g. Oncology, Cardiology"
            />
          </div>
          <div>
            <label className="label">Target Population</label>
            <input
              name="target_population"
              value={formData.target_population}
              onChange={handleChange}
              className="input"
              placeholder="e.g. Adults 18+ with Type 2 Diabetes"
            />
          </div>
          <div>
            <label className="label">Regulatory Pathway</label>
            <select
              name="regulatory_pathway"
              value={formData.regulatory_pathway}
              onChange={handleChange}
              className="input"
            >
              <option value="">Select pathway</option>
              {REGULATORY_PATHWAYS.map((p) => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Regulatory Status</label>
            <input
              name="regulatory_status"
              value={formData.regulatory_status}
              onChange={handleChange}
              className="input"
              placeholder="e.g. Pre-submission meeting scheduled"
            />
          </div>
        </div>
      </div>

      {/* Market & Business */}
      <div className="card">
        <h2 className="text-base font-semibold text-gray-900 mb-4">Market & Business</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="label">Market Size (Million USD)</label>
            <input
              name="market_size"
              type="number"
              min="0"
              step="0.1"
              value={formData.market_size}
              onChange={handleChange}
              className="input"
              placeholder="e.g. 500"
            />
          </div>
          <div>
            <label className="label">Risk Level</label>
            <select
              name="risk_level"
              value={formData.risk_level}
              onChange={handleChange}
              className="input"
            >
              <option value="">Select risk level</option>
              {RISK_LEVELS.map((r) => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Priority (1=Lowest, 5=Highest)</label>
            <select
              name="priority"
              value={formData.priority}
              onChange={handleChange}
              className="input"
            >
              <option value="">Select priority</option>
              {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>
        </div>
      </div>

      {/* Team */}
      <div className="card">
        <h2 className="text-base font-semibold text-gray-900 mb-4">Team & Resources</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="label">Lead Researcher</label>
            <input
              name="lead_researcher"
              value={formData.lead_researcher}
              onChange={handleChange}
              className="input"
              placeholder="e.g. Dr. Sarah Johnson"
            />
          </div>
          <div>
            <label className="label">Team Size</label>
            <input
              name="team_size"
              type="number"
              min="1"
              value={formData.team_size}
              onChange={handleChange}
              className="input"
              placeholder="e.g. 12"
            />
          </div>
          <div>
            <label className="label">Budget (Million USD)</label>
            <input
              name="budget"
              type="number"
              min="0"
              step="0.1"
              value={formData.budget}
              onChange={handleChange}
              className="input"
              placeholder="e.g. 25.5"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="label">Notes</label>
            <textarea
              name="notes"
              value={formData.notes}
              onChange={handleChange}
              rows={3}
              className="input resize-none"
              placeholder="Additional notes or comments..."
            />
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex items-center justify-end gap-3">
        {onCancel && (
          <button type="button" onClick={onCancel} className="btn-secondary flex items-center gap-2">
            <X className="w-4 h-4" />
            Cancel
          </button>
        )}
        <button type="submit" disabled={isLoading} className="btn-primary flex items-center gap-2">
          <Save className="w-4 h-4" />
          {isLoading ? 'Saving...' : 'Save Product'}
        </button>
      </div>
    </form>
  )
}
