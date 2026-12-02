import { createRequire } from 'node:module'
import { existsSync, statSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.dirname(fileURLToPath(import.meta.url))
const runtimePackages = [
  path.resolve(root, '../../Task8.2/ai-sales-assistant/demo/package.json'),
  path.resolve(root, '../../chatbot-source/package.json'),
]
const chatbotPackages = [
  path.resolve(root, '../../Task8.2/ai-sales-assistant/chatbot-source/package.json'),
  path.resolve(root, '../../chatbot-source/package.json'),
]

function packageRequire(candidates, dependency, purpose) {
  for (const manifest of candidates) {
    if (!existsSync(manifest)) continue
    const require = createRequire(manifest)
    try {
      require.resolve(dependency)
      return { require, directory: path.dirname(manifest) }
    } catch { /* Try the other existing workspace layout. */ }
  }
  throw new Error(`Chưa có ${purpose}. Khôi phục dependency của package demo Task 8.2 hoặc chatbot-source có sẵn; không cần tạo dự án mới. Đã tìm: ${candidates.join(', ')}`)
}

const runtime = packageRequire(runtimePackages, 'vite', 'toolchain Frontend')
const chatbot = packageRequire(chatbotPackages, 'lucide-react', 'dependency chatbot-source')
export const runtimeRequire = runtime.require
export const chatbotRequire = chatbot.require
export const chatbotRoot = chatbot.directory

export function loadPlaywright() {
  const manifests = [...runtimePackages, ...chatbotPackages]
  if (process.env.UI_QA_PACKAGE) {
    const configured = path.resolve(process.env.UI_QA_PACKAGE)
    manifests.unshift(existsSync(configured) && statSync(configured).isFile()
      ? configured : path.join(configured, 'package.json'))
  }
  for (const manifest of [...new Set(manifests)]) {
    if (!existsSync(manifest)) continue
    try { return createRequire(manifest)('@playwright/test') }
    catch (error) {
      if (error.code !== 'MODULE_NOT_FOUND' && error.code !== 'ERR_PACKAGE_PATH_NOT_EXPORTED') throw error
    }
  }
  throw new Error('Chưa có @playwright/test để chạy QA. Dùng dependency QA của dự án cũ hoặc đặt UI_QA_PACKAGE tới thư mục package đã cài @playwright/test. Xem demo dist không cần Playwright.')
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [option, name] = process.argv.slice(2)
  if (option !== '--package-root' || !name) throw new Error('Dùng: node runtime.mjs --package-root <tên package>')
  process.stdout.write(path.dirname(runtimeRequire.resolve(`${name}/package.json`)))
}
