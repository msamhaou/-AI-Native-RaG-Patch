import { useEffect, useState } from 'react'
import {
  Braces,
  Check,
  ChevronRight,
  CircleAlert,
  Code2,
  Cpu,
  Database,
  Files,
  Moon,
  RefreshCw,
  Sun,
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import './App.css'
import { Badge } from './components/ui/badge'
import { Button } from './components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from './components/ui/card'
import { Progress } from './components/ui/progress'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from './components/ui/table'

type ApiStatus = {
  indexed_chunks: number
  embedding_model: string
  vector_database: string
  target_dir_host: string
  collection: string
}

type IndexedChunk = {
  content: string
  start_line: number
  end_line: number
}

type IndexedFile = {
  file: string
  chunks: IndexedChunk[]
}

type DashboardData = {
  status: ApiStatus
  files: IndexedFile[]
}

type Theme = 'light' | 'dark'

const THEME_STORAGE_KEY = 'index-studio-theme'

async function fetchJson<T>(path: string, signal: AbortSignal): Promise<T> {
  const response = await fetch(`/api/${path}`, { signal })
  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`
    if (response.headers.get('content-type')?.includes('application/json')) {
      const body = (await response.json()) as { detail?: unknown }
      if (typeof body.detail === 'string') {
        detail = body.detail
      }
    }
    throw new Error(detail)
  }
  return (await response.json()) as T
}

function makeCodeMarkdown(content: string): string {
  const longestFence = Math.max(
    0,
    ...Array.from(content.matchAll(/`+/g), ([fence]) => fence.length),
  )
  const fence = '`'.repeat(Math.max(3, longestFence + 1))
  return `${fence}python\n${content}\n${fence}`
}

