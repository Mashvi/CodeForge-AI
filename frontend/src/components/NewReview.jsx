
import { useState } from 'react'
import { createCodeReview } from '../api'

function NewReview({ repositories = [], onReviewCreated, onCancel }) {
  const [repositoryId, setRepositoryId] = useState('')
  const [fileName, setFileName] = useState('')
  const [code, setCode] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setSuccess(false)

    if (!repositoryId) {
      setError('Please select a repository.')
      return
    }

    if (!fileName.trim() || !code.trim()) {
      setError('Please enter a file name and source code.')
      return
    }

    try {
      setLoading(true)

      await createCodeReview(
        Number(repositoryId),
        fileName.trim(),
        code
      )

      setSuccess(true)
      setFileName('')
      setCode('')
      setRepositoryId('')

      if (onReviewCreated) {
        await onReviewCreated()
      }
    } catch (err) {
      setError(err.message || 'Unable to generate AI review.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="new-review-page">
      <div className="new-review-header">
        <div>
          <p className="eyebrow">INTELLIGENT CODE ANALYSIS</p>
          <h1>New AI Review<span className="gold">.</span></h1>
          <p className="new-review-subtitle">
            Submit your source code and let AI analyze its quality.
          </p>
        </div>

        <button
          className="new-review-back"
          type="button"
          onClick={onCancel}
        >
          ← Back to Reviews
        </button>
      </div>

      <form className="new-review-form" onSubmit={handleSubmit}>
        <div className="new-review-form-heading">
          <div>
            <h2>Code Analysis</h2>
            <p>Configure your review and submit your code.</p>
          </div>
          <span className="new-review-ai-badge">✧ AI POWERED</span>
        </div>

        <div className="new-review-field">
          <label htmlFor="review-repository">Select Repository</label>
          <select
            id="review-repository"
            value={repositoryId}
            onChange={e => setRepositoryId(e.target.value)}
            required
          >
            <option value="">Choose a connected repository</option>
            {repositories.map(repo => (
              <option key={repo.id} value={repo.id}>
                {repo.full_name || repo.repo_name}
              </option>
            ))}
          </select>
          {repositories.length === 0 && (
            <small>No connected repositories found.</small>
          )}
        </div>

        <div className="new-review-field">
          <label htmlFor="review-filename">File Name</label>
          <input
            id="review-filename"
            type="text"
            placeholder="Example: app.py"
            value={fileName}
            onChange={e => setFileName(e.target.value)}
            required
          />
        </div>

        <div className="new-review-field">
          <div className="code-editor-heading">
            <label htmlFor="review-code">Source Code</label>
            <span>PASTE YOUR CODE BELOW</span>
          </div>
          <textarea
            id="review-code"
            className="new-review-code-editor"
            placeholder="// Paste your source code here..."
            value={code}
            onChange={e => setCode(e.target.value)}
            required
            spellCheck="false"
          />
          <small>
            Your code will be sent to the AI review engine for analysis.
          </small>
        </div>

        {error && (
          <div className="new-review-error">
            {error}
          </div>
        )}

        {success && (
          <div className="new-review-success">
            ✓ AI review generated and saved successfully!
          </div>
        )}

        <div className="new-review-actions">
          <button
            type="button"
            className="new-review-cancel"
            onClick={onCancel}
          >
            Cancel
          </button>

          <button
            type="submit"
            className="new-review-submit"
            disabled={loading || repositories.length === 0}
          >
            {loading ? 'Analyzing Code...' : '✧ Generate AI Review'}
          </button>
        </div>
      </form>
    </div>
  )
}

export default NewReview
