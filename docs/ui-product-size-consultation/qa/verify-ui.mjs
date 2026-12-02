import { loadPlaywright } from '../runtime.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const { chromium, expect } = loadPlaywright()
const output = path.join(path.dirname(fileURLToPath(import.meta.url)), 'ui-test-results.json')
const baseURL = process.env.UI_REVIEW_URL || 'http://127.0.0.1:5183/'
const checks = []
const pageErrors = []
const blockedExternalRequests = []
const startedAt = new Date().toISOString()
const browser = await chromium.launch({ channel: 'msedge', headless: true })
async function run(page, width, id, criterion, fn) {
  try {
    const observed = await fn()
    checks.push({ width, id, criterion, status: 'PASS', observed: observed || 'Assertions passed', evidence: 'Rendered DOM and browser assertions; no screenshots in this script' })
  } catch (error) {
    checks.push({ width, id, criterion, status: 'FAIL', observed: error.message, evidence: 'Rendered DOM and assertion failure' })
    process.stdout.write(`FAIL ${width} ${id}: ${error.message}\n`)
  }
}
async function scenario(page, name) {
  await page.goto(`${baseURL}?scenario=${name}`)
  await expect(page.locator('#scenario-picker')).toHaveValue(name)
}
const result = page => page.getByTestId('result-region')
const users = page => page.locator('.conversation-turn.user')
const submit = page => page.getByTestId('submit-consultation')
const requestCount = page => page.getByTestId('request-count')

