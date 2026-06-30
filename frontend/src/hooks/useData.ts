import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import type { Transaction, Budget, AnalyticsSummary, CategorySpend, MonthlyTrend, ChatMessage } from '../types'

// ── Transactions ──────────────────────────────────────────────────────────────

export function useTransactions(params?: { month?: string; category?: string; anomaly?: boolean }) {
  return useQuery({
    queryKey: ['transactions', params],
    queryFn: () => api.get('/transactions/', { params }).then((r) => r.data as { total: number; items: Transaction[] }),
  })
}

export function useUpdateCategory() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ id, category }: { id: string; category: string }) =>
      api.put(`/transactions/${id}`, { category }).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['transactions'] }),
  })
}

// ── Analytics ─────────────────────────────────────────────────────────────────

export function useSummary(month?: string) {
  return useQuery({
    queryKey: ['analytics', 'summary', month],
    queryFn: () => api.get('/analytics/summary', { params: { month } }).then((r) => r.data as AnalyticsSummary),
  })
}

export function useCategoryBreakdown(month?: string) {
  return useQuery({
    queryKey: ['analytics', 'by-category', month],
    queryFn: () => api.get('/analytics/by-category', { params: { month } }).then((r) => r.data as CategorySpend[]),
  })
}

export function useMonthlyTrend(months = 6) {
  return useQuery({
    queryKey: ['analytics', 'trend', months],
    queryFn: () => api.get('/analytics/monthly-trend', { params: { months } }).then((r) => r.data as MonthlyTrend[]),
  })
}

export function useTopMerchants(month?: string) {
  return useQuery({
    queryKey: ['analytics', 'merchants', month],
    queryFn: () => api.get('/analytics/top-merchants', { params: { month } }).then((r) => r.data),
  })
}

// ── Budgets ───────────────────────────────────────────────────────────────────

export function useBudgets() {
  return useQuery({
    queryKey: ['budgets'],
    queryFn: () => api.get('/budgets/').then((r) => r.data as Budget[]),
  })
}

export function useCreateBudget() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (data: { category: string; monthly_limit: number; month: string }) =>
      api.post('/budgets/', data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['budgets'] }),
  })
}

export function useDeleteBudget() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api.delete(`/budgets/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['budgets'] }),
  })
}

// ── Chat ──────────────────────────────────────────────────────────────────────

export function useChatHistory() {
  return useQuery({
    queryKey: ['chat', 'history'],
    queryFn: () => api.get('/chat/history').then((r) => r.data as ChatMessage[]),
  })
}

export function useSendMessage() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (content: string) =>
      api.post('/chat/message', { content }).then((r) => r.data as ChatMessage),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['chat', 'history'] }),
  })
}
