import { useState } from 'react'
import { useTransactions, useUpdateCategory } from '../hooks/useData'

const CATEGORIES = ['Food', 'Transport', 'Rent', 'Utilities', 'Shopping', 'Subscriptions', 'Health', 'Income', 'Entertainment', 'Other']

const CAT_COLORS: Record<string, string> = {
  Food: 'bg-green-100 text-green-800',
  Transport: 'bg-yellow-100 text-yellow-800',
  Rent: 'bg-blue-100 text-blue-800',
  Subscriptions: 'bg-purple-100 text-purple-800',
  Shopping: 'bg-red-100 text-red-800',
  Health: 'bg-orange-100 text-orange-800',
  Income: 'bg-emerald-100 text-emerald-800',
  Utilities: 'bg-gray-100 text-gray-700',
  Entertainment: 'bg-pink-100 text-pink-800',
  Other: 'bg-gray-100 text-gray-600',
}

export default function Transactions() {
  const [category, setCategory] = useState('')
  const [anomalyOnly, setAnomalyOnly] = useState(false)
  const [editingId, setEditingId] = useState<string | null>(null)

  const { data, isLoading } = useTransactions({
    category: category || undefined,
    anomaly: anomalyOnly || undefined,
  })
  const updateCategory = useUpdateCategory()

  return (
    <div className="p-6">
      {/* Filters */}
      <div className="flex gap-3 mb-5">
        <select value={category} onChange={e => setCategory(e.target.value)}
          className="border border-gray-200 rounded-lg px-3 py-1.5 text-sm bg-white">
          <option value="">All categories</option>
          {CATEGORIES.map(c => <option key={c}>{c}</option>)}
        </select>
        <label className="flex items-center gap-2 text-sm text-gray-600 cursor-pointer">
          <input type="checkbox" checked={anomalyOnly} onChange={e => setAnomalyOnly(e.target.checked)}
            className="rounded" />
          Anomalies only
        </label>
        <span className="text-sm text-gray-400 ml-auto self-center">{data?.total ?? 0} transactions</span>
      </div>

      <div className="bg-white rounded-xl border border-gray-100 overflow-hidden">
        {isLoading ? (
          <div className="p-8 text-center text-gray-400">Loading transactions...</div>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-xs text-gray-400 uppercase border-b bg-gray-50">
                <th className="text-left px-4 py-3">Date</th>
                <th className="text-left px-4 py-3">Description</th>
                <th className="text-left px-4 py-3">Category</th>
                <th className="text-right px-4 py-3">Amount</th>
                <th className="text-center px-4 py-3">Flag</th>
              </tr>
            </thead>
            <tbody>
              {data?.items.map(txn => (
                <tr key={txn.id} className={`border-b last:border-0 hover:bg-gray-50 ${txn.is_anomaly ? 'bg-red-50' : ''}`}>
                  <td className="px-4 py-3 text-gray-500">{txn.date}</td>
                  <td className="px-4 py-3 font-medium">{txn.description}</td>
                  <td className="px-4 py-3">
                    {editingId === txn.id ? (
                      <select
                        defaultValue={txn.category ?? ''}
                        autoFocus
                        className="border border-blue-400 rounded px-2 py-1 text-xs"
                        onChange={async e => {
                          await updateCategory.mutateAsync({ id: txn.id, category: e.target.value })
                          setEditingId(null)
                        }}
                        onBlur={() => setEditingId(null)}
                      >
                        {CATEGORIES.map(c => <option key={c}>{c}</option>)}
                      </select>
                    ) : (
                      <span
                        onClick={() => setEditingId(txn.id)}
                        className={`text-xs font-medium px-2 py-1 rounded-full cursor-pointer ${CAT_COLORS[txn.category ?? 'Other'] ?? 'bg-gray-100 text-gray-600'}`}
                        title="Click to edit"
                      >
                        {txn.category ?? 'Uncategorised'}
                        {txn.category_source === 'ml' && <span className="ml-1 opacity-50">· AI</span>}
                      </span>
                    )}
                  </td>
                  <td className={`px-4 py-3 text-right font-medium ${txn.amount > 0 ? 'text-green-700' : ''}`}>
                    {txn.amount > 0 ? '+' : ''}${Math.abs(txn.amount).toFixed(2)}
                  </td>
                  <td className="px-4 py-3 text-center">
                    {txn.is_anomaly ? (
                      <span className="text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded-full">⚠ anomaly</span>
                    ) : (
                      <span className="text-gray-300">—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
