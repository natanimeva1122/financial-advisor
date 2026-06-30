export interface User {
  id: string
  email: string
  full_name: string | null
  created_at: string
}

export interface Transaction {
  id: string
  date: string
  description: string
  amount: number
  currency: string
  category: string | null
  category_source: 'ml' | 'user' | 'default'
  is_anomaly: boolean
  anomaly_score: number | null
}

export interface Budget {
  id: string
  category: string
  monthly_limit: number
  month: string
  spent: number
  remaining: number
  percentage: number
}

export interface AnalyticsSummary {
  month: string
  total_income: number
  total_expenses: number
  net: number
  transaction_count: number
  anomaly_count: number
}

export interface CategorySpend {
  category: string
  total: number
}

export interface MonthlyTrend {
  month: string
  expenses: number
  income: number
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  created_at?: string
}

export interface UploadJob {
  job_id: string
  rows_found: number
  status: 'queued' | 'processing' | 'complete' | 'error'
  processed?: number
  total?: number
}
