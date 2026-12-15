
import { useMemo, useState } from 'react'

function Repositories({ repositories = [] }) {
  const [search, setSearch] = useState('')
  const [language, setLanguage] = useState('All')

  const languages = useMemo(() => {
    return [
      'All',
      ...new Set(
        repositories.map(repo => repo.language).filter(Boolean)
      ),
    ]
  }, [repositories])

  const filteredRepositories = repositories.filter(repo => {
    const matchesSearch =
      repo.repo_name?.toLowerCase().includes(search.toLowerCase()) ||
      repo.full_name?.toLowerCase().includes(search.toLowerCase()) ||
      repo.description?.toLowerCase().includes(search.toLowerCase())

    const matchesLanguage =
      language === 'All' || repo.language === language

    return matchesSearch && matchesLanguage
  })

  return (
    <div className="repositories-page">

      <div className="repositories-header">
        <div>
          <p className="eyebrow">DEVELOPMENT WORKSPACE</p>
          <h1>Repositories<span className="gold">.</span></h1>
          <p className="repositories-subtitle">
            All your development projects, organized in one place.
          </p>
        </div>

        <div className="repository-total">
          <span className="total-icon">⌘</span>
          <div>
            <strong>{repositories.length}</strong>
            <small>Total repositories</small>
          </div>
        </div>
      </div>

      <div className="repository-overview">
        <div className="overview-item">
          <span className="overview-icon">⌘</span>
          <div>
            <strong>{repositories.length}</strong>
            <small>Repositories</small>
          </div>
        </div>

        <div className="overview-item">
          <span className="overview-icon">⌨</span>
          <div>
            <strong>{languages.length - 1}</strong>
            <small>Languages</small>
          </div>
        </div>

        <div className="overview-item">
          <span className="overview-icon">★</span>
          <div>
            <strong>
              {repositories.reduce(
                (total, repo) => total + (repo.stars || 0), 0
              )}
            </strong>
            <small>Total stars</small>
          </div>
        </div>

        <div className="overview-item">
          <span className="overview-icon">⑂</span>
          <div>
            <strong>
              {repositories.reduce(
                (total, repo) => total + (repo.forks || 0), 0
              )}
            </strong>
            <small>Total forks</small>
          </div>
        </div>
      </div>

      <div className="repositories-toolbar">
        <div className="repository-search">
          <span>⌕</span>
          <input
            type="text"
            placeholder="Search repositories..."
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>

        <select
          value={language}
          onChange={e => setLanguage(e.target.value)}
        >
          {languages.map(item => (
            <option key={item} value={item}>
              {item === 'All' ? 'All languages' : item}
            </option>
          ))}
        </select>
      </div>

      <div className="repositories-section-heading">
        <div>
          <h2>Your Projects</h2>
          <p>Explore your connected repositories</p>
        </div>

        <span>{filteredRepositories.length} results</span>
      </div>

      {filteredRepositories.length === 0 ? (
        <div className="repositories-empty">
          <div className="empty-icon">⌘</div>
          <h3>
            {repositories.length === 0
              ? 'No repositories yet'
              : 'No matching repositories'}
          </h3>
          <p>
            {repositories.length === 0
              ? 'Connect your GitHub repositories to see your projects here.'
              : 'Try another search term or language filter.'}
          </p>
        </div>
      ) : (
        <div className="repositories-grid">
          {filteredRepositories.map(repo => (
            <article className="repository-premium-card" key={repo.id}>

              <div className="repository-card-top">
                <div className="repository-card-icon">⌘</div>

                <span className="repository-connected">
                  <span></span> Connected
                </span>
              </div>

              <div className="repository-card-info">
                <h3>{repo.repo_name}</h3>
                <p className="repository-full-name">
                  {repo.full_name}
                </p>
                <p className="repository-description">
                  {repo.description || 'No description available for this repository.'}
                </p>
              </div>

              <div className="repository-card-bottom">
                <span className="language-badge">
                  <span className="language-dot"></span>
                  {repo.language || 'Unknown'}
                </span>

                <div className="repository-stats">
                  <span>★ {repo.stars ?? 0}</span>
                  <span>⑂ {repo.forks ?? 0}</span>
                </div>
              </div>

              <div className="repository-card-action">
                {repo.repo_url ? (
                  <a
                    href={repo.repo_url}
                    target="_blank"
                    rel="noreferrer"
                  >
                    View on GitHub <span>↗</span>
                  </a>
                ) : (
                  <span>GitHub link unavailable</span>
                )}
              </div>

            </article>
          ))}
        </div>
      )}

    </div>
  )
}

export default Repositories
