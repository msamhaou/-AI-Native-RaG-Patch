import test from 'node:test'
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { once } from 'node:events'

async function serve(t, handler) {
  const server = createServer(handler).listen(0,'127.0.0.1')
  await once(server,'listening')
  t.after(() => server.close())
  return 'http://127.0.0.1:'+server.address().port
}

test('index, source selection and one-use answer stream', async t => {
  let payload
  process.env.API_URL = await serve(t, async (req,res) => {
    if (req.url === '/status') return res.end(JSON.stringify({indexed_chunks:2,embedding_model:'test/model'}))
    if (req.url === '/files') return res.end(JSON.stringify({files:[{
      file:'demo.py', chunks:[1,2].map(n=>({start_line:n,end_line:n,content:'<script>'+n+'</script>'}))
    }]}))
    assert.equal(req.url,'/retriever/ask')
    let data = ''
    for await (const part of req) data += part
    payload = JSON.parse(data)
    res.write('**Hello**')
    res.end(' <img src=x onerror=alert(1)> 🌍')
  })
  const {app} = await import('./server.js')

  const base = await serve(t,app)
  const get = async path => (await fetch(base+path)).text()
  assert.match(await get('/'), /&lt;script&gt;1/)
  assert.match(await get('/dashboard?file=demo.py&chunk=1'), /&lt;script&gt;2/)
  assert.match(await get('/ask'), /hx-post="\/ask"/)
  const post = top_k => fetch(base+'/ask',{method:'POST',body:new URLSearchParams({question:'<hello>',top_k})})
  assert.equal((await post(21)).status,400)
  const html = await (await post(3)).text()
  assert.match(html,/&lt;hello&gt;/)
  const path = html.match(/sse-connect="([^"]+)"/)[1]
  const stream = await get(path)
  assert.deepEqual(payload,{query:'<hello>',top_k:3})
  assert.match(stream,/<strong>Hello<\/strong>/)
  assert.match(stream,/🌍/)
  assert.doesNotMatch(stream,/onerror/)
  assert.match(stream,/event: done/)
  assert.match(await get(path),/expired/)
})
