import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Eye, Pencil, Bot, Users, DollarSign, Target } from 'lucide-react'
import RiskBadge from './RiskBadge.jsx'
import StageBadge from './StageBadge.jsx'

export default function ProductCard({ product, onAnalyze }) {
  const navigate = useNavigate()

  return (
    <div className="card hover:shadow-md transition-shadow flex flex-col gap-4">
      {/* Header */}
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0 flex-1">
          <h3
            className="font-semibold text-gray-900 truncate cursor-pointer hover:text-indigo-600 transition-colors"
            onClick={() => navigate(`/products/${product.id}`)}
          >
            {product.name}
          </h3>
          {product.category && (
            <p className="text-xs text-gray-500 mt-0.5">{product.category}</p>
          )}
        </div>
        <div className="flex flex-col gap-1 items-end flex-shrink-0">
          <StageBadge stage={product.stage} />
          <RiskBadge risk={product.risk_level} />
        </div>
      </div>

      {/* Description */}
      {product.description && (
        <p className="text-sm text-gray-600 line-clamp-2">{product.description}</p>
      )}

      {/* Meta grid */}
      <div className="grid grid-cols-2 gap-2 text-xs text-gray-500">
        {product.therapeutic_area && (
          <div className="flex items-center gap-1.5">
            <Target className="w-3.5 h-3.5 text-gray-400 flex-shrink-0" />
            <span className="truncate">{product.therapeutic_area}</span>
          </div>
        )}
        {product.team_size != null && (
          <div className="flex items-center gap-1.5">
            <Users className="w-3.5 h-3.5 text-gray-400 flex-shrink-0" />
            <span>{product.team_size} members</span>
          </div>
        )}
        {product.budget != null && (
          <div className="flex items-center gap-1.5">
            <DollarSign className="w-3.5 h-3.5 text-gray-400 flex-shrink-0" />
            <span>${product.budget}M</span>
          </div>
        )}
        {product.lead_researcher && (
          <div className="flex items-center gap-1.5 col-span-2">
            <span className="text-gray-400">Lead:</span>
            <span className="truncate">{product.lead_researcher}</span>
          </div>
        )}
      </div>

      {/* Priority bar */}
      {product.priority != null && (
        <div className="flex items-center gap-2">
          <span className="text-xs text-gray-400">Priority</span>
          <div className="flex gap-0.5">
            {[1, 2, 3, 4, 5].map((p) => (
              <div
                key={p}
                className={`w-4 h-1.5 rounded-full ${
                  p <= product.priority
                    ? product.priority >= 4 ? 'bg-red-400' : product.priority >= 3 ? 'bg-amber-400' : 'bg-indigo-400'
                    : 'bg-gray-200'
                }`}
              />
            ))}
          </div>
          <span className="text-xs text-gray-400">{product.priority}/5</span>
        </div>
      )}

      {/* Actions */}
      <div className="flex gap-2 pt-2 border-t border-gray-100">
        <button
          onClick={() => navigate(`/products/${product.id}`)}
          className="flex-1 flex items-center justify-center gap-1.5 text-xs text-indigo-600 hover:text-indigo-700 font-medium py-1.5 rounded-lg hover:bg-indigo-50 transition-colors"
        >
          <Eye className="w-3.5 h-3.5" />
          View
        </button>
        <button
          onClick={() => navigate(`/products/${product.id}?tab=edit`)}
          className="flex-1 flex items-center justify-center gap-1.5 text-xs text-gray-600 hover:text-gray-700 font-medium py-1.5 rounded-lg hover:bg-gray-50 transition-colors"
        >
          <Pencil className="w-3.5 h-3.5" />
          Edit
        </button>
        <button
          onClick={() => onAnalyze ? onAnalyze(product) : navigate(`/products/${product.id}?tab=analysis`)}
          className="flex-1 flex items-center justify-center gap-1.5 text-xs text-teal-600 hover:text-teal-700 font-medium py-1.5 rounded-lg hover:bg-teal-50 transition-colors"
        >
          <Bot className="w-3.5 h-3.5" />
          Analyze
        </button>
      </div>
    </div>
  )
}
