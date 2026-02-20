import React, { useState, useEffect } from 'react'
import { useParams, useNavigate, useSearchParams } from 'react-router-dom'
import {
  ArrowLeft, Pencil, Trash2, Bot, FileText, GitBranch,
  LayoutGrid, Loader2, AlertCircle, CheckCircle2, Save,
  Users, DollarSign, Target, Calendar, Shield, FlaskConical,
  ShieldCheck
} from 'lucide-react'
import StageBadge from '../components/StageBadge.jsx'
import RiskBadge from '../components/RiskBadge.jsx'
import WorkflowCard from '../components/WorkflowCard.jsx'
import ProductForm from '../components/ProductForm.jsx'
import AgentChatWindow from '../components/AgentChatWindow.jsx'
import { getProduct, updateProduct, deleteProduct, getWorkflows, getDocuments, createWorkflow } from '../services/api.js'

const AGENT_TYPES = [
  { type: 'regulatory', label: 'Regulatory', icon: ShieldCheck, description: 'FDA/EMA compliance analysis' },
  { type: 'clinical', label: 'Clinical', icon: FlaskConical, description: 'Trial design & safety analysis' },
  { type: 'market', label: 'Market', icon: Target, description: 'Market sizing & competition' },
  { type: 'risk', label: 'Risk', icon: Shield, description: 'Risk scoring & mitigation' },
]

const TABS = [
  { id: 'overview', label: 'Overview', icon: LayoutGrid },
  { id: 'workflows', label: 'Workflows', icon: GitBranch },
  { id: 'analysis', label: 'AI Analysis', icon: Bot },
  { id: 'documents', label: 'Documents', icon: FileText },
]

function FieldRow({ label, value }) {
  if (!value && value !== 0) return null
  return (
    <div className="flex flex-col gap-0.5">
      <dt className="text-xs font-medium text-gray-500 uppercase tracking-wide">{label}</dt>
      <dd className="text-sm text-gray-900 font-medium">{value}</dd>
    </div>
  )
}