try {
  for (const width of [375, 768, 1440]) {
    const context = await browser.newContext({ viewport: { width, height: width === 375 ? 812 : width === 768 ? 1024 : 1000 }, serviceWorkers: 'block', reducedMotion: 'reduce' })
    await context.route('**/*', async route => {
      const url = new URL(route.request().url())
      if (['127.0.0.1', 'localhost'].includes(url.hostname) || ['data:', 'blob:'].includes(url.protocol)) await route.continue()
      else { blockedExternalRequests.push({ width, url: url.href }); await route.abort('blockedbyclient') }
    })
    const page = await context.newPage()
    page.on('pageerror', error => pageErrors.push({ width, message: error.message }))
    await run(page, width, 'initial-empty', 'Empty/whitespace cannot submit; no phantom turns', async () => {
      await scenario(page, 'initial')
      await expect(submit(page)).toBeDisabled()
      await page.locator('#customer-note').fill('    \n  ')
      await expect(submit(page)).toBeDisabled()
      await expect(users(page)).toHaveCount(0)
      await expect(requestCount(page)).toContainText('Lượt gửi trong tình huống: 0')
      await expect(result(page)).toContainText('Chưa có kết quả')
      return 'No request, no user bubble; disabled for empty and whitespace input'
    })
    await run(page, width, 'unselected-validation', 'A free note cannot bypass required product and keyboard focus goes to error', async () => {
      await page.locator('#customer-note').fill('Ghi chú thử nghiệm')
      await submit(page).click()
      await expect(page.locator('#product-code')).toHaveAttribute('aria-invalid', 'true')
      await expect(page.locator('#product-code')).toBeFocused()
      await expect(page.locator('#product-error')).toContainText('Chọn một sản phẩm mẫu')
      await expect(users(page)).toHaveCount(0)
      return 'Missing product shown with text, aria-invalid and focus; zero requests'
    })
    await run(page, width, 'product-fields', 'Product-only form asks for no body measurements', async () => {
      await page.locator('#product-code').selectOption('QUA0109')
      await expect(page.locator('[id^="measure-"]')).toHaveCount(0)
      await page.locator('#customer-note').fill('')
      await submit(page).click()
      await expect(result(page)).toContainText('Đã có thông tin sản phẩm')
      await expect(result(page).getByTestId('recommended-size')).toHaveCount(0)
      await expect(result(page)).toContainText('chưa có đề xuất kích cỡ')
      return 'Product response distinct from size advice; no required measurements'
    })
    await run(page, width, 'per-product-fields', 'Required fields follow QUA0109 waist and DA0831 chest/waist, AO reference only', async () => {
      await scenario(page, 'valid')
      await expect(page.locator('#measure-waist')).toBeVisible()
      await expect(page.locator('#measure-chest')).toHaveCount(0)
      await expect(page.locator('#measure-hip')).toHaveCount(0)
      await page.locator('#product-code').selectOption('DA0831')
      await expect(page.locator('#measure-chest')).toBeVisible()
      await expect(page.locator('#measure-waist')).toBeVisible()
      await expect(page.locator('#measure-hip')).toHaveCount(0)
      await page.locator('#product-code').selectOption('AO0474')
      await expect(page.locator('#reference-measure')).toBeVisible()
      await expect(page.locator('.measure-field')).toHaveCount(1)
      await expect(page.locator('.measure-field label')).toContainText('Tùy chọn')
      await expect(page.locator('.customer-info')).toContainText('chưa có quy tắc chọn size theo cơ thể')
      return 'QUA waist only; DA chest+waist; AO one optional reference measure'
    })
    await run(page, width, 'missing-required', 'Required field error does not send', async () => {
      await scenario(page, 'missing_required')
      await expect(page.locator('#waist-error')).toContainText('Bổ sung vòng eo')
      await submit(page).click()
      await expect(page.locator('#measure-waist')).toBeFocused()
      await expect(requestCount(page)).toContainText('Lượt gửi trong tình huống: 0')
      return 'Missing waist retained; validation focuses field; zero requests'
    })
    await run(page, width, 'invalid-unit', 'Unit/format and out-of-input-range rejected without fabricating size', async () => {
      await scenario(page, 'invalid')
      await expect(page.locator('#waist-error')).toContainText('không nhập đơn vị')
      await page.locator('#measure-waist').fill('0.68')
      await submit(page).click()
      await expect(page.locator('#waist-error')).toContainText('Nhập số nguyên theo cm')
      await page.locator('#measure-waist').fill('440')
      await submit(page).click()
      await expect(page.locator('#waist-error')).toContainText('Kiểm tra đơn vị cm')
      await expect(requestCount(page)).toContainText('Lượt gửi trong tình huống: 0')
      return '68cm, decimal and 440 cm rejected; value remains available to correct'
    })
    await run(page, width, 'success-busy-duplicate', 'Valid QUA sample produces M, repeated synchronous submit blocked while busy', async () => {
      await scenario(page, 'valid')
      await page.locator('#consultation-form').evaluate(form => {
        form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }))
        form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }))
      })
      await expect(result(page)).toHaveAttribute('aria-busy', 'true')
      await expect(submit(page)).toBeDisabled()
      await expect(users(page)).toHaveCount(1)
      await expect(requestCount(page)).toContainText('Lượt gửi trong tình huống: 1')
      await expect(page.getByTestId('recommended-size')).toHaveText('M')
      await expect(page.locator('.info-summary')).toContainText('68 cm')
      await expect(result(page)).toContainText('QUA0109')
      await expect(page.locator('#result-title')).toBeFocused()
      return 'One request/one user bubble; result M from recorded size-QUA0109-waist-68; result heading focus'
    })
    await run(page, width, 'need-info', 'Recorded missing-information response names missing field and no size', async () => {
      await scenario(page, 'need_info')
      await expect(result(page)).toContainText('Cần bổ sung thông tin')
      await expect(result(page)).toContainText('Vòng eo')
      await expect(page.getByTestId('recommended-size')).toHaveCount(0)
      return 'DA0831 needs waist; no invented size'
    })
    await run(page, width, 'need-info-completed', 'Completing missing field creates fresh advice for both required measurements', async () => {
      await page.locator('#measure-waist').fill('69')
      await expect(result(page)).toHaveAttribute('data-stale', 'true')
      await submit(page).click()
      await expect(page.getByTestId('recommended-size')).toHaveText('M')
      await expect(result(page)).toContainText('DA0831')
      await expect(page.locator('.info-summary')).toContainText('85 cm')
      await expect(page.locator('.info-summary')).toContainText('69 cm')
      await expect(result(page)).toHaveAttribute('data-stale', 'false')
      return 'Recorded DA0831 chest 85 cm + waist 69 cm → M, no UI algorithm'
    })
    await run(page, width, 'recorded-boundaries', 'Exact source boundaries display corresponding recorded response without interpolation', async () => {
      await scenario(page, 'valid')
      await page.locator('#measure-waist').fill('66')
      await submit(page).click()
      await expect(page.getByTestId('recommended-size')).toHaveText('M')
      await expect(requestCount(page)).toContainText('size-QUA0109-waist-66')
      await page.locator('#measure-waist').fill('70')
      await expect(result(page)).toHaveAttribute('data-stale', 'true')
      await submit(page).click()
      await expect(page.getByTestId('recommended-size')).toHaveText('L')
      await expect(requestCount(page)).toContainText('size-QUA0109-waist-70')
      return 'Recorded examples 66 cm → M and 70 cm → L; data source IDs retained'
    })
    await run(page, width, 'reference-only', 'Garment measurements remain reference; no body-fit calculation', async () => {
      await scenario(page, 'reference_only')
      await expect(result(page)).toContainText('Chưa đủ dữ liệu để đề xuất kích cỡ')
      await expect(page.getByTestId('recommended-size')).toHaveCount(0)
      await page.locator('.chart-details summary').click()
      await expect(page.locator('.chart-details')).toContainText('số đo của áo')
      return 'AO0474 chart explicitly garment cm; no recommendation from body/chest'
    })
    await run(page, width, 'missing-chart', 'Missing-chart simulation clearly blocks sizing', async () => {
      await scenario(page, 'missing_chart')
      await expect(result(page)).toContainText('Chưa đủ dữ liệu để đề xuất kích cỡ')
      await expect(result(page)).toContainText('Minh họa lỗi thiếu bảng')
      await submit(page).click()
      await expect(requestCount(page)).toContainText('Lượt gửi trong tình huống: 0')
      await expect(page.getByTestId('recommended-size')).toHaveCount(0)
      return 'Explicit simulated missing chart, no provider request/no guessed size'
    })
    await run(page, width, 'no-results', 'No matching product distinct from product-only text response', async () => {
      await scenario(page, 'no_results')
      await expect(result(page)).toContainText('Không tìm được sản phẩm phù hợp')
      await expect(result(page)).not.toContainText('Đã có thông tin sản phẩm')
      await expect(result(page).locator('.suggested-products')).toHaveCount(0)
      await expect(page.getByTestId('recommended-size')).toHaveCount(0)
      return 'Recorded no-result message, zero product suggestions'
    })
    await run(page, width, 'out-of-chart', 'Boundary outside strict chart does not select nearest size', async () => {
      await scenario(page, 'out_of_range')
      await expect(result(page)).toContainText('Thông tin nằm ngoài phạm vi bảng size')
      await expect(result(page)).toContainText('Không tự chọn size gần nhất')
      await expect(page.getByTestId('recommended-size')).toHaveCount(0)
      return 'QUA waist 74 outside strict under-74 limit, no guessed L'
    })
    for (const [name, title] of [['network', 'Chưa kết nối được để nhận tư vấn'], ['timeout', 'Chưa nhận được phản hồi trong thời gian chờ'], ['invalid_response', 'Phản hồi chưa có đủ nội dung hợp lệ']]) {
      await run(page, width, `error-retry-${name}`, 'Failure preserves draft; retry replaces delivery of same user turn', async () => {
        await scenario(page, name)
        await expect(result(page).getByRole('alert')).toContainText(title)
        await expect(page.locator('#measure-waist')).toHaveValue('68')
        await expect(users(page)).toHaveCount(1)
        await expect(page.getByTestId('recommended-size')).toHaveCount(0)
        await result(page).getByRole('button', { name: 'Thử lại', exact: true }).click()
        await expect(page.getByTestId('recommended-size')).toHaveText('M')
        await expect(users(page)).toHaveCount(1)
        await expect(requestCount(page)).toContainText('Lượt gửi trong tình huống: 2')
        await expect(page.locator('#measure-waist')).toHaveValue('68')
        await expect(result(page).getByRole('alert')).toHaveCount(0)
        return `${name} injected, safe error, preserved 68 cm, retry 2 attempts/1 user turn/size M`
      })
    }
    await run(page, width, 'stale-edited', 'Editing data marks old answer stale; unrecorded combination cannot invent recommendation', async () => {
      await scenario(page, 'success')
      await expect(page.getByTestId('recommended-size')).toHaveText('M')
      await page.locator('#measure-waist').fill('67')
      await expect(result(page)).toHaveAttribute('data-stale', 'true')
      await expect(result(page)).toContainText('Thông tin đã thay đổi')
      await expect(page.locator('.info-summary')).toContainText('Thông tin của kết quả trước')
      await submit(page).click()
      await expect(result(page)).toContainText('Bộ phản hồi mẫu chưa ghi nhận tổ hợp thông tin này')
      await expect(page.getByTestId('recommended-size')).toHaveCount(0)
      await expect(result(page)).toHaveAttribute('data-stale', 'false')
      return 'Old M labeled stale; new 67 cm unrecorded response shows insufficient data, no size'
    })
    await run(page, width, 'stale-product-change', 'Changing product marks result stale and retains original summary context', async () => {
      await scenario(page, 'success')
      await expect(page.getByTestId('recommended-size')).toHaveText('M')
      await page.locator('#product-code').selectOption('DA0831')
      await expect(result(page)).toHaveAttribute('data-stale', 'true')
      await expect(page.locator('.info-summary')).toContainText('QUA0109')
      await expect(page.getByTestId('product-context')).toContainText('DA0831')
      return 'Current product DA0831, old QUA0109 result visibly stale and original summary retained'
    })
    await run(page, width, 'cancel-outdated-response', 'Editing mid-flight cancels old response; old data cannot overwrite new result', async () => {
      await scenario(page, 'valid')
      await submit(page).click()
      await expect(result(page)).toHaveAttribute('aria-busy', 'true')
      await page.locator('#measure-waist').fill('67')
      await expect(result(page)).toHaveAttribute('aria-busy', 'false')
      await submit(page).click()
      await expect(result(page)).toContainText('Bộ phản hồi mẫu chưa ghi nhận tổ hợp thông tin này')
      await page.waitForTimeout(750)
      await expect(page.getByTestId('recommended-size')).toHaveCount(0)
      await expect(page.locator('.conversation-turn.assistant')).toHaveCount(1)
      await expect(page.locator('.info-summary')).toContainText('67 cm')
      return 'Old 68 cm attempt aborted, new 67 cm owns result; 1 final assistant turn after original delay'
    })
    await run(page, width, 'late-response-generation-guard', 'A transport ignoring cancellation still cannot flash or append an obsolete result', async () => {
      await scenario(page, 'valid')
      await page.evaluate(() => {
        window.__qaAbortController = window.AbortController
        window.AbortController = class extends window.__qaAbortController { abort() {} }
        window.__qaOldSizeAppeared = false
        window.__qaMutationObserver = new MutationObserver(() => {
          if (document.querySelector('[data-testid="recommended-size"]')?.textContent === 'M') window.__qaOldSizeAppeared = true
        })
        window.__qaMutationObserver.observe(document.querySelector('[data-testid="result-region"]'), { childList: true, subtree: true, characterData: true })
      })
      try {
        await submit(page).click()
        await expect(result(page)).toHaveAttribute('aria-busy', 'true')
        await page.locator('#measure-waist').fill('67')
        await submit(page).click()
        await expect(result(page)).toContainText('Bộ phản hồi mẫu chưa ghi nhận tổ hợp thông tin này')
        await page.waitForTimeout(750)
        assert.equal(await page.evaluate(() => window.__qaOldSizeAppeared), false)
        await expect(page.locator('.conversation-turn.assistant')).toHaveCount(1)
        await expect(page.getByTestId('recommended-size')).toHaveCount(0)
        await expect(page.locator('.info-summary')).toContainText('67 cm')
        return 'Test-only AbortController.abort no-op; generation/revision guards reject original M without a flash or extra assistant turn'
      } finally {
        await page.evaluate(() => {
          window.AbortController = window.__qaAbortController
          window.__qaMutationObserver.disconnect()
          delete window.__qaAbortController
          delete window.__qaMutationObserver
          delete window.__qaOldSizeAppeared
        })
      }
    })
    await run(page, width, 'partial-product', 'Missing price/description/photo represented explicitly with no zero-price invention', async () => {
      await scenario(page, 'partial_product')
      await expect(page.getByTestId('product-context')).toContainText('Chưa có giá')
      await expect(page.getByTestId('product-context')).toContainText('Chưa có ảnh')
      await expect(page.getByTestId('product-context')).not.toContainText('0 ₫')
      await expect(page.locator('.product-context')).toContainText('Minh họa dữ liệu thiếu giá và mô tả')
      return 'Context fallback has no image, no fabricated zero price; simulation labeled'
    })
    await run(page, width, 'long-content-responsive', 'Long content and all UI regions fit viewport without horizontal overflow', async () => {
      await scenario(page, 'long_content')
      await expect(result(page)).toContainText('Bộ phản hồi mẫu chưa ghi nhận tổ hợp thông tin này')
      const dimensions = await page.evaluate(() => ({ viewport: window.innerWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth }))
      assert.ok(dimensions.document <= dimensions.viewport + 1 && dimensions.body <= dimensions.viewport + 1, JSON.stringify(dimensions))
      const overflowing = await page.locator('.region, .info-summary, .conversation-region, .review-tools').evaluateAll(nodes => nodes.map(node => ({ className: node.className, width: node.getBoundingClientRect().width, scrollWidth: node.scrollWidth, clientWidth: node.clientWidth })).filter(node => node.scrollWidth > node.clientWidth + 1))
      assert.deepEqual(overflowing, [])
      return dimensions
    })
    await run(page, width, 'keyboard-labels', 'Form controls have labels and resolvable description IDs; edit button restores field focus', async () => {
      await scenario(page, 'success')
      await expect(page.getByTestId('recommended-size')).toHaveText('M')
      const problems = await page.locator('input, textarea, select').evaluateAll(nodes => nodes.flatMap(node => {
        const errors = []
        if (!(node.labels?.length || node.getAttribute('aria-label') || node.getAttribute('aria-labelledby'))) errors.push(`${node.id || node.name}: no label`)
        for (const id of (node.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean)) if (!document.getElementById(id)) errors.push(`${node.id}: unresolved description ${id}`)
        return errors
      }))
      assert.deepEqual(problems, [])
      await result(page).getByRole('button', { name: 'Sửa thông tin & tư vấn lại' }).focus()
      await page.keyboard.press('Enter')
      await expect(page.locator('#measure-waist')).toBeFocused()
      const focus = await page.locator('#measure-waist').evaluate(node => ({ outlineStyle: getComputedStyle(node).outlineStyle, outlineWidth: getComputedStyle(node).outlineWidth }))
      assert.notEqual(focus.outlineStyle, 'none')
      return { labelledControls: 'all', focus }
    })
    await run(page, width, 'required-units-result-jump', 'Required semantics, spoken cm units, no-result optional context and keyboard jump to feedback', async () => {
      await scenario(page, 'valid')
      await expect(page.locator('#product-code')).toHaveAttribute('aria-required', 'true')
      await expect(page.locator('#measure-waist')).toHaveAttribute('aria-required', 'true')
      await expect(page.locator('#measure-waist')).toHaveAccessibleName(/Vòng eo \(cm\).*Bắt buộc/)
      await submit(page).click()
      await expect(page.getByTestId('recommended-size')).toHaveText('M')
      await page.getByRole('button', { name: 'Đến kết quả tư vấn', exact: true }).focus()
      await page.keyboard.press('Enter')
      await expect(page.locator('#result-title')).toBeFocused()
      const heading = await page.locator('#result-title').evaluate(node => ({ top: node.getBoundingClientRect().top, bottom: node.getBoundingClientRect().bottom, viewport: window.innerHeight }))
      assert.ok(heading.top >= -1 && heading.bottom <= heading.viewport + 1, JSON.stringify(heading))
      await page.locator('#product-code').selectOption('AO0474')
      await expect(page.locator('#measure-chest')).toHaveAttribute('aria-required', 'false')
      await expect(page.locator('#measure-chest')).toHaveAccessibleName(/Vòng ngực \(cm\).*Tùy chọn/)
      await scenario(page, 'no_results')
      await expect(result(page)).toContainText('Không tìm được sản phẩm phù hợp')
      await expect(page.locator('#product-code')).toHaveAttribute('aria-required', 'false')
      await expect(page.locator('.product-context')).toContainText('Chưa tìm được sản phẩm phù hợp')
      await expect(page.locator('#product-hint')).toContainText('Đã tìm theo yêu cầu')
      return { required: 'strict QUA true; AO reference false; no-result selected product optional', measurementUnitInAccessibleName: 'cm', resultJumpHeading: heading }
    })
    await context.close()
  }
} finally {
  await browser.close()
  const report = { startedAt, completedAt: new Date().toISOString(), baseURL, scope: 'Independent demo with controlled playback of recorded Task 9 sample responses. No live AI/Backend integration acceptance.', browser: 'Microsoft Edge, headless via existing Playwright; reduced motion', viewports: [375, 768, 1440], blockedExternalRequests, pageErrors, checks, total: checks.length, passed: checks.filter(check => check.status === 'PASS').length, failed: checks.filter(check => check.status === 'FAIL').length }
  fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n')
  process.stdout.write(JSON.stringify({ output, total: report.total, passed: report.passed, failed: report.failed, pageErrors: pageErrors.length, blockedExternalRequests: blockedExternalRequests.length }) + '\n')
  if (report.failed || pageErrors.length) process.exitCode = 1
}
