import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { api } from '../api/client'

export default function Upload() {
  const [job, setJob] = useState<any>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

  const pollJob = (jobId: string) => {
    const interval = setInterval(async () => {
      const { data } = await api.get(`/upload/status/${jobId}`)
      setJob(data)
      if (data.status === 'complete' || data.status === 'error') {
        clearInterval(interval)
        setUploading(false)
      }
    }, 1500)
  }

  const onDrop = useCallback(async (files: File[]) => {
    const file = files[0]
    if (!file) return
    setError('')
    setUploading(true)
    setJob(null)

    const form = new FormData()
    form.append('file', file)
    const endpoint = file.name.endsWith('.pdf') ? '/upload/pdf' : '/upload/csv'

    try {
      const { data } = await api.post(endpoint, form)
      setJob(data)
      pollJob(data.job_id)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Upload failed')
      setUploading(false)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/csv': ['.csv'], 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    disabled: uploading,
  })

  const pct = job?.total ? Math.round((job.processed / job.total) * 100) : 0

  return (
    <div className="p-6 max-w-2xl">
      <div {...getRootProps()} className={`border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-all
        ${isDragActive ? 'border-blue-400 bg-blue-50' : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'}
        ${uploading ? 'opacity-60 cursor-not-allowed' : ''}`}>
        <input {...getInputProps()} />
        <div className="text-5xl mb-4">📂</div>
        <h2 className="text-lg font-medium mb-2">
          {isDragActive ? 'Drop your statement here' : 'Upload bank statement'}
        </h2>
        <p className="text-sm text-gray-500 mb-4">
          CSV or PDF from any bank · Drag & drop or click to browse
        </p>
        <div className="flex gap-3 justify-center">
          <span className="text-xs bg-green-100 text-green-700 px-3 py-1 rounded-full">CSV supported</span>
          <span className="text-xs bg-red-100 text-red-700 px-3 py-1 rounded-full">PDF supported</span>
        </div>
      </div>

      {error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-100 rounded-xl text-sm text-red-700">
          {error}
        </div>
      )}

      {job && (
        <div className="mt-6 bg-white rounded-xl p-5 border border-gray-100">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-medium">
              {job.status === 'complete' ? '✅ Processing complete' :
               job.status === 'error' ? '❌ Processing failed' :
               '⚙️ Processing...'}
            </h3>
            <span className="text-xs text-gray-400">{job.rows_found} rows found</span>
          </div>
          {job.status === 'processing' && (
            <>
              <div className="w-full bg-gray-100 rounded-full h-2 mb-2">
                <div className="bg-blue-600 h-2 rounded-full transition-all" style={{ width: `${pct}%` }} />
              </div>
              <p className="text-xs text-gray-500">
                {job.processed ?? 0} / {job.total ?? job.rows_found} transactions processed ({pct}%)
              </p>
            </>
          )}
          {job.status === 'complete' && (
            <p className="text-sm text-gray-600">
              All {job.rows_found} transactions categorised and indexed. Head to <a href="/transactions" className="text-blue-600 hover:underline">Transactions</a> to review them.
            </p>
          )}
        </div>
      )}

      {/* How it works */}
      <div className="mt-6 bg-white rounded-xl p-5 border border-gray-100">
        <h3 className="text-sm font-medium mb-4">What happens when you upload</h3>
        <div className="space-y-3">
          {[
            { icon: '📋', step: '1. Parse', desc: 'Column names are normalised across all bank formats (CSV or PDF)' },
            { icon: '🤖', step: '2. Categorise', desc: 'TF-IDF + Logistic Regression labels every transaction (Food, Rent, etc.)' },
            { icon: '🔍', step: '3. Anomaly scan', desc: 'Isolation Forest flags unusual charges, duplicates, large amounts' },
            { icon: '💬', step: '4. Index for AI', desc: 'Transactions are stored so the AI chat can answer questions about them' },
          ].map(s => (
            <div key={s.step} className="flex gap-3 items-start">
              <span className="text-xl">{s.icon}</span>
              <div>
                <span className="text-sm font-medium">{s.step}</span>
                <p className="text-xs text-gray-500">{s.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
