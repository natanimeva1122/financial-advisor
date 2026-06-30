import { useState } from 'react'
import { useBudgets, useCreateBudget, useDeleteBudget } from '../hooks/useData'

const CATEGORIES = ['Food', 'Transport', 'Rent', 'Utilities', 'Shopping', 'Subscriptions', 'Health', 'Entertainment']

export default function Budgets() {
  const { data: budgets, isLoading } = useBudgets()
  const createBudget = useCreateBudget()
  const deleteBudget = useDeleteBudget()
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ category: 'Food', monthly_limit: 500 })

  const today = new Date()
  const currentMonth = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}`

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault()
    await createBudget.mutateAsync({ ...form, month: currentMonth })
    setShowForm(false)
  }

  return (
    <div className="p-6 max-w-2xl">
      <div className="flex items-center justify-between mb-5">
        <div>
          <h2 className="text-base font-medium">Monthly budgets</h2>
          <p className="text-sm text-gray-500">{currentMonth}</p>
        </div>
        <button onClick={() => setShowForm(!showForm)}
          className="bg-blue-600 text-white text-sm px-4 py-2 rounded-lg hover:bg-blue-700">
          + Add budget
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} className="bg-white rounded-xl p-5 border border-blue-100 mb-5 space-y-4">
          <h3 className="text-sm font-medium">New budget</h3>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs text-gray-500 block mb-1">Category</label>
              <select value={form.category} onChange={e => setForm(p => ({ ...p, category: e.target.value }))}
                className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm">
                {CATEGORIES.map(c => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-gray-500 block mb-1">Monthly limit ($)</label>
              <input type="number" value={form.monthly_limit}
                onChange={e => setForm(p => ({ ...p, monthly_limit: Number(e.target.value) }))}
                className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm" min={1} />
            </div>
          </div>
          <div className="flex gap-2">
            <button type="submit" className="bg-blue-600 text-white text-sm px-4 py-2 rounded-lg hover:bg-blue-700">
              Save budget
            </button>
            <button type="button" onClick={() => setShowForm(false)}
              className="text-sm px-4 py-2 rounded-lg border border-gray-200 hover:bg-gray-50">
              Cancel
            </button>
          </div>
        </form>
      )}

      {isLoading && <div className="text-center text-gray-400 py-8">Loading budgets...</div>}

      {!isLoading && (!budgets || budgets.length === 0) && (
        <div className="text-center py-12 text-gray-400">
          <div className="text-4xl mb-3">🎯</div>
          <p className="text-sm">No budgets yet. Add one above to start tracking.</p>
        </div>
      )}

      <div className="space-y-3">
        {budgets?.map(b => {
          const isOver = b.percentage > 100
          const isWarning = b.percentage >= 80
          const barColor = isOver ? 'bg-red-500' : isWarning ? 'bg-yellow-400' : 'bg-blue-500'
          return (
            <div key={b.id} className="bg-white rounded-xl p-5 border border-gray-100">
              <div className="flex items-center justify-between mb-3">
                <div>
                  <span className="text-sm font-medium">{b.category}</span>
                  {isOver && <span className="ml-2 text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded-full">Over budget</span>}
                  {!isOver && isWarning && <span className="ml-2 text-xs bg-yellow-100 text-yellow-700 px-2 py-0.5 rounded-full">Almost there</span>}
                </div>
                <div className="flex items-center gap-3">
                  <span className={`text-sm font-medium ${isOver ? 'text-red-600' : 'text-gray-700'}`}>
                    ${b.spent.toFixed(0)} / ${b.monthly_limit}
                  </span>
                  <button onClick={() => deleteBudget.mutate(b.id)} className="text-gray-300 hover:text-red-500 text-xs">×</button>
                </div>
              </div>
              <div className="w-full bg-gray-100 rounded-full h-2 mb-1">
                <div className={`${barColor} h-2 rounded-full transition-all`} style={{ width: `${Math.min(b.percentage, 100)}%` }} />
              </div>
              <div className="flex justify-between text-xs text-gray-400">
                <span>{b.percentage.toFixed(0)}% used</span>
                <span>${Math.max(b.remaining, 0).toFixed(0)} remaining</span>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
