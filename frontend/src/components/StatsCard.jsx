import React from 'react'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'

export default function StatsCard({ icon: Icon, label, value, change, changeLabel, color = 'indigo' }) {
  const colorMap = {
    indigo: 'bg-indigo-50 text-indigo-600',
    teal: 'bg-teal-50 text-teal-600',
    emerald: 'bg-emerald-50 text-emerald-600',
    amber: 'bg-amber-50 text-amber-600',
    red: 'bg-red-50 text-red-600',
    purple: 'bg-purple-50 text-purple-600',
  }

  const getTrendIcon = () => {
    if (change === undefined || change === null) return null
    if (change > 0) return <TrendingUp className="w-3.5 h-3.5" />
    if (change < 0) return <TrendingDown className="w-3.5 h-3.5" />
    return <Minus className="w-3.5 h-3.5" />
  }

  const getTrendColor = () => {
    if (change === undefined || change === null) return 'text-gray-500'
    if (change > 0) return 'text-emerald-600'
    if (change < 0) return 'text-red-500'
    return 'text-gray-500'
  }

  return (
    <div className="card">
      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-500 truncate">{label}</p>
          <p className="mt-2 text-3xl font-bold text-gray-900">{value}</p>
          {(change !== undefined && change !== null) && (
            <div className={`flex items-center gap-1 mt-2 text-xs font-medium ${getTrendColor()}`}>
              {getTrendIcon()}
              <span>{change > 0 ? '+' : ''}{change}{typeof change === 'number' ? '%' : ''}</span>
              {changeLabel && <span className="text-gray-400 font-normal ml-1">{changeLabel}</span>}
            </div>
          )}
        </div>
        {Icon && (
          <div className={`w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0 ${colorMap[color] || colorMap.indigo}`}>
            <Icon className="w-6 h-6" />
          </div>
        )}
      </div>
    </div>
  )
}