function App() {
  const [theme, setTheme] = useState<Theme>(() =>
    localStorage.getItem(THEME_STORAGE_KEY) === 'dark' ? 'dark' : 'light',
  )
  const [data, setData] = useState<DashboardData | null>(null)
  const [selectedFile, setSelectedFile] = useState<string | null>(null)
  const [selectedChunkIndex, setSelectedChunkIndex] = useState(0)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    localStorage.setItem(THEME_STORAGE_KEY, theme)
  }, [theme])

  useEffect(() => {
    const controller = new AbortController()

    async function loadDashboard() {
      setIsLoading(true)
      setError(null)
      try {
        const [statusResult, filesResult] = await Promise.allSettled([
          fetchJson<ApiStatus>('status', controller.signal),
          fetchJson<{ files: IndexedFile[] }>('files', controller.signal),
        ])
        if (statusResult.status === 'rejected') {
          throw statusResult.reason
        }
        const status = statusResult.value
        if (filesResult.status === 'rejected') {
          setData({ status, files: [] })
          setSelectedFile(null)
          setSelectedChunkIndex(0)
          throw filesResult.reason
        }
        const files = filesResult.value.files
        setData({ status, files })
        setSelectedFile((current) =>
          current && files.some((file) => file.file === current)
            ? current
            : (files[0]?.file ?? null),
        )
        setSelectedChunkIndex(0)
      } catch (loadError) {
        if (!controller.signal.aborted) {
          setError(
            loadError instanceof Error
              ? loadError.message
              : 'Unable to load index data.',
          )
        }
      } finally {
        if (!controller.signal.aborted) {
          setIsLoading(false)
        }
      }
    }

    void loadDashboard()
    return () => controller.abort()
  }, [refreshKey])

  const currentFile =
    data?.files.find((file) => file.file === selectedFile) ?? null
  const currentChunk = currentFile?.chunks[selectedChunkIndex] ?? null
  const actualChunkCount =
    data?.files.reduce((total, file) => total + file.chunks.length, 0) ?? 0
  const totalChunks = data?.status.indexed_chunks ?? 0

  function selectFile(fileName: string) {
    setSelectedFile(fileName)
    setSelectedChunkIndex(0)
  }

  return (
    <main className="app-shell" data-theme={theme}>
      <header className="topbar">
        <a className="brand" href="/" aria-label="Index Studio home">
          <span className="brand-mark">
            <Braces size={21} strokeWidth={2.2} />
          </span>
          <span className="brand-name">Index Studio</span>
        </a>
        <div className="topbar-right">
          <Badge variant="outline" className="environment-badge">
            <span className="status-dot" />
            Local index
          </Badge>
          <Button
            variant="outline"
            size="sm"
            className="theme-toggle"
            aria-pressed={theme === 'dark'}
            aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
            title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
            onClick={() =>
              setTheme((current) => (current === 'dark' ? 'light' : 'dark'))
            }
          >
            {theme === 'dark' ? <Moon size={15} /> : <Sun size={15} />}
            <span>{theme === 'dark' ? 'Dark' : 'Light'}</span>
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setRefreshKey((key) => key + 1)}
            disabled={isLoading}
          >
            <RefreshCw size={15} className={isLoading ? 'spin' : ''} />
            Refresh
          </Button>
        </div>
      </header>

      <div className="page-content">
        <section className="page-heading">
          <div>
            <p className="eyebrow">CODEBASE OVERVIEW</p>
            <h1>Embedding index</h1>
            <p className="page-subtitle">
              Explore indexed files, chunk distribution, and source segments.
            </p>
          </div>
          <div className="index-location">
            <Database size={16} />
            <span>{data?.status.vector_database ?? 'Connecting to vector database'}</span>
          </div>
        </section>

        {error && (
          <div className="error-banner" role="alert">
            <CircleAlert size={18} />
            <div>
              <strong>Could not load index data</strong>
              <p>{error}</p>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setRefreshKey((key) => key + 1)}
            >
              Try again
            </Button>
          </div>
        )}

        <section className="metrics-grid" aria-label="Index metrics">
          <Card className="metric-card">
            <CardHeader>
              <div className="metric-icon blue">
                <Code2 size={19} />
              </div>
              <CardDescription>Total chunks</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="metric-value">
                {isLoading ? '—' : totalChunks.toLocaleString()}
              </div>
              <p className="metric-note">
                {error
                  ? 'File list unavailable'
                  : data
                    ? `${data.files.length} files indexed`
                    : 'Across the codebase'}
              </p>
            </CardContent>
          </Card>

          <Card className="metric-card">
            <CardHeader>
              <div className="metric-icon violet">
                <Cpu size={19} />
              </div>
              <CardDescription>Embedding model</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="model-name">
                {isLoading ? '—' : (data?.status.embedding_model ?? 'Unavailable')}
              </div>
              <p className="metric-note">Vector representation</p>
            </CardContent>
          </Card>

          <Card className="metric-card">
            <CardHeader>
              <div className="metric-icon green">
                <Files size={19} />
              </div>
              <CardDescription>Indexed files</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="metric-value">
                {isLoading || error
                  ? '—'
                  : (data?.files.length.toLocaleString() ?? '0')}
              </div>
              <p className="metric-note">
                {data?.status.target_dir_host
                  ? `Source · ${data.status.target_dir_host}`
                  : 'Files with indexed chunks'}
              </p>
            </CardContent>
          </Card>
        </section>

        {data && !error && totalChunks !== actualChunkCount && (
          <div className="consistency-note" role="status">
            <CircleAlert size={15} />
            File chunk totals ({actualChunkCount}) do not match the index total (
            {totalChunks}).
          </div>
        )}

        <section className="workspace-grid">
          <Card className="files-card">
            <CardHeader className="section-card-header">
              <div>
                <CardTitle>Files</CardTitle>
                <CardDescription>
                  Chunk distribution across indexed source files
                </CardDescription>
              </div>
              <Badge variant="secondary">
                {error ? 'Unavailable' : `${data?.files.length ?? 0} files`}
              </Badge>
            </CardHeader>
            <CardContent className="table-content">
              {data?.files.length ? (
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>File</TableHead>
                      <TableHead className="count-column">Chunks</TableHead>
                      <TableHead className="share-column">Share of index</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {data.files.map((file) => {
                      const share =
                        totalChunks > 0
                          ? Math.min((file.chunks.length / totalChunks) * 100, 100)
                          : 0
                      const isSelected = file.file === selectedFile
                      return (
                        <TableRow
                          key={file.file}
                          className={isSelected ? 'selected-row' : ''}
                        >
                          <TableCell>
                            <button
                              className="file-select"
                              type="button"
                              aria-pressed={isSelected}
                              onClick={() => selectFile(file.file)}
                            >
                              <span className="file-type-icon">
                                <Code2 size={16} />
                              </span>
                              <span className="file-name" title={file.file}>
                                {file.file}
                              </span>
                              {isSelected && <ChevronRight size={15} />}
                            </button>
                          </TableCell>
                          <TableCell className="count-column">
                            <span className="chunk-count">
                              {file.chunks.length}
                            </span>
                          </TableCell>
                          <TableCell className="share-column">
                            <div className="share-cell">
                              <Progress value={share} />
                              <span>{share.toFixed(1)}%</span>
                            </div>
                          </TableCell>
                        </TableRow>
                      )
                    })}
                  </TableBody>
                </Table>
              ) : (
                <div className="empty-state">
                  <div className="empty-icon">
                    <Files size={22} />
                  </div>
                  <strong>
                    {isLoading
                      ? 'Loading indexed files…'
                      : error
                        ? 'File chunks unavailable'
                        : 'No files indexed yet'}
                  </strong>
                  <p>
                    {isLoading
                      ? 'The file list will appear when the API responds.'
                      : error
                        ? 'Resolve the API message above, then refresh the index.'
                        : 'Run the embedding service to populate this index.'}
                  </p>
                </div>
              )}
            </CardContent>
          </Card>

          <Card className="preview-card">
            <CardHeader className="section-card-header preview-heading">
              <div>
                <div className="preview-title-line">
                  <CardTitle>Chunk preview</CardTitle>
                  <Badge variant="outline" className="markdown-badge">
                    Markdown
                  </Badge>
                </div>
                <CardDescription>
                  {currentFile
                    ? `${currentFile.file} · ${currentFile.chunks.length} chunks`
                    : 'Select a file to inspect its source chunks'}
                </CardDescription>
              </div>
              {currentChunk && (
                <Badge variant="secondary">
                  Lines {currentChunk.start_line}–{currentChunk.end_line}
                </Badge>
              )}
            </CardHeader>
            <CardContent className="preview-content">
              {currentFile && currentChunk ? (
                <>
                  <div className="chunk-tabs" role="group" aria-label="Select chunk">
                    {currentFile.chunks.map((chunk, index) => (
                      <button
                        key={`${chunk.start_line}-${chunk.end_line}-${index}`}
                        type="button"
                        className={`chunk-tab ${index === selectedChunkIndex ? 'active' : ''}`}
                        aria-pressed={index === selectedChunkIndex}
                        onClick={() => setSelectedChunkIndex(index)}
                      >
                        <span>Chunk {index + 1}</span>
                        <span className="chunk-tab-lines">
                          L{chunk.start_line}–{chunk.end_line}
                        </span>
                      </button>
                    ))}
                  </div>
                  <div className="code-window">
                    <div className="code-window-bar">
                      <span className="window-lights" aria-hidden="true">
                        <i />
                        <i />
                        <i />
                      </span>
                      <span className="code-language">Python</span>
                      <span className="code-lines">
                        {currentChunk.end_line - currentChunk.start_line + 1} lines
                      </span>
                    </div>
                    <div className="markdown-content">
                      <ReactMarkdown
                        components={{
                          pre: ({ children }) => (
                            <pre className="code-block">{children}</pre>
                          ),
                          code: ({ children, className }) => {
                            const source =
                              typeof children === 'string' ? children : ''
                            const lines = source.replace(/\n$/, '').split('\n')
                            return (
                              <code className={className}>
                                {lines.map((line, index) => (
                                  <span className="code-line" key={index}>
                                    <span
                                      className="code-line-number"
                                      aria-hidden="true"
                                    >
                                      {currentChunk.start_line + index}
                                    </span>
                                    <span className="code-line-content">{line}</span>
                                  </span>
                                ))}
                              </code>
                            )
                          },
                        }}
                      >
                        {makeCodeMarkdown(currentChunk.content)}
                      </ReactMarkdown>
                    </div>
                  </div>
                </>
              ) : (
                <div className="preview-empty">
                  <div className="empty-icon">
                    <Code2 size={22} />
                  </div>
                  <strong>No chunk selected</strong>
                  <p>Choose a file from the table to preview its indexed source.</p>
                </div>
              )}
            </CardContent>
          </Card>
        </section>

        <footer className="page-footer">
          <span>
            <Check size={14} />
            Index data served by the local API
          </span>
          <span>
            <Database size={14} />
            {data?.status.collection ?? 'codebase'} collection
          </span>
        </footer>
      </div>
    </main>
  )
}

export default App
