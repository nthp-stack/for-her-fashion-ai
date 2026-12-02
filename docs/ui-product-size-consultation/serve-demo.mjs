import http from 'node:http'
import { readFile, stat } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

// Serve only the compiled standalone UI, using Node's standard library.
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), 'dist')
const port = Number(process.env.PORT || 5183)
if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('PORT không hợp lệ')
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.svg': 'image/svg+xml' }
const server = http.createServer(async (request, response) => {
  if (!['GET', 'HEAD'].includes(request.method || '')) { response.writeHead(405); response.end(); return }
  try {
    const url = new URL(request.url || '/', 'http://127.0.0.1')
    const pathname = decodeURIComponent(url.pathname)
    const target = path.resolve(root, `.${pathname === '/' ? '/index.html' : pathname}`)
    if (target !== root && !target.startsWith(root + path.sep)) { response.writeHead(403); response.end(); return }
    const info = await stat(target)
    if (!info.isFile()) { response.writeHead(404); response.end(); return }
    response.writeHead(200, { 'Content-Type': types[path.extname(target)] || 'application/octet-stream', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' })
    response.end(request.method === 'HEAD' ? undefined : await readFile(target))
  } catch {
    response.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' })
    response.end('Không tìm thấy file. Chạy run.ps1 -Mode build nếu chưa có bản build.')
  }
})
server.listen(port, '127.0.0.1', () => console.log(`For Her · Demo độc lập: http://127.0.0.1:${port}/`))
