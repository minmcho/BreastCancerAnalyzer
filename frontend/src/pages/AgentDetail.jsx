import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  ArrowLeft, ShieldCheck, FlaskConical, TrendingUp, Shield,
  Lightbulb, Package, ChevronDown
} from 'lucide-react'
import AgentChatWindow from '../components/AgentChatWindow.jsx'
import { getProducts } from '../services/api.js'

const AGENT_CONFIG = {
  regulatory: {
    name: 'Regulatory Compliance Agent',
    description: 'Expert FDA, EMA, and CE marking compliance guidance for medical devices and pharmaceuticals.',
    icon: ShieldCheck,
    color: 'indigo',
    capabilities: [
      'FDA 510(k), PMA, De Novo pathway analysis',
      'EMA Marketing Authorization guidance',
      'CE Marking (MDR/IVDR) requirements',
      'ISO 13485 & 14971 risk management',
      'Clinical Evidence requirements',
      'Post-market surveillance frameworks',
    ],
    quickPrompts: [
      'What regulatory pathway is best for my Class II medical device?',
      'What documentation is needed for FDA 510(k)?',
      'Outline CE marking requirements for diagnostic software',
      'Compare FDA and EMA submission timelines',
      'What are the key elements of a PMA application?',
    ],
  },
  clinical: {
    name: 'Clinical Analysis Agent',
    description: 'Comprehensive clinical trial design, safety endpoint selection, and efficacy assessment support.',
    icon: FlaskConical,
    color: 'teal',
    capabilities: [
      'Phase I/II/III trial design and protocol',
      'Sample size and statistical power analysis',
      'Primary and secondary endpoint selection',
      'Adverse event monitoring frameworks',
      'Data and safety monitoring board (DSMB) guidance',
      'Regulatory submission clinical data packages',
    ],
    quickPrompts: [
      'Design a Phase II clinical trial for hypertension',
      'What safety endpoints are required for oncology trials?',
      'How do I size my patient population for adequate power?',
      'What are FDA requirements for pediatric clinical trials?',
      'Explain adaptive trial design for rare diseases',
    ],
  },
  market: {
    name: 'Market Research Agent',
    description: 'Market sizing, competitive intelligence, and commercial strategy for biomedical products.',
    icon: TrendingUp,
    color: 'emerald',
    capabilities: [
      'Total & Serviceable Addressable Market (TAM/SAM)',
      'Competitive landscape mapping',
      'Pricing strategy and reimbursement analysis',
      'Key Opinion Leader (KOL) landscape',
      'Market entry and launch planning',
      'Payer and coverage landscape assessment',
    ],
    quickPrompts: [
      'Analyze the diabetic monitoring device market',
      'Who are the top competitors in cardiovascular stents?',
      'Estimate market size for CRISPR gene editing therapeutics',
      'What is the reimbursement landscape for AI diagnostics?',
      'Outline go-to-market strategy for a Class III device',
    ],
  },
  risk: {
    name: 'Risk Assessment Agent',
    description: 'Systematic risk identification, scoring, and mitigation planning across the product lifecycle.',
    icon: Shield,
    color: 'amber',
    capabilities: [
      'Multi-dimensional risk scoring (ISO 14971)',
      'Failure Mode & Effects Analysis (FMEA)',
      'Regulatory risk assessment and timeline risk',
      'Clinical safety hazard identification',
      'Commercial and market access risks',
      'Risk mitigation and contingency planning',
    ],
    quickPrompts: [
      'Assess risks for a novel gene therapy',
      'Create a risk mitigation plan for Class III device',
      'What are the highest risks in regulatory approval for AI diagnostics?',
      'Perform FMEA for a cardiac monitoring device',
      'What clinical risks should I monitor in a Phase II trial?',
    ],
  },
}

const colorClasses = {
  indigo: { bg: 'bg-indigo-50', text: 'text-indigo-700', icon: 'bg-indigo-100 text-indigo-600', badge: 'bg-indigo-100 text-indigo-800', border: 'border-indigo-200' },
  teal: { bg: 'bg-teal-50', text: 'text-teal-700', icon: 'bg-teal-100 text-teal-600', badge: 'bg-teal-100 text-teal-800', border: 'border-teal-200' },
  emerald: { bg: 'bg-emerald-50', text: 'text-emerald-700', icon: 'bg-emerald-100 text-emerald-600', badge: 'bg-emerald-100 text-emerald-800', border: 'border-emerald-200' },
  amber: { bg: 'bg-amber-50', text: 'text-amber-700', icon: 'bg-amber-100 text-amber-600', badge: 'bg-amber-100 text-amber-800', border: 'border-amber-200' },
}

