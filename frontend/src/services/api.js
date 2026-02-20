const BASE_URL = '/api'

async function request(path, options = {}) {
  const url = `${BASE_URL}${path}`
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  })
  if (!response.ok) {
    const errorText = await response.text()
    let errorMessage
    try {
      const errorJson = JSON.parse(errorText)
      errorMessage = errorJson.detail || errorJson.message || `HTTP ${response.status}`
    } catch {
      errorMessage = errorText || `HTTP ${response.status}`
    }
    throw new Error(errorMessage)
  }
  const contentType = response.headers.get('content-type')
  if (contentType && contentType.includes('application/json')) {
    return response.json()
  }
  return response
}

function buildQueryString(params) {
  if (!params) return ''
  const filtered = Object.entries(params).filter(
    ([, v]) => v !== undefined && v !== null && v !== ''
  )
  if (filtered.length === 0) return ''
  return '?' + new URLSearchParams(filtered).toString()
}

// Products
export async function getProducts(filters = {}) {
  return request(`/products${buildQueryString(filters)}`)
}

export async function getProduct(id) {
  return request(`/products/${id}`)
}

export async function createProduct(data) {
  return request('/products', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function updateProduct(id, data) {
  return request(`/products/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  })
}

export async function deleteProduct(id) {
  return request(`/products/${id}`, { method: 'DELETE' })
}

export async function getProductStats() {
  return request('/products/stats/summary')
}

// Workflows
export async function getWorkflows(filters = {}) {
  return request(`/workflows${buildQueryString(filters)}`)
}

export async function createWorkflow(data) {
  return request('/workflows', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function updateWorkflow(id, data) {
  return request(`/workflows/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  })
}

export async function deleteWorkflow(id) {
  return request(`/workflows/${id}`, { method: 'DELETE' })
}

// Documents
export async function getDocuments(filters = {}) {
  return request(`/documents${buildQueryString(filters)}`)
}

export async function createDocument(data) {
  return request('/documents', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

// Analytics
export async function getAnalyticsOverview() {
  return request('/analytics/overview')
}

export async function getAnalyticsPipeline() {
  return request('/analytics/pipeline')
}

// Agents - returns raw response for streaming
export async function analyzeWithAgent(agentType, query, context = '', productId = null) {
  const body = { query, context, product_id: productId }
  const response = await fetch(`${BASE_URL}/agents/${agentType}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!response.ok) {
    const text = await response.text()
    let msg
    try {
      msg = JSON.parse(text).detail || `HTTP ${response.status}`
    } catch {
      msg = text || `HTTP ${response.status}`
    }
    throw new Error(msg)
  }
  return response
}

export async function saveConversation(data) {
  return request('/agents/conversations', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function getConversations() {
  return request('/agents/conversations')
}
