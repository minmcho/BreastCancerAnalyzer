import React from 'react'
import { Calendar, User, CheckCircle2 } from 'lucide-react'

const statusConfig = {
  pending: { label: 'Pending', className: 'bg-gray-100 text-gray-700' },
  in_progress: { label: 'In Progress', className: 'bg-blue-100 text-blue-700' },
  review: { label: 'Review', className: 'bg-amber-100 text-amber-700' },
  completed: { label: 'Completed', className: 'bg-emerald-100 text-emerald-700' },
  blocked: { label: 'Blocked', className: 'bg-red-100 text-red-700' },
}

const priorityConfig = {
  low: 'text-gray-500',
  medium: 'text-amber-600',
  high: 'text-red-600',
  critical: 'text-red-700 font-semibold',
}

export default function WorkflowCard({ workflow }) {
  const statusKey = (workflow.status || '').toLowerCase().replace(' ', '_')
  const statusCfg = statusConfig[statusKey] || { label: workflow.status, className: 'bg-gray-100 text-gray-700' }
  const priorityCls = priorityConfig[(workflow.priority || '').toLowerCase()] || 'text-gray-500'
  const progress = workflow.completion_percentage ?? workflow.progress ?? 0
  const dueDate = workflow.due_date ? new Date(workflow.due_date).toLocaleDateString() : null

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4 shadow-sm hover:shadow-md transition-shadow">
      {/* Header */}
      <div className="flex items-start justify-between gap-2 mb-3">
        <h4 className="text-sm font-semibold text-gray-900 leading-snug">{workflow.title || workflow.name}</h4>
        <span className={`badge flex-shrink-0 ${statusCfg.className}`}>{statusCfg.label}</span>
      </div>

      {workflow.description && (
        <p className="text-xs text-gray-500 mb-3 line-clamp-2">{workflow.description}</p>
      )}

      {/* Meta */}
      <div className="flex flex-col gap-1.5 mb-3">
        {workflow.priority && (
          <div className="flex items-center gap-1.5 text-xs">
            <span className="text-gray-400">Priority:</span>
            <span className={`capitalize ${priorityCls}`}>{workflow.priority}</span>
          </div>
        )}
        {dueDate && (
          <div className="flex items-center gap-1.5 text-xs text-gray-500">
            <Calendar className="w-3.5 h-3.5 text-gray-400" />
            <span>Due {dueDate}</span>
          </div>
        )}
        {workflow.assigned_to && (
          <div className="flex items-center gap-1.5 text-xs text-gray-500">
            <User className="w-3.5 h-3.5 text-gray-400" />
            <span className="truncate">{workflow.assigned_to}</span>
          </div>
        )}
      </div>

      {/* Progress bar */}
      <div className="space-y-1">
        <div className="flex items-center justify-between text-xs text-gray-500">
          <div className="flex items-center gap-1">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Progress</span>
          </div>
          <span className="font-medium">{Math.round(progress)}%</span>
        </div>
        <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden">
          <div
            className={`h-full rounded-full transition-all ${
              progress >= 100 ? 'bg-emerald-500' : progress >= 60 ? 'bg-indigo-500' : progress >= 30 ? 'bg-amber-500' : 'bg-gray-400'
            }`}
            style={{ width: `${Math.min(100, progress)}%` }}
          />
        </div>
      </div>
    </div>
  )
}
