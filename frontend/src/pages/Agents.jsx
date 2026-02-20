import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  ShieldCheck, FlaskConical, TrendingUp, Shield,
  ArrowRight, MessageSquare, Clock, Loader2
} from 'lucide-react'
import { getConversations } from '../services/api.js'

const AGENTS = [
  {
    type: 'regulatory',
    name: 'Regulatory Compliance Agent',
    tagline: 'FDA · EMA · CE Mark Expert',
    description: 'Expert guidance on regulatory pathways, submission requirements, and compliance frameworks for medical devices and pharmaceuticals worldwide.',
    icon: ShieldCheck,
    color: 'indigo',
    capabilities: [
      'FDA 510(k), PMA, and De Novo pathway guidance',
      'EMA and European CE marking requirements',
      'Regulatory submission document templates',
      'Compliance gap analysis and audit readiness',
      'Post-market surveillance requirements',
    ],
  },
  {
    type: 'clinical',
    name: 'Clinical Analysis Agent',
    tagline: 'Trial Design · Safety · Efficacy',
    description: 'Advanced clinical trial design, patient population sizing, safety endpoint selection, and statistical analysis guidance for healthcare products.',
    icon: FlaskConical,
    color: 'teal',
    capabilities: [
      'Phase I, II, III trial design recommendations',
      'Primary and secondary endpoint selection',
      'Sample size and statistical power calculations',
      'Safety monitoring and adverse event reporting',
      'Biomarker and surrogate endpoint strategies',
    ],
  },
  {
    type: 'market',
    name: 'Market Research Agent',
    tagline: 'Market Sizing · Competition · Trends',
    description: 'Comprehensive market analysis, competitive landscape mapping, addressable market sizing, and pricing strategy guidance for biomedical products.',
    icon: TrendingUp,
    color: 'emerald',
    capabilities: [
      'Total addressable market (TAM) estimation',
      'Competitive landscape and positioning analysis',
      'Pricing strategy and reimbursement landscape',
      'Key opinion leader (KOL) identification',
      'Market entry and launch strategy development',
    ],
  },
  {
    type: 'risk',
    name: 'Risk Assessment Agent',
    tagline: 'Risk Scoring · Mitigation · Safety',
    description: 'Systematic risk identification, scoring, and mitigation planning for clinical, regulatory, technical, and commercial risks across the product lifecycle.',
    icon: Shield,
    color: 'amber',
    capabilities: [
      'Multi-dimensional risk scoring and prioritization',
      'Failure mode and effects analysis (FMEA)',
      'Regulatory risk assessment and contingency planning',
      'Clinical safety risk identification',
      'Risk mitigation strategy development',
    ],
  },
]

const colorMap = {
  indigo: {
    bg: 'bg-indigo-50',
    text: 'text-indigo-700',
    icon: 'bg-indigo-100 text-indigo-600',
    badge: 'bg-indigo-100 text-indigo-700',
    btn: 'bg-indigo-600 hover:bg-indigo-700',
    border: 'border-indigo-200',
  },
  teal: {
    bg: 'bg-teal-50',
    text: 'text-teal-700',
    icon: 'bg-teal-100 text-teal-600',
    badge: 'bg-teal-100 text-teal-700',
    btn: 'bg-teal-600 hover:bg-teal-700',
    border: 'border-teal-200',
  },
  emerald: {
    bg: 'bg-emerald-50',
    text: 'text-emerald-700',
    icon: 'bg-emerald-100 text-emerald-600',
    badge: 'bg-emerald-100 text-emerald-700',
    btn: 'bg-emerald-600 hover:bg-emerald-700',
    border: 'border-emerald-200',
  },
  amber: {
    bg: 'bg-amber-50',
    text: 'text-amber-700',
    icon: 'bg-amber-100 text-amber-600',
    badge: 'bg-amber-100 text-amber-700',
    btn: 'bg-amber-500 hover:bg-amber-600',
    border: 'border-amber-200',
  },
}

