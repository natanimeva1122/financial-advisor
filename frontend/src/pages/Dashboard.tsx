import { PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { useSummary, useCategoryBreakdown, useMonthlyTrend, useTopMerchants } from '../hooks/useData'

const COLORS = ['#2a78d6', '#1baf7a', '#4a3aa7', '#eda100', '#e34948', '#eb6834', '#888780']

export default function Dashboard() {
  const { data: summary } = useSummary()
  const { data: categories } = useCategoryBreakdown()
  const { data: trend } = useMonthlyTrend()
  const { data: merchants } = useTopMerchants()

  return (
    <div className="p-6 space-y-6">
      {/* Metric cards */}
      <div className="grid grid-cols-4 gap-4">
        {[
          { label: 'Total spent this month', value: `$${(summary?.total_expenses ?? 0).toLocaleString()}`, delta: '↑ 12% vs last month', color: 'text-red-600' },
          { label: 'Total income', value: `$${(summary?.total_income ?? 0).toLocaleString()}`, delta: 'This month', color: 'text-green-700' },
          { label: 'Anomalies flagged', value: String(summary?.anomaly_count ?? 0), delta: 'Review now', color: 'text-red-700' },
          { label: 'Net this month', value: `$${(summary?.net ?? 0).toLocaleString()}`, delta: 'Income minus expenses', color: (summary?.net ?? 0) >= 0 ? 'text-green-700' : 'text-red-700' },
        ].map((card) => (
          <div key={card.label} className="bg-white rounded-xl p-4 border border-gray-100">
            <p className="text-xs text-gray-500 mb-1">{card.label}</p>
            <p className={`text-2xl font-medium ${card.color}`}>{card.value}</p>
            <p className="text-xs text-gray-400 mt-1">{card.delta}</p>
          </div>
        ))}
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-2 gap-4">
        {/* Donut chart */}
        <div className="bg-white rounded-xl p-5 border border-gray-100">
          <h2 className="text-sm font-medium mb-4">Spending by category</h2>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie data={categories ?? []} dataKey="total" nameKey="category" cx="50%" cy="50%" innerRadius={55} outerRadius={85}>
                {(categories ?? []).map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip formatter={(v: number) => `$${v.toFixed(2)}`} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Line chart */}
        <div className="bg-white rounded-xl p-5 border border-gray-100">
          <h2 className="text-sm font-medium mb-4">Monthly trend</h2>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={trend ?? []}>
              <XAxis dataKey="month" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
              <Tooltip formatter={(v: number) => `$${v.toLocaleString()}`} />
              <Line type="monotone" dataKey="expenses" stroke="#2a78d6" strokeWidth={2} dot={{ r: 3 }} name="Expenses" />
              <Line type="monotone" dataKey="income" stroke="#1baf7a" strokeWidth={2} strokeDasharray="4 4" dot={{ r: 3 }} name="Income" />
              <Legend />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Top merchants */}
      <div className="bg-white rounded-xl p-5 border border-gray-100">
        <h2 className="text-sm font-medium mb-4">Top merchants this month</h2>
        <table className="w-full text-sm">
          <thead>
            <tr className="text-xs text-gray-400 uppercase border-b">
              <th className="text-left pb-2">Merchant</th>
              <th className="text-left pb-2">Transactions</th>
              <th className="text-right pb-2">Total</th>
            </tr>
          </thead>
          <tbody>
            {(merchants ?? []).map((m: any) => (
              <tr key={m.merchant} className="border-b last:border-0 hover:bg-gray-50">
                <td className="py-2 font-medium">{m.merchant}</td>
                <td className="py-2 text-gray-500">{m.count}</td>
                <td className="py-2 text-right font-medium">${m.total.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
