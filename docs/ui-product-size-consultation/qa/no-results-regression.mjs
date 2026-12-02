import { loadPlaywright } from '../runtime.mjs'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const { chromium, expect } = loadPlaywright()
const baseURL = process.env.UI_REVIEW_URL || 'http://127.0.0.1:5183/'
const output = path.join(path.dirname(fileURLToPath(import.meta.url)), 'no-results-regression-results.json')
const checks = []
const pageErrors = []
const blockedExternalRequests = []
let buildAsset = null
const startedAt = new Date().toISOString()
const browser = await chromium.launch({ channel: 'msedge', headless: true })
const result = page => page.getByTestId('result-region')
const count = page => page.getByTestId('request-count')
const submit = page => page.getByTestId('submit-consultation')
async function startNoResult(page) {
  await page.goto(`${baseURL}?scenario=no_results`)
  const moduleSource = await page.locator('script[type="module"][src]').first().getAttribute('src')
  buildAsset = new URL(moduleSource, page.url()).pathname.split('/').pop()
  await expect(result(page)).toContainText('Không tìm được sản phẩm phù hợp')
  await expect(count(page)).toContainText('Lượt gửi trong tình huống: 1')
  await expect(count(page)).toContainText('Nguồn phản hồi: no-results')
}
async function check(width, id, criterion, fn) {
  try {
    const observed = await fn()
    checks.push({ width, id, criterion, status: 'PASS', observed, evidence: 'Compiled standalone demo, DOM/browser assertions; no screenshots' })
  } catch (error) {
    checks.push({ width, id, criterion, status: 'FAIL', observed: error.message })
    process.stdout.write(`FAIL ${width} ${id}: ${error.message}\n`)
  }
}
try {
  for (const width of [375, 768, 1440]) {
    const context = await browser.newContext({ viewport: { width, height: width === 375 ? 812 : width === 768 ? 1024 : 1000 }, serviceWorkers: 'block', reducedMotion: 'reduce' })
    await context.route('**/*', async route => {
      const url = new URL(route.request().url())
      if (['127.0.0.1', 'localhost'].includes(url.hostname)) await route.continue()
      else { blockedExternalRequests.push({ width, url: url.href }); await route.abort('blockedbyclient') }
    })
    const page = await context.newPage()
    page.on('pageerror', error => pageErrors.push({ width, message: error.message }))
    await check(width, 'unchanged-no-result-resubmit', 'Unchanged recorded search can be submitted again without requiring a product', async () => {
      await startNoResult(page)
      await expect(page.locator('#product-code')).toHaveAttribute('aria-required', 'false')
      await submit(page).click()
      await expect(count(page)).toContainText('Lượt gửi trong tình huống: 2')
      await expect(page.locator('.conversation-turn.assistant')).toHaveCount(2)
      await expect(page.locator('.conversation-turn.user')).toHaveCount(2)
      await expect(result(page)).toContainText('Không tìm được sản phẩm phù hợp')
      await expect(count(page)).toContainText('Nguồn phản hồi: no-results')
      await expect(page.locator('#product-error')).toHaveCount(0)
      await expect(page.locator('#product-code')).toHaveAttribute('aria-invalid', 'false')
      return '2 requests, 2 recorded no-result assistant responses, 2 intentional user turns; no missing-product error'
    })
    await check(width, 'changed-note-requires-context', 'Editing search note invalidates old replay exemption and normal required-product validation resumes', async () => {
      await startNoResult(page)
      await page.locator('#customer-note').fill('Yêu cầu mới cần được nhóm bổ sung phản hồi')
      await expect(result(page)).toHaveAttribute('data-stale', 'true')
      await expect(page.locator('#product-code')).toHaveAttribute('aria-required', 'true')
      await submit(page).click()
      await expect(page.locator('#product-error')).toContainText('Chọn một sản phẩm mẫu')
      await expect(page.locator('#product-code')).toBeFocused()
      await expect(count(page)).toContainText('Lượt gửi trong tình huống: 1')
      await expect(page.locator('.conversation-turn.assistant')).toHaveCount(1)
      await expect(page.locator('#customer-note')).toHaveValue('Yêu cầu mới cần được nhóm bổ sung phản hồi')
      return 'Edited note retained; prior result stale; product-required error and focus; request count remains 1'
    })
    await check(width, 'choose-product-after-no-result', 'Selecting a sample product leaves no-result context and produces a fresh recorded product response', async () => {
      await startNoResult(page)
      await page.locator('#product-code').selectOption('QUA0109')
      await expect(page.getByTestId('product-context')).toContainText('QUA0109')
      await expect(page.locator('#product-code')).toHaveAttribute('aria-required', 'true')
      await expect(page.locator('#product-hint')).not.toContainText('Đã tìm theo yêu cầu')
      await expect(result(page)).toHaveAttribute('data-stale', 'true')
      // The scenario's search note is unrelated to this product-only recorded example.
      // Clearing it intentionally matches the existing request; the demo must not synthesize a response for an unrecorded combination.
      await page.locator('#customer-note').fill('')
      await submit(page).click()
      await expect(result(page)).toContainText('Đã có thông tin sản phẩm')
      await expect(result(page)).not.toContainText('Không tìm được sản phẩm phù hợp')
      await expect(count(page)).toContainText('Lượt gửi trong tình huống: 2')
      await expect(count(page)).toContainText('Nguồn phản hồi: product-QUA0109')
      await expect(page.locator('.conversation-turn.assistant')).toHaveCount(2)
      await expect(page.locator('.info-summary')).toContainText('QUA0109')
      await expect(result(page)).toHaveAttribute('data-stale', 'false')
      await expect(page.locator('#product-error')).toHaveCount(0)
      return 'Selected QUA0109 and explicitly cleared old search note; request 2 uses product-QUA0109 recording, fresh summary/context, no invented size'
    })
    await context.close()
  }
} finally {
  await browser.close()
  const report = { startedAt, completedAt: new Date().toISOString(), baseURL, scope: 'Targeted regression after final no-result resubmit logic fix. Compiled UI with recorded Task 9 responses; no live AI/API acceptance.', buildAsset, browser: 'Microsoft Edge headless via existing Playwright', viewports: [375, 768, 1440], blockedExternalRequests, pageErrors, checks, total: checks.length, passed: checks.filter(item => item.status === 'PASS').length, failed: checks.filter(item => item.status === 'FAIL').length }
  fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n')
  process.stdout.write(JSON.stringify({ output, total: report.total, passed: report.passed, failed: report.failed, pageErrors: pageErrors.length, blockedExternalRequests: blockedExternalRequests.length }) + '\n')
  if (report.failed || pageErrors.length) process.exitCode = 1
}
