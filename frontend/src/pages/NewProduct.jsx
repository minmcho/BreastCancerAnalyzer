import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft, CheckCircle2 } from 'lucide-react'
import ProductForm from '../components/ProductForm.jsx'
import { createProduct } from '../services/api.js'

export default function NewProduct() {
  const navigate = useNavigate()
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(false)

  const handleSubmit = async (data) => {
    setIsLoading(true)
    setError(null)
    try {
      const created = await createProduct(data)
      setSuccess(true)
      setTimeout(() => {
        navigate(`/products/${created.id}`)
      }, 1000)
    } catch (err) {
      setError(err.message || 'Failed to create product')
      setIsLoading(false)
    }
  }

  return (
    <div className="p-4 sm:p-6 max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <button
          onClick={() => navigate('/products')}
          className="p-2 rounded-lg text-gray-500 hover:bg-gray-100 hover:text-gray-700 transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div>
          <h2 className="text-2xl font-bold text-gray-900">New Product</h2>
          <p className="text-sm text-gray-500 mt-0.5">Add a new healthcare product to the pipeline</p>
        </div>
      </div>

      {/* Success Banner */}
      {success && (
        <div className="flex items-center gap-2 bg-emerald-50 border border-emerald-200 text-emerald-800 px-4 py-3 rounded-lg text-sm">
          <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
          Product created successfully! Redirecting...
        </div>
      )}

      {/* Error Banner */}
      {error && (
        <div className="flex items-center gap-2 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          <span>Error: {error}</span>
          <button onClick={() => setError(null)} className="ml-auto text-red-500 hover:text-red-700">✕</button>
        </div>
      )}

      <ProductForm
        onSubmit={handleSubmit}
        onCancel={() => navigate('/products')}
        isLoading={isLoading}
      />
    </div>
  )
}
