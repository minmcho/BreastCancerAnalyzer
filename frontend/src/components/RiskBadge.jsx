import React from 'react'

const riskConfig = {
  critical: { label: 'Critical', className: 'bg-red-100 text-red-800' },
  high: { label: 'High', className: 'bg-orange-100 text-orange-800' },
  medium: { label: 'Medium', className: 'bg-yellow-100 text-yellow-800' },
  low: { label: 'Low', className: 'bg-green-100 text-green-800' },
}

export default function RiskBadge({ risk }) {
  const key = (risk || '').toLowerCase()
  const config = riskConfig[key] || { label: risk || 'Unknown', className: 'bg-gray-100 text-gray-800' }

  return (
    <span className={`badge ${config.className}`}>
      {config.label}
    </span>
  )
}
