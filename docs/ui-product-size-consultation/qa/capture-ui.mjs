import { loadPlaywright } from '../runtime.mjs'
import { fileURLToPath } from 'node:url'
import { mkdir, writeFile } from 'node:fs/promises'
import assert from 'node:assert/strict'

const { chromium } = loadPlaywright()
const root = fileURLToPath(new URL('..', import.meta.url))
const output = `${root}/screenshots`
await mkdir(output, { recursive: true })
const browser = await chromium.launch({ channel: 'msedge', headless: true })
const manifest = { scope: 'Standalone React demo replay; not live AI integration', capturedAt: new Date().toISOString(), entries: [] }
try {
  for (const width of [375, 768, 1440]) {
    const context = await browser.newContext({ viewport: { width, height: width === 375 ? 812 : 1000 }, locale: 'vi-VN', reducedMotion: 'reduce', deviceScaleFactor: 1 })
    await context.route(/^https?:\/\//, route => new URL(route.request().url()).hostname === '127.0.0.1' ? route.continue() : route.abort())
    const page = await context.newPage()
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    const scenes = width === 768 ? ['success', 'need_info', 'network'] : ['success', 'need_info', 'network', 'out_of_range', 'edited', 'no_results']
    for (const scene of scenes) {
      await page.goto(`http://127.0.0.1:5183/?scenario=${scene}`)
      await page.locator('#result-title').waitFor()
      await page.waitForFunction(() => document.querySelector('[data-testid="result-region"]')?.getAttribute('aria-busy') === 'false')
      await page.waitForTimeout(150)
      assert.equal(await page.locator('h1').textContent(), 'Tư vấn sản phẩm & kích cỡ')
      if (scene === 'success') assert.equal(await page.getByTestId('recommended-size').textContent(), 'M')
      if (scene === 'network') assert.equal(await page.getByRole('button', { name: 'Thử lại', exact: true }).count(), 1)
      if (scene === 'need_info') assert.equal(await page.getByRole('heading', { name: 'Cần bổ sung thông tin', exact: true }).count(), 1)
      if (scene === 'edited') assert.equal(await page.getByTestId('result-region').getAttribute('data-stale'), 'true')
      if (scene === 'no_results') assert.equal(await page.locator('#product-code').getAttribute('aria-required'), 'false')
      await page.locator('h1').click()
      await page.evaluate(() => window.scrollTo(0, 0))
      await page.evaluate(() => document.fonts.ready)
      const metrics = await page.evaluate(() => ({
        viewport: innerWidth, scrollWidth: document.documentElement.scrollWidth, height: document.documentElement.scrollHeight,
        product: document.querySelector('[data-testid="product-context"]')?.textContent,
        result: document.querySelector('[data-testid="result-region"]')?.textContent,
      }))
      assert.ok(metrics.scrollWidth <= width, `Horizontal overflow: ${width}/${scene}`)
      assert.equal(errors.length, 0, errors.join('\n'))
      const filename = `${width}-${scene}.png`
      await page.screenshot({ path: `${output}/${filename}`, fullPage: true, animations: 'disabled' })
      manifest.entries.push({ filename, width, scene, ...metrics, pageErrors: [...errors], openedForVisualReview: false })
      console.log(`CAPTURE ${filename}`)
    }
    await context.close()
  }
} finally {
  await browser.close()
  await writeFile(`${root}/qa/screenshot-manifest.json`, JSON.stringify(manifest, null, 2) + '\n')
}