export default function AgentDetail() {
  const { type } = useParams()
  const navigate = useNavigate()
  const [products, setProducts] = useState([])
  const [selectedProduct, setSelectedProduct] = useState(null)
  const [chatKey, setChatKey] = useState(0)

  const agent = AGENT_CONFIG[type] || AGENT_CONFIG.regulatory
  const colors = colorClasses[agent.color] || colorClasses.indigo
  const AgentIcon = agent.icon

  useEffect(() => {
    getProducts()
      .then((data) => {
        const list = Array.isArray(data) ? data : (data?.items || data?.products || [])
        setProducts(list)
      })
      .catch(() => setProducts([]))
  }, [])

  const handleProductChange = (e) => {
    const productId = e.target.value
    if (!productId) {
      setSelectedProduct(null)
    } else {
      const found = products.find((p) => String(p.id) === productId)
      setSelectedProduct(found || null)
    }
    setChatKey((k) => k + 1)
  }

  return (
    <div className="flex flex-col h-full">
      {/* Page header */}
      <div className="flex-shrink-0 bg-white border-b border-gray-200 px-4 py-4 sm:px-6">
        <div className="flex items-start gap-3">
          <button
            onClick={() => navigate('/agents')}
            className="p-2 rounded-lg text-gray-500 hover:bg-gray-100 transition-colors mt-0.5 flex-shrink-0"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div className="flex-1 min-w-0">
            <div className="flex flex-wrap items-center gap-3">
              <div className={`w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 ${colors.icon}`}>
                <AgentIcon className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-gray-900">{agent.name}</h2>
                <p className="text-sm text-gray-500">{agent.description}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 overflow-hidden flex flex-col lg:flex-row gap-0">
        {/* Chat area */}
        <div className="flex-1 overflow-hidden flex flex-col p-4 sm:p-6 min-h-0">
          {/* Product selector */}
          <div className={`flex-shrink-0 mb-4 flex items-center gap-3 p-3 rounded-lg border ${colors.border} ${colors.bg}`}>
            <Package className={`w-4 h-4 flex-shrink-0 ${colors.text}`} />
            <span className={`text-sm font-medium ${colors.text} flex-shrink-0`}>Context:</span>
            <select
              className="flex-1 input text-sm"
              onChange={handleProductChange}
              value={selectedProduct?.id || ''}
            >
              <option value="">No product context (general query)</option>
              {products.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} — {p.stage}
                </option>
              ))}
            </select>
          </div>

          {/* Chat window */}
          <div className="flex-1 min-h-0">
            <AgentChatWindow
              key={`${type}-${chatKey}`}
              agentType={type}
              agentName={agent.name}
              agentDescription={agent.description}
              agentIcon={AgentIcon}
              selectedProduct={selectedProduct}
            />
          </div>
        </div>

        {/* Right panel */}
        <div className="lg:w-72 flex-shrink-0 border-t lg:border-t-0 lg:border-l border-gray-200 bg-white overflow-y-auto">
          <div className="p-4 space-y-5">
            {/* Quick Prompts */}
            <div>
              <div className="flex items-center gap-2 mb-3">
                <Lightbulb className="w-4 h-4 text-amber-500" />
                <h3 className="text-sm font-semibold text-gray-900">Sample Questions</h3>
              </div>
              <div className="space-y-2">
                {agent.quickPrompts.map((prompt, i) => (
                  <button
                    key={i}
                    onClick={() => {
                      // Inject prompt into chat by setting it in a hidden input
                      // We'll use a custom event approach
                      const event = new CustomEvent('quickPrompt', { detail: prompt })
                      window.dispatchEvent(event)
                    }}
                    className={`w-full text-left text-xs px-3 py-2.5 rounded-lg border ${colors.border} ${colors.bg} ${colors.text} hover:shadow-sm transition-all leading-relaxed`}
                  >
                    "{prompt}"
                  </button>
                ))}
              </div>
            </div>

            {/* Capabilities */}
            <div>
              <h3 className="text-sm font-semibold text-gray-900 mb-3">Capabilities</h3>
              <ul className="space-y-2">
                {agent.capabilities.map((cap, i) => (
                  <li key={i} className="flex items-start gap-2 text-xs text-gray-600">
                    <div className={`w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0 ${colors.badge.replace('bg-', 'bg-').split(' ')[0]}`}
                      style={{ backgroundColor: agent.color === 'indigo' ? '#4F46E5' : agent.color === 'teal' ? '#0D9488' : agent.color === 'emerald' ? '#10b981' : '#f59e0b' }}
                    />
                    {cap}
                  </li>
                ))}
              </ul>
            </div>

            {/* Other agents */}
            <div>
              <h3 className="text-sm font-semibold text-gray-900 mb-3">Other Agents</h3>
              <div className="space-y-1">
                {Object.entries(AGENT_CONFIG)
                  .filter(([t]) => t !== type)
                  .map(([t, cfg]) => {
                    const OtherIcon = cfg.icon
                    const otherColors = colorClasses[cfg.color]
                    return (
                      <button
                        key={t}
                        onClick={() => navigate(`/agents/${t}`)}
                        className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg hover:bg-gray-50 transition-colors text-left"
                      >
                        <div className={`w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0 ${otherColors.icon}`}>
                          <OtherIcon className="w-3.5 h-3.5" />
                        </div>
                        <span className="text-xs text-gray-700 font-medium leading-snug">{cfg.name}</span>
                      </button>
                    )
                  })}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
