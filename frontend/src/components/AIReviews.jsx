
import { useMemo, useState } from 'react'

function AIReviews({
  reviews = [],
  repositories = [],
  onNewReview,
}) {
  const [search, setSearch] = useState('')
  const [selectedReview, setSelectedReview] = useState(null)
  const [sortOrder, setSortOrder] = useState('newest')

  // Backend stores scores out of 10.
  // Convert them to percentages for display.
  function getDisplayScore(score) {
    return Math.min(100, Math.max(0, (Number(score) || 0) * 10))
  }

  const averageScore = reviews.length
    ? (
        reviews.reduce(
          (total, review) => total + getDisplayScore(review.score), 0
        ) / reviews.length
      ).toFixed(1)
    : '0'

  const filteredReviews = useMemo(() => {
    const result = reviews.filter(review =>
      review.file_name?.toLowerCase().includes(search.toLowerCase())
    )

    return [...result].sort((a, b) => {
      const dateA = new Date(a.created_at || 0).getTime()
      const dateB = new Date(b.created_at || 0).getTime()

      return sortOrder === 'newest'
        ? dateB - dateA
        : dateA - dateB
    })
  }, [reviews, search, sortOrder])

  function getScoreLabel(score) {
    if (score >= 80) return 'Excellent'
    if (score >= 60) return 'Good'
    if (score >= 40) return 'Needs improvement'
    return 'Needs attention'
  }

  function getScoreClass(score) {
    if (score >= 80) return 'score-excellent'
    if (score >= 60) return 'score-good'
    if (score >= 40) return 'score-warning'
    return 'score-danger'
  }

  function getRepositoryName(repositoryId) {
    const repository = repositories.find(
      repo => repo.id === repositoryId
    )

    return repository?.repo_name || 'Repository'
  }

  return (
    <div className="ai-reviews-page">

      <div className="ai-reviews-header">
        <div>
          <p className="eyebrow">INTELLIGENT CODE ANALYSIS</p>
          <h1>
            AI Code Reviews<span className="gold">.</span>
          </h1>
          <p className="ai-reviews-subtitle">
            Understand your code quality with intelligent AI-powered reviews.
          </p>
        </div>

        <div className="ai-reviews-header-actions">
          <div className="ai-powered-label">
            <span className="ai-status-dot"></span>
            AI ENGINE
          </div>

          <button
            className="new-review-header-button"
            onClick={onNewReview}
          >
            + New AI Review
          </button>
        </div>
      </div>

      <div className="review-overview-grid">

        <div className="review-overview-card">
          <div className="review-overview-top">
            <span>Total Reviews</span>
            <span className="review-overview-icon">✧</span>
          </div>
          <h2>{reviews.length}</h2>
          <p>Reviews generated</p>
        </div>

        <div className="review-overview-card">
          <div className="review-overview-top">
            <span>Average Score</span>
            <span className="review-overview-icon">◇</span>
          </div>
          <h2>{averageScore}<small>/100</small></h2>
          <p>Overall code quality</p>
        </div>

        <div className="review-overview-card">
          <div className="review-overview-top">
            <span>Files Reviewed</span>
            <span className="review-overview-icon">⌘</span>
          </div>
          <h2>
            {new Set(reviews.map(review => review.file_name)).size}
          </h2>
          <p>Unique files analyzed</p>
        </div>

        <div className="review-overview-card">
          <div className="review-overview-top">
            <span>Repositories</span>
            <span className="review-overview-icon">▤</span>
          </div>
          <h2>
            {new Set(reviews.map(review => review.repository_id)).size}
          </h2>
          <p>Repositories reviewed</p>
        </div>

      </div>

      <div className="review-history-section">

        <div className="review-history-heading">
          <div>
            <h2>Review History</h2>
            <p>Explore your previous AI code analysis results.</p>
          </div>

          <span className="review-count-badge">
            {filteredReviews.length} reviews
          </span>
        </div>

        <div className="review-toolbar">

          <div className="review-search">
            <span>⌕</span>
            <input
              type="text"
              placeholder="Search by file name..."
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
          </div>

          <select
            value={sortOrder}
            onChange={e => setSortOrder(e.target.value)}
          >
            <option value="newest">Newest first</option>
            <option value="oldest">Oldest first</option>
          </select>

        </div>

        {filteredReviews.length === 0 ? (

          <div className="reviews-empty">
            <div className="reviews-empty-icon">✧</div>

            <h3>
              {reviews.length === 0
                ? 'No AI reviews yet'
                : 'No matching reviews'}
            </h3>

            <p>
              {reviews.length === 0
                ? 'Generate your first AI code review to see your analysis here.'
                : 'Try searching with a different file name.'}
            </p>

            {reviews.length === 0 && (
              <button
                className="new-review-header-button"
                onClick={onNewReview}
              >
                + Generate Your First Review
              </button>
            )}
          </div>

        ) : (

          <div className="review-cards-grid">

            {filteredReviews.map(review => {
              const score = getDisplayScore(review.score)

              return (
                <article className="ai-review-card" key={review.id}>

                  <div className="ai-review-card-top">
                    <div className="review-file-icon">⌘</div>

                    <span className={`review-score-badge ${getScoreClass(score)}`}>
                      {getScoreLabel(score)}
                    </span>
                  </div>

                  <div className="review-card-information">
                    <h3>{review.file_name}</h3>

                    <p className="review-repository-name">
                      {getRepositoryName(review.repository_id)}
                    </p>

                    <p className="review-date">
                      {review.created_at
                        ? new Date(review.created_at).toLocaleString()
                        : 'Date unavailable'}
                    </p>
                  </div>

                  <div className="review-score-section">

                    <div className="review-score-heading">
                      <span>Code Quality Score</span>

                      <strong>
                        {score}<small>/100</small>
                      </strong>
                    </div>

                    <div className="review-score-track">
                      <div
                        className={`review-score-fill ${getScoreClass(score)}`}
                        style={{ width: `${score}%` }}
                      ></div>
                    </div>

                  </div>

                  <button
                    className="review-details-button"
                    onClick={() => setSelectedReview(review)}
                  >
                    View AI Analysis <span>→</span>
                  </button>

                </article>
              )
            })}

          </div>

        )}

      </div>

      {selectedReview && (

        <div
          className="review-modal-overlay"
          onClick={() => setSelectedReview(null)}
        >

          <div
            className="review-modal"
            onClick={e => e.stopPropagation()}
          >

            <div className="review-modal-header">
              <div>
                <p className="eyebrow">AI ANALYSIS REPORT</p>
                <h2>{selectedReview.file_name}</h2>
              </div>

              <button
                className="review-modal-close"
                onClick={() => setSelectedReview(null)}
                aria-label="Close review"
              >
                ×
              </button>
            </div>

            <div className="review-modal-score">
              <span>Code Quality Score</span>

              <strong>
                {getDisplayScore(selectedReview.score)}<small>/100</small>
              </strong>
            </div>

            <div className="review-modal-content">
              <h3>AI Review Findings</h3>

              <p>
                {selectedReview.review || 'No review details are available.'}
              </p>
            </div>

            <button
              className="review-modal-done"
              onClick={() => setSelectedReview(null)}
            >
              Close Report
            </button>

          </div>

        </div>

      )}

    </div>
  )
}

export default AIReviews
