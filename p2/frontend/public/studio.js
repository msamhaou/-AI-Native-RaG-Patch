const root = document.documentElement
const key = 'index-studio-theme'
root.classList.toggle('dark', localStorage.getItem(key) === 'dark')
document.querySelector('#theme').onclick = () => {
  localStorage.setItem(key, root.classList.toggle('dark') ? 'dark' : 'light')
}

const failure = document.querySelector('#failure')
document.addEventListener('htmx:beforeRequest', () => failure.hidden = true)
document.addEventListener('htmx:afterRequest', event => {
  if (event.detail.failed) failure.hidden = false
})

function filterFiles() {
  const filter = document.querySelector('#filter')
  if (!filter) return
  const files = [...document.querySelectorAll('button.file')]
  for (const row of files) row.hidden = !row.value.toLowerCase().includes(filter.value.trim().toLowerCase())
  if (files.length) document.querySelector('#no-results').hidden = files.some(row => !row.hidden)
}
document.addEventListener('input', filterFiles)
document.addEventListener('htmx:afterSettle', filterFiles)

const form = document.querySelector('#chat form')
if (form) {
  const input = form.elements.question
  const range = form.elements.top_k
  const send = form.querySelector('[type=submit]')
  const stop = form.querySelector('#stop')
  const historyPane = document.querySelector('#history')
  let active = null
  let follow = false
  const validate = () => send.disabled = !input.value.trim() || send.hidden
  input.oninput = validate
  range.oninput = () => form.querySelector('output').value = range.value
  input.onkeydown = event => {
    if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
      event.preventDefault()
      if (!send.disabled) form.requestSubmit()
    }
  }
  for (const button of document.querySelectorAll('[data-prompt]')) {
    button.onclick = () => {
      input.value = button.dataset.prompt
      validate()
      input.focus()
    }
  }
  historyPane.onscroll = () => {
    follow = historyPane.scrollHeight - historyPane.scrollTop - historyPane.clientHeight < 80
  }
  new ResizeObserver(() => {
    if (follow) historyPane.scrollTop = historyPane.scrollHeight
  }).observe(document.querySelector('#turns'))

  form.addEventListener('htmx:beforeRequest', event => {
    if (active || !input.value.trim()) return event.preventDefault()
    send.disabled = true
    input.readOnly = true
  })
  form.addEventListener('htmx:afterRequest', event => {
    input.readOnly = false
    if (event.detail.successful) input.value = ''
    validate()
  })
  function finish(note) {
    if (!active) return
    const node = active
    active = null
    if (note) {
      node.querySelector('.animate-pulse')?.remove()
      const message = document.createElement('p')
      message.textContent = note
      node.append(message)
      // Let HTMX clean up the EventSource and its listeners on removal.
      node.before(...node.childNodes)
      htmx.remove(node)
    }
    send.hidden = range.disabled = false
    stop.hidden = true
    validate()
    input.focus()
  }
  document.addEventListener('htmx:afterSwap', event => {
    if (event.detail.target?.id !== 'turns') return
    active = document.querySelector('#turns article:last-child [sse-connect]')
    follow = true
    send.hidden = range.disabled = true
    stop.hidden = false
    validate()
  })
  document.addEventListener('htmx:sseClose', event => {
    if (event.target === active) finish()
  })
  document.addEventListener('htmx:sseError', event => {
    if (event.target === active) finish('Connection interrupted. Please try again.')
  })
  stop.onclick = () => finish('Generation stopped.')
}
