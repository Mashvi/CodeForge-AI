
import { useEffect, useState, useCallback } from 'react'
import { getRepositories, getReviews } from './api'
import Login from './Login.jsx'
import Repositories from './components/Repositories'
import AIReviews from './components/AIReviews'
import NewReview from './components/NewReview'
import './App.css'

function Dashboard() {
  const [activePage, setActivePage] = useState('Dashboard')
  const [repositories, setRepositories] = useState([])
  const [reviews, setReviews] = useState([])
  const [showNewReview, setShowNewReview] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Refresh dashboard data when needed
  const loadDashboard = useCallback(async () => {
    try {
      const [repoData, reviewData] = await Promise.all([
        getRepositories(),
        getReviews(),
      ])

      setRepositories(repoData)
      setReviews(reviewData)
      setError('')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  // Initial dashboard data loading
  useEffect(() => {
    let cancelled = false

    const fetchDashboard = async () => {
      try {
        const [repoData, reviewData] = await Promise.all([
          getRepositories(),
          getReviews(),
        ])

        if (!cancelled) {
          setRepositories(repoData)
          setReviews(reviewData)
          setError('')
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message)
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    fetchDashboard()

    return () => {
      cancelled = true
    }
  }, [])

  const averageScore = reviews.length
    ? (
        reviews.reduce((total, review) => total + (review.score || 0), 0) /
        reviews.length
      ).toFixed(1)
    : '0'

  const languages = new Set(
    repositories.map(repo => repo.language).filter(Boolean)
  ).size

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">C</div>
          <span>CodeForge<span className="gold">.AI</span></span>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="navigation">
          <button
            className={`nav-item ${activePage === 'Dashboard' ? 'active' : ''}`}
            onClick={() => {
              setActivePage('Dashboard')
              setShowNewReview(false)
            }}
          >
            ▦ Dashboard
          </button>

          <button
            className={`nav-item ${activePage === 'Repositories' ? 'active' : ''}`}
            onClick={() => {
              setActivePage('Repositories')
              setShowNewReview(false)
            }}
          >
            ⌘ Repositories
          </button>

          <button
            className={`nav-item ${activePage === 'AI Code Reviews' ? 'active' : ''}`}
            onClick={() => {
              setActivePage('AI Code Reviews')
              setShowNewReview(false)
            }}
          >
            ✧ AI Code Reviews
          </button>

          <button
            className={`nav-item ${activePage === 'Activity' ? 'active' : ''}`}
            onClick={() => {
              setActivePage('Activity')
              setShowNewReview(false)
            }}
          >
            ◷ Activity
          </button>
        </nav>

        <div className="sidebar-bottom">
          <div className="workspace-label">PREFERENCES</div>
          <a className="nav-item" href="#">⚙ Settings</a>

          <div className="profile">
            <div className="avatar">M</div>
            <div>
              <strong>Mashvitha</strong>
              <small>Developer</small>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / </span>
            <strong>
              {showNewReview ? 'New AI Review' : activePage}
            </strong>
          </div>

          <div className="topbar-right">
            <span className="status-dot"></span>
            <span>System Online</span>
            <div className="avatar small-avatar">M</div>
          </div>
        </header>

        <section className="dashboard">
          {loading ? (
            <p className="dashboard-message">
              Loading your workspace data...
            </p>
          ) : error ? (
            <p className="dashboard-error">
              Unable to load workspace data: {error}
            </p>
          ) : showNewReview ? (
            <NewReview
              repositories={repositories}
              onReviewCreated={loadDashboard}
              onCancel={() => setShowNewReview(false)}
            />
          ) : activePage === 'Repositories' ? (
            <Repositories repositories={repositories} />
          ) : activePage === 'AI Code Reviews' ? (
            <AIReviews
              reviews={reviews}
              repositories={repositories}
              onNewReview={() => setShowNewReview(true)}
            />
          ) : activePage === 'Dashboard' ? (
            <>
              <div className="welcome-section">
                <div>
                  <p className="eyebrow">DEVELOPER OVERVIEW</p>
                  <h1>Welcome back, Mashvitha <span>✦</span></h1>
                  <p className="subtitle">
                    Here's what's happening with your development workspace.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => {
                    setActivePage('AI Code Reviews')
                    setShowNewReview(true)
                  }}
                >
                  + New AI Review
                </button>
              </div>

              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-top">
                    <span>Repositories</span>
                    <span className="stat-icon">⌘</span>
                  </div>
                  <h2>{repositories.length}</h2>
                  <p>Connected repositories</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>Code Reviews</span>
                    <span className="stat-icon">✧</span>
                  </div>
                  <h2>{reviews.length}</h2>
                  <p>Total reviews generated</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>Languages</span>
                    <span className="stat-icon">⌘</span>
                  </div>
                  <h2>{languages}</h2>
                  <p>Languages across repositories</p>
                </div>

                <div className="stat-card">
                  <div className="stat-top">
                    <span>Average Score</span>
                    <span className="stat-icon">◇</span>
                  </div>
                  <h2>{averageScore}</h2>
                  <p>Average AI review score</p>
                </div>
              </div>

              <div className="content-grid">
                <section className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Recent Repositories</h3>
                      <p>Your connected development projects</p>
                    </div>
                    <span>{repositories.length} total</span>
                  </div>

                  {repositories.length === 0 ? (
                    <div className="empty-state">
                      <div className="empty-icon">⌘</div>
                      <h3>No repositories found</h3>
                      <p>Connect a repository to get started.</p>
                    </div>
                  ) : (
                    <div className="data-list">
                      {repositories.slice(0, 5).map(repo => (
                        <div className="data-item" key={repo.id}>
                          <div>
                            <strong>{repo.repo_name}</strong>
                            <small>
                              {repo.language || 'Language not specified'}
                              {' · '}
                              {repo.stars} stars
                            </small>
                          </div>
                          <a
                            href={repo.repo_url}
                            target="_blank"
                            rel="noreferrer"
                          >
                            Open ↗
                          </a>
                        </div>
                      ))}
                    </div>
                  )}
                </section>

                <section className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Recent AI Reviews</h3>
                      <p>Your latest code analysis results</p>
                    </div>
                    <span>{reviews.length} total</span>
                  </div>

                  {reviews.length === 0 ? (
                    <div className="empty-state">
                      <div className="empty-icon">✧</div>
                      <h3>No reviews to display</h3>
                      <p>Your AI code reviews will appear here.</p>
                    </div>
                  ) : (
                    <div className="data-list">
                      {reviews.slice(0, 5).map(review => (
                        <div className="data-item" key={review.id}>
                          <div>
                            <strong>{review.file_name}</strong>
                            <small>
                              {review.created_at
                                ? new Date(review.created_at).toLocaleDateString()
                                : 'Date unavailable'}
                            </small>
                          </div>
                          <span className="review-score">
                            {review.score}/100
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </section>
              </div>

              <footer className="footer">
                CodeForge.AI <span>•</span> Intelligent Code Analysis Platform
              </footer>
            </>
          ) : (
            <div className="empty-state">
              <h3>{activePage}</h3>
              <p>This section is coming soon.</p>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default function App() {
  const [authenticated, setAuthenticated] = useState(
    Boolean(localStorage.getItem('access_token'))
  )

  if (!authenticated) {
    return <Login onLogin={() => setAuthenticated(true)} />
  }

  return <Dashboard />
}
