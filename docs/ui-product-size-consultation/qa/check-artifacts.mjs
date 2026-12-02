import { loadPlaywright } from '../runtime.mjs'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { readFile, readdir, stat, writeFile } from 'node:fs/promises'
import path from 'node:path'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'

const { chromium } = loadPlaywright()
const root = fileURLToPath(new URL('..', import.meta.url))
const result = { checkedAt: new Date().toISOString(), scope: 'Artifact links + representative computed contrast/targets; not full WCAG', checks: [], contrast: [], targets: [] }
const sha = data => createHash('sha256').update(data).digest('hex')
const html = await readFile(path.join(root, 'review.html'), 'utf8')
const references = [...html.matchAll(/(?:href|src)="([^"]+)"/g)].map(match => match[1]).filter(ref => !/^(?:https?:|#)/.test(ref))
for (const reference of [...new Set(references)]) assert.ok((await stat(path.resolve(root, reference))).isFile(), reference)
result.checks.push({ id: 'gallery-links', status: 'PASS', references: [...new Set(references)].length })
const images = (await readdir(path.join(root, 'screenshots'))).filter(file => file.endsWith('.png'))
for (const filename of images) {
  const png = await readFile(path.join(root, 'screenshots', filename))
  assert.equal(png.readUInt32BE(16), Number(filename.split('-')[0]))
  assert.ok(png.readUInt32BE(20) > 700)
}
assert.equal(images.length, 15)
result.checks.push({ id: 'png-dimensions', status: 'PASS', images: images.length })
result.dist = []
for (const filename of await readdir(path.join(root, 'dist/assets'))) {
  const bytes = await readFile(path.join(root, 'dist/assets', filename))
  result.dist.push({ filename, bytes: bytes.length, sha256: sha(bytes) })
}

const browser = await chromium.launch({ channel: 'msedge', headless: true })
try {
  const page = await browser.newPage({ viewport: { width: 375, height: 812 }, reducedMotion: 'reduce' })
  await page.route(/^https?:\/\//, route => new URL(route.request().url()).hostname === '127.0.0.1' ? route.continue() : route.abort())
  await page.goto('http://127.0.0.1:5183/?scenario=success')
  await page.getByTestId('recommended-size').waitFor()
  const samples = await page.evaluate(() => {
    const rgb = value => (value.match(/[\d.]+/g) || []).map(Number)
    const luminance = color => color.slice(0,3).map(v => { const c = v / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4 }).reduce((sum, v, i) => sum + v * [.2126,.7152,.0722][i], 0)
    return ['.page-intro p', '.reply-text', '.product-context .source-note', '.block-price', '.primary-button', '.size-letter', '.result-jump'].map(selector => {
      const element = document.querySelector(selector)
      const foreground = getComputedStyle(element).color
      let ancestor = element
      let background = 'rgb(255, 255, 255)'
      while (ancestor) {
        const candidate = getComputedStyle(ancestor).backgroundColor
        const channels = rgb(candidate)
        if (channels.length === 3 || channels[3] > 0) { background = candidate; break }
        ancestor = ancestor.parentElement
      }
      const a = luminance(rgb(foreground)), b = luminance(rgb(background))
      const ratio = (Math.max(a,b) + .05) / (Math.min(a,b) + .05)
      return { selector, foreground, background, ratio, fontSize: getComputedStyle(element).fontSize }
    })
  })
  for (const sample of samples) { assert.ok(sample.ratio >= 4.5, `${sample.selector}: ${sample.ratio}`); result.contrast.push({ ...sample, status: 'PASS' }) }
  for (const selector of ['#product-code','#measure-waist','.primary-button','.block-button','.result-jump']) {
    const bounds = await page.locator(selector).boundingBox()
    assert.ok(bounds.height >= 44, selector)
    result.targets.push({ selector, height: bounds.height, status: 'PASS' })
  }
  await page.goto(pathToFileURL(path.join(root, 'review.html')).href)
  await page.locator('img').evaluateAll(images => images.forEach(image => { image.loading = 'eager' }))
  await page.waitForFunction(() => [...document.images].every(image => image.complete && image.naturalWidth > 0))
  for (const width of [375,768,1440]) {
    await page.setViewportSize({ width, height: 900 })
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)
    assert.equal(overflow, false)
  }
  result.checks.push({ id: 'offline-gallery', status: 'PASS', viewports: [375,768,1440], images: images.length })
  await page.close()
} finally { await browser.close() }
await writeFile(path.join(root,'qa/artifact-check-results.json'), JSON.stringify(result,null,2)+'\n')
console.log(JSON.stringify({ checks: result.checks, contrastSamples: result.contrast.length, targetSamples: result.targets.length, dist: result.dist }, null, 2))