export default function Agents() {
  const navigate = useNavigate()
  const [conversations, setConversations] = useState([])
  const [loadingConvs, setLoadingConvs] = useState(true)

  useEffect(() => {
    getConversations()
      .then((data) => {
        const list = Array.isArray(data) ? data : (data?.items || data?.conversations || [])
        setConversations(list)
      })
      .catch(() => setConversations([]))
      .finally(() => setLoadingConvs(false))
  }, [])

  return (
    <div className="p-4 sm:p-6 space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-gray-900">AI Agents</h2>
        <p className="text-sm text-gray-500 mt-1">
          Specialized AI agents powered by Claude for healthcare product intelligence
        </p>
      </div>

      {/* Agent Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {AGENTS.map((agent) => {
          const colors = colorMap[agent.color]
          const Icon = agent.icon
          return (
            <div key={agent.type} className={`card border ${colors.border} flex flex-col gap-4 hover:shadow-md transition-shadow`}>
              {/* Card header */}
              <div className="flex items-start gap-4">
                <div className={`w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0 ${colors.icon}`}>
                  <Icon className="w-6 h-6" />
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="font-bold text-gray-900 leading-snug">{agent.name}</h3>
                  <span className={`inline-flex items-center mt-1 px-2 py-0.5 rounded-full text-xs font-medium ${colors.badge}`}>
                    {agent.tagline}
                  </span>
                </div>
              </div>

              <p className="text-sm text-gray-600 leading-relaxed">{agent.description}</p>

              {/* Capabilities */}
              <div className={`${colors.bg} rounded-lg p-3`}>
                <p className="text-xs font-semibold text-gray-600 mb-2 uppercase tracking-wide">Capabilities</p>
                <ul className="space-y-1.5">
                  {agent.capabilities.map((cap, i) => (
                    <li key={i} className="flex items-start gap-2 text-xs text-gray-700">
                      <div className={`w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0 ${colors.icon.split(' ')[1]}`} />
                      {cap}
                    </li>
                  ))}
                </ul>
              </div>

              {/* Launch button */}
              <button
                onClick={() => navigate(`/agents/${agent.type}`)}
                className={`w-full flex items-center justify-center gap-2 text-white text-sm font-semibold py-2.5 rounded-lg transition-colors ${colors.btn}`}
              >
                Launch {agent.name.split(' ')[0]} Agent
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          )
        })}
      </div>

      {/* Recent Conversations */}
      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <MessageSquare className="w-5 h-5 text-gray-400" />
          <h3 className="font-semibold text-gray-900">Recent Conversations</h3>
        </div>

        {loadingConvs ? (
          <div className="flex items-center justify-center py-8">
            <Loader2 className="w-5 h-5 text-indigo-600 animate-spin" />
          </div>
        ) : conversations.length === 0 ? (
          <div className="text-center py-10 text-gray-400">
            <MessageSquare className="w-8 h-8 mx-auto mb-2 text-gray-300" />
            <p className="text-sm">No conversations yet. Launch an agent to get started.</p>
          </div>
        ) : (
          <div className="space-y-2">
            {conversations.slice(0, 10).map((conv, idx) => {
              const agent = AGENTS.find((a) => a.type === conv.agent_type) || AGENTS[0]
              const Icon = agent.icon
              return (
                <div
                  key={conv.id || idx}
                  className="flex items-center gap-3 p-3 rounded-lg hover:bg-gray-50 cursor-pointer transition-colors"
                  onClick={() => navigate(`/agents/${conv.agent_type || agent.type}`)}
                >
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${colorMap[agent.color]?.icon}`}>
                    <Icon className="w-4 h-4" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">{conv.title || conv.query || 'Conversation'}</p>
                    <p className="text-xs text-gray-500">{agent.name.split(' ')[0]} Agent</p>
                  </div>
                  <div className="flex items-center gap-1 text-xs text-gray-400 flex-shrink-0">
                    <Clock className="w-3.5 h-3.5" />
                    {conv.created_at ? new Date(conv.created_at).toLocaleDateString() : 'Recent'}
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </div>
    </div>
  )
}
