import React from 'react'

const stageConfig = {
  research: { label: 'Research', className: 'bg-purple-100 text-purple-800' },
  preclinical: { label: 'Preclinical', className: 'bg-blue-100 text-blue-800' },
  'clinical trial': { label: 'Clinical Trial', className: 'bg-indigo-100 text-indigo-800' },
  clinical_trial: { label: 'Clinical Trial', className: 'bg-indigo-100 text-indigo-800' },
  'regulatory review': { label: 'Regulatory Review', className: 'bg-amber-100 text-amber-800' },
  regulatory_review: { label: 'Regulatory Review', className: 'bg-amber-100 text-amber-800' },
  approved: { label: 'Approved', className: 'bg-emerald-100 text-emerald-800' },
  market: { label: 'Market', className: 'bg-teal-100 text-teal-800' },
  'on market': { label: 'On Market', className: 'bg-teal-100 text-teal-800' },
  on_market: { label: 'On Market', className: 'bg-teal-100 text-teal-800' },
}

export default function StageBadge({ stage }) {
  const key = (stage || '').toLowerCase().replace(/_/g, ' ')
  const config = stageConfig[key] || stageConfig[(stage || '').toLowerCase()] || {
    label: stage || 'Unknown',
    className: 'bg-gray-100 text-gray-800',
  }

  return (
    <span className={`badge ${config.className}`}>
      {config.label}
    </span>
  )
}