export default function ProductDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [product, setProduct] = useState(null)
  const [workflows, setWorkflows] = useState([])
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [isEditing, setIsEditing] = useState(searchParams.get('tab') === 'edit')
  const [activeTab, setActiveTab] = useState(searchParams.get('tab') === 'analysis' ? 'analysis' : 'overview')
  const [activeAgent, setActiveAgent] = useState('regulatory')
  const [isSaving, setIsSaving] = useState(false)
  const [saveSuccess, setSaveSuccess] = useState(false)
  const [isDeleting, setIsDeleting] = useState(false)
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)
  const [showWorkflowForm, setShowWorkflowForm] = useState(false)
  const [workflowForm, setWorkflowForm] = useState({ title: '', description: '', priority: 'medium', due_date: '' })

  const loadProduct = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getProduct(id)
      setProduct(data)
    } catch (err) {
      setError(err.message || 'Failed to load product')
    } finally {
      setLoading(false)
    }
  }

  const loadWorkflows = async () => {
    try {
      const data = await getWorkflows({ product_id: id })
      const list = Array.isArray(data) ? data : (data?.items || data?.workflows || [])
      setWorkflows(list)
    } catch {}
  }

  const loadDocuments = async () => {
    try {
      const data = await getDocuments({ product_id: id })
      const list = Array.isArray(data) ? data : (data?.items || data?.documents || [])
      setDocuments(list)
    } catch {}
  }

  useEffect(() => {
    loadProduct()
    loadWorkflows()
    loadDocuments()
  }, [id])

  const handleUpdate = async (data) => {
    setIsSaving(true)
    try {
      const updated = await updateProduct(id, data)
      setProduct(updated)
      setIsEditing(false)
      setSaveSuccess(true)
      setTimeout(() => setSaveSuccess(false), 3000)
    } catch (err) {
      setError(err.message || 'Failed to update product')
    } finally {
      setIsSaving(false)
    }
  }

  const handleDelete = async () => {
    setIsDeleting(true)
    try {
      await deleteProduct(id)
      navigate('/products')
    } catch (err) {
      setError(err.message || 'Failed to delete product')
      setIsDeleting(false)
      setShowDeleteConfirm(false)
    }
  }

  const handleAddWorkflow = async () => {
    try {
      await createWorkflow({ ...workflowForm, product_id: id })
      setShowWorkflowForm(false)
      setWorkflowForm({ title: '', description: '', priority: 'medium', due_date: '' })
      loadWorkflows()
    } catch (err) {
      setError(err.message || 'Failed to create workflow')
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <Loader2 className="w-8 h-8 text-indigo-600 animate-spin mx-auto mb-3" />
          <p className="text-gray-500 text-sm">Loading product...</p>
        </div>
      </div>
    )
  }

  if (error && !product) {
    return (
      <div className="p-6">
        <div className="flex items-center gap-3 text-red-600 bg-red-50 border border-red-200 rounded-xl p-6">
          <AlertCircle className="w-6 h-6 flex-shrink-0" />
          <div>
            <p className="font-semibold">Failed to load product</p>
            <p className="text-sm text-red-500">{error}</p>
          </div>
          <button onClick={() => navigate('/products')} className="ml-auto btn-secondary text-sm">
            Back to Products
          </button>
        </div>
      </div>
    )
  }

  if (!product) return null

  const activeAgentConfig = AGENT_TYPES.find((a) => a.type === activeAgent)

  return (
    <div className="p-4 sm:p-6 space-y-6">
      {/* Header */}
      <div className="flex items-start gap-3">
        <button
          onClick={() => navigate('/products')}
          className="p-2 rounded-lg text-gray-500 hover:bg-gray-100 hover:text-gray-700 transition-colors mt-0.5 flex-shrink-0"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div className="flex-1 min-w-0">
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <h2 className="text-2xl font-bold text-gray-900 truncate">{product.name}</h2>
            <StageBadge stage={product.stage} />
            <RiskBadge risk={product.risk_level} />
          </div>
          <p className="text-sm text-gray-500">
            {product.category}{product.therapeutic_area ? ` · ${product.therapeutic_area}` : ''}
          </p>
        </div>
        <div className="flex items-center gap-2 flex-shrink-0">
          <button
            onClick={() => setIsEditing((p) => !p)}
            className="btn-secondary flex items-center gap-2 text-sm"
          >
            <Pencil className="w-4 h-4" />
            <span className="hidden sm:inline">{isEditing ? 'Cancel' : 'Edit'}</span>
          </button>
          <button
            onClick={() => setShowDeleteConfirm(true)}
            className="btn-danger flex items-center gap-2 text-sm"
          >
            <Trash2 className="w-4 h-4" />
            <span className="hidden sm:inline">Delete</span>
          </button>
        </div>
      </div>

      {/* Notifications */}
      {saveSuccess && (
        <div className="flex items-center gap-2 bg-emerald-50 border border-emerald-200 text-emerald-800 px-4 py-3 rounded-lg text-sm">
          <CheckCircle2 className="w-4 h-4" />
          Product updated successfully!
        </div>
      )}
      {error && (
        <div className="flex items-center gap-2 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
          <button onClick={() => setError(null)} className="ml-auto text-red-500">✕</button>
        </div>
      )}

      {/* Delete confirm modal */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl p-6 max-w-md w-full shadow-xl">
            <h3 className="text-lg font-bold text-gray-900 mb-2">Delete Product</h3>
            <p className="text-gray-600 text-sm mb-6">
              Are you sure you want to delete <strong>{product.name}</strong>? This action cannot be undone.
            </p>
            <div className="flex gap-3 justify-end">
              <button onClick={() => setShowDeleteConfirm(false)} className="btn-secondary">Cancel</button>
              <button onClick={handleDelete} disabled={isDeleting} className="btn-danger flex items-center gap-2">
                {isDeleting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Trash2 className="w-4 h-4" />}
                {isDeleting ? 'Deleting...' : 'Delete'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Edit mode */}
      {isEditing ? (
        <ProductForm
          initialData={product}
          onSubmit={handleUpdate}
          onCancel={() => setIsEditing(false)}
          isLoading={isSaving}
        />
      ) : (
        <>
          {/* Tabs */}
          <div className="border-b border-gray-200">
            <nav className="flex gap-1 overflow-x-auto">
              {TABS.map(({ id: tabId, label, icon: Icon }) => (
                <button
                  key={tabId}
                  onClick={() => setActiveTab(tabId)}
                  className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors whitespace-nowrap ${
                    activeTab === tabId
                      ? 'border-indigo-600 text-indigo-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {label}
                </button>
              ))}
            </nav>
          </div>

          {/* Tab Content */}
          {activeTab === 'overview' && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Main details */}
              <div className="lg:col-span-2 space-y-4">
                <div className="card">
                  <h3 className="font-semibold text-gray-900 mb-4">Product Information</h3>
                  <dl className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <FieldRow label="Category" value={product.category} />
                    <FieldRow label="Stage" value={product.stage} />
                    <FieldRow label="Therapeutic Area" value={product.therapeutic_area} />
                    <FieldRow label="Target Population" value={product.target_population} />
                    <FieldRow label="Regulatory Pathway" value={product.regulatory_pathway} />
                    <FieldRow label="Regulatory Status" value={product.regulatory_status} />
                    <FieldRow label="Risk Level" value={product.risk_level} />
                    <FieldRow label="Priority" value={product.priority ? `${product.priority}/5` : null} />
                  </dl>
                  {product.description && (
                    <div className="mt-4 pt-4 border-t border-gray-100">
                      <dt className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">Description</dt>
                      <dd className="text-sm text-gray-800 leading-relaxed">{product.description}</dd>
                    </div>
                  )}
                </div>

                {product.notes && (
                  <div className="card">
                    <h3 className="font-semibold text-gray-900 mb-2">Notes</h3>
                    <p className="text-sm text-gray-700 leading-relaxed whitespace-pre-wrap">{product.notes}</p>
                  </div>
                )}
              </div>

              {/* Sidebar */}
              <div className="space-y-4">
                <div className="card">
                  <h3 className="font-semibold text-gray-900 mb-4">Team & Resources</h3>
                  <dl className="space-y-3">
                    <FieldRow label="Lead Researcher" value={product.lead_researcher} />
                    <FieldRow label="Team Size" value={product.team_size != null ? `${product.team_size} members` : null} />
                    <FieldRow label="Budget" value={product.budget != null ? `$${product.budget}M` : null} />
                    <FieldRow label="Market Size" value={product.market_size != null ? `$${product.market_size}M` : null} />
                  </dl>
                </div>

                <div className="card">
                  <h3 className="font-semibold text-gray-900 mb-3">Quick Analysis</h3>
                  <div className="space-y-2">
                    {AGENT_TYPES.map(({ type, label, icon: Icon }) => (
                      <button
                        key={type}
                        onClick={() => { setActiveTab('analysis'); setActiveAgent(type) }}
                        className="w-full flex items-center gap-2 px-3 py-2 text-sm text-indigo-600 hover:bg-indigo-50 rounded-lg transition-colors font-medium"
                      >
                        <Icon className="w-4 h-4" />
                        {label} Analysis
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'workflows' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold text-gray-900">Workflows</h3>
                <button
                  onClick={() => setShowWorkflowForm(true)}
                  className="btn-primary text-sm flex items-center gap-2"
                >
                  <GitBranch className="w-4 h-4" />
                  Add Workflow
                </button>
              </div>

              {showWorkflowForm && (
                <div className="card border-indigo-200">
                  <h4 className="font-semibold text-gray-900 mb-4">New Workflow</h4>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="sm:col-span-2">
                      <label className="label">Title</label>
                      <input
                        className="input"
                        value={workflowForm.title}
                        onChange={(e) => setWorkflowForm((p) => ({ ...p, title: e.target.value }))}
                        placeholder="e.g. FDA Pre-submission Meeting"
                      />
                    </div>
                    <div className="sm:col-span-2">
                      <label className="label">Description</label>
                      <textarea
                        className="input resize-none"
                        rows={2}
                        value={workflowForm.description}
                        onChange={(e) => setWorkflowForm((p) => ({ ...p, description: e.target.value }))}
                        placeholder="Brief description..."
                      />
                    </div>
                    <div>
                      <label className="label">Priority</label>
                      <select
                        className="input"
                        value={workflowForm.priority}
                        onChange={(e) => setWorkflowForm((p) => ({ ...p, priority: e.target.value }))}
                      >
                        <option value="low">Low</option>
                        <option value="medium">Medium</option>
                        <option value="high">High</option>
                        <option value="critical">Critical</option>
                      </select>
                    </div>
                    <div>
                      <label className="label">Due Date</label>
                      <input
                        type="date"
                        className="input"
                        value={workflowForm.due_date}
                        onChange={(e) => setWorkflowForm((p) => ({ ...p, due_date: e.target.value }))}
                      />
                    </div>
                  </div>
                  <div className="flex gap-2 mt-4">
                    <button onClick={handleAddWorkflow} className="btn-primary text-sm flex items-center gap-2">
                      <Save className="w-4 h-4" />
                      Save Workflow
                    </button>
                    <button onClick={() => setShowWorkflowForm(false)} className="btn-secondary text-sm">Cancel</button>
                  </div>
                </div>
              )}

              {workflows.length === 0 ? (
                <div className="text-center py-12 text-gray-400">
                  <GitBranch className="w-8 h-8 mx-auto mb-2 text-gray-300" />
                  <p className="text-sm">No workflows yet for this product.</p>
                </div>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {workflows.map((wf) => (
                    <WorkflowCard key={wf.id} workflow={wf} />
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === 'analysis' && (
            <div className="space-y-4">
              {/* Agent selector */}
              <div className="flex flex-wrap gap-2">
                {AGENT_TYPES.map(({ type, label, icon: Icon }) => (
                  <button
                    key={type}
                    onClick={() => setActiveAgent(type)}
                    className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                      activeAgent === type
                        ? 'bg-indigo-600 text-white'
                        : 'bg-white text-gray-600 border border-gray-300 hover:bg-gray-50'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    {label}
                  </button>
                ))}
              </div>

              {/* Chat window */}
              <div className="h-[600px]">
                <AgentChatWindow
                  key={activeAgent}
                  agentType={activeAgent}
                  agentName={activeAgentConfig?.label + ' Agent'}
                  agentDescription={activeAgentConfig?.description}
                  agentIcon={activeAgentConfig?.icon}
                  selectedProduct={product}
                />
              </div>
            </div>
          )}

          {activeTab === 'documents' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold text-gray-900">Documents</h3>
                <button
                  onClick={() => navigate('/documents')}
                  className="btn-secondary text-sm"
                >
                  Manage Documents
                </button>
              </div>
              {documents.length === 0 ? (
                <div className="text-center py-12 text-gray-400">
                  <FileText className="w-8 h-8 mx-auto mb-2 text-gray-300" />
                  <p className="text-sm">No documents linked to this product yet.</p>
                  <button onClick={() => navigate('/documents')} className="mt-2 text-indigo-600 text-sm hover:underline">
                    Go to Documents
                  </button>
                </div>
              ) : (
                <div className="space-y-2">
                  {documents.map((doc) => (
                    <div key={doc.id} className="flex items-center gap-3 p-4 bg-white border border-gray-200 rounded-lg hover:shadow-sm transition-shadow">
                      <FileText className="w-5 h-5 text-indigo-400 flex-shrink-0" />
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-gray-900 truncate">{doc.title}</p>
                        <p className="text-xs text-gray-500">{doc.doc_type} · {doc.created_at ? new Date(doc.created_at).toLocaleDateString() : ''}</p>
                      </div>
                      <span className={`badge ${doc.status === 'approved' ? 'bg-emerald-100 text-emerald-800' : doc.status === 'review' ? 'bg-amber-100 text-amber-800' : 'bg-gray-100 text-gray-700'}`}>
                        {doc.status || 'Draft'}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  )
}
