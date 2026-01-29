import { useState } from 'react'

interface PDFUploadProps {
  onUploadSuccess: (sessionId: string) => void
}

const PDFUpload = ({ onUploadSuccess }: PDFUploadProps) => {
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files?.[0]) setFile(e.target.files[0])
  }

  const handleUpload = async () => {
    if (!file) return
    setLoading(true)

    try {
      const formData = new FormData()
      formData.append('file', file)

      // ✅ Generate session ID before upload
      const sessionId = Math.random().toString(36).substring(2) + Date.now().toString(36)

      const res = await fetch(`http://127.0.0.1:8000/upload/pdf?session_id=${sessionId}`, {
        method: 'POST',
        body: formData,
      })

      if (!res.ok) {
        throw new Error(`Server error: ${res.status}`)
      }

      const data = await res.json()
      console.log('Upload response:', data)

      // Use backend session_id if returned, else fallback
      onUploadSuccess(data.session_id || sessionId)
    } catch (err) {
      console.error(err)
      alert('Upload failed. Please ensure your backend (port 8000) is running.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <h2 className="card-title">Upload Your PDF Lab Report</h2>
      <input type="file" accept="application/pdf" onChange={handleFileChange} />
      <button
        className="btn btn-primary"
        onClick={handleUpload}
        disabled={!file || loading}
      >
        {loading ? 'Uploading...' : 'Upload'}
      </button>
    </div>
  )
}

export default PDFUpload
