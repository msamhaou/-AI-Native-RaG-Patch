import express from 'express'
import { randomUUID } from 'node:crypto'
import { pathToFileURL } from 'node:url'
import { createRequire } from 'node:module'
import { marked } from 'marked'
import sanitize from 'sanitize-html'

const icons = createRequire(import.meta.url)('lucide')
const api = process.env.API_URL || process.env.VITE_API_PROXY_TARGET || 'http://localhost:8080'
export const app = express()
app.set('view engine', 'ejs')
app.use(express.urlencoded({ extended: false }))
app.use(express.static('public'))
for (const [url, file] of Object.entries({
  '/studio.css': 'dist/studio.css',
  '/htmx.js': 'node_modules/htmx.org/dist/htmx.min.js',
  '/sse.js': 'node_modules/htmx-ext-sse/dist/sse.min.js',
})) app.get(url, (_, res) => res.sendFile(file, {root: process.cwd()}))

// Only render trusted Lucide definitions selected by our templates.
app.locals.icon = name => {
  function svg([tag, attrs, children = []]) {
    const attributes = Object.entries(attrs).map(([k,v]) => k+'="'+v+'"').join(' ')
    return '<'+tag+' '+attributes+'>'+children.map(svg).join('')+'</'+tag+'>'
  }
  return svg(icons[name])
}

async function request(path, options = {}) {
  const response = await fetch(api + path, { signal: AbortSignal.timeout(20000), ...options })
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw Error(typeof body?.detail === 'string' ? body.detail : 'API request failed ('+response.status+')')
  }
  return response
}

app.get(['/', '/dashboard'], async (req, res) => {
  const [status, list] = await Promise.allSettled(
    ['/status','/files'].map(async path => (await request(path)).json())
  )
  const files = list.value?.files || []
  const file = files.find(item => item.file === req.query.file) || files[0]
  const chunk = file?.chunks[Number(req.query.chunk)] || file?.chunks[0]
  res.render(req.path === '/' ? 'page' : 'dashboard', {
    ask: false, status: status.value, files, file, chunk,
    error: status.reason?.message || list.reason?.message,
  })
})
app.get('/ask', (_, res) => res.render('page', { ask: true }))

// EventSource only supports GET. Keep the question out of URLs and access logs.
const pending = new Map()
app.post('/ask', (req, res) => {
  const query = typeof req.body?.question === 'string' && req.body.question.trim()
  const top_k = Number(req.body?.top_k)
  if (!query || !Number.isInteger(top_k) || top_k < 1 || top_k > 20) return res.sendStatus(400)
  const id = randomUUID()
  pending.set(id, { query, top_k })
  setTimeout(() => pending.delete(id), 60000).unref()
  res.render('turn', { query, id })
})

export function markdown(text) {
  return sanitize(marked.parse(text), {
    allowedAttributes: { a: ['href','title'] },
    allowedSchemes: ['https','http','mailto'],
  })
}

app.get('/answers/:id', async (req, res) => {
  const payload = pending.get(req.params.id)
  pending.delete(req.params.id)
  res.set({'Content-Type':'text/event-stream','Cache-Control':'no-store','X-Accel-Buffering':'no'})
  res.flushHeaders()
  function emit(type, html) {
    res.write('event: '+type+'\ndata: '+html.replace(/\r\n?|\n/g, '\ndata: ')+'\n\n')
  }
  const controller = new AbortController()
  res.on('close', () => controller.abort())
  let text = ''
  let last = 0
  try {
    if (!payload) throw Error('Request expired. Please send your question again.')
    const response = await request('/retriever/ask', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload), signal: controller.signal,
    })
    for await (const part of response.body.pipeThrough(new TextDecoderStream())) {
      text += part
      if (Date.now() - last >= 60) {
        emit('answer', markdown(text))
        last = Date.now()
      }
    }
    if (!text.trim()) throw Error('The model returned an empty answer.')
    emit('answer', markdown(text))
  } catch (error) {
    if (!controller.signal.aborted) emit('answer', markdown(text+'\n\n**Unable to complete answer.** '+error.message))
  } finally {
    if (!res.destroyed) {
      emit('done', 'complete')
      res.end()
    }
  }
})

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  app.listen(Number(process.env.PORT || 5173), '0.0.0.0')
}
