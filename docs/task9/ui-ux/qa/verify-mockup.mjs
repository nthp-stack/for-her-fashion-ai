// Local evidence for the editable mockup only. Uses existing Playwright; no install.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const base = path.dirname(here);
const modulePath = process.env.PLAYWRIGHT_MODULE || 'D:/AI FOR HER/Task8.2/ai-sales-assistant/demo/node_modules/playwright/index.mjs';
const { chromium } = await import(pathToFileURL(modulePath).href);
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const checks = [];
const screenshots = [];
const errors = [];
const network = [];
const source = JSON.parse(await fs.readFile(path.join(base, 'sources/selected-products.json'), 'utf8'));
const captureStates = ['initial', 'products', 'loading', 'empty', 'error', 'clarify', 'missing'];
const allStates = [...captureStates, 'typing', 'invalid', 'text', 'retry', 'long', 'closed'];
await fs.mkdir(path.join(base, 'mockups/png'), { recursive: true });
const assert = (condition, description, width, detail = null) => {
  checks.push({ description, width, pass: Boolean(condition), detail });
};
let fatal = null;
try {
  for (const width of [375, 768, 1440]) {
    const height = width === 375 ? 812 : width === 768 ? 1024 : 1000;
    const page = await browser.newPage({ viewport: { width, height }, reducedMotion: 'reduce' });
    page.on('pageerror', error => errors.push({ width, message: error.message }));
    page.on('request', request => { if (/^https?:/.test(request.url())) network.push(request.url()); });
    const url = pathToFileURL(path.join(base, 'mockups/index.html')).href;
    await page.goto(url);
    await page.waitForFunction(() => window.__UI_MOCKUP__);
    const state = async name => {
      await page.selectOption('#state-picker', name);
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    };
    const snapshot = () => page.evaluate(() => window.__UI_MOCKUP__.snapshot());
    for (const name of allStates) {
      await state(name);
      const geometry = await page.evaluate(() => {
        const panel = document.getElementById('chat-panel').getBoundingClientRect();
        const composer = document.getElementById('composer').getBoundingClientRect();
        const transcript = document.getElementById('transcript');
        const visibleButtons = [...document.querySelectorAll('button')].filter(b => b.getClientRects().length);
        return { horizontalOverflow: document.documentElement.scrollWidth > innerWidth + 1,
          composerInPanel: !panel.height || composer.bottom <= panel.bottom + 1,
          composerOnScreen: !panel.height || composer.bottom <= innerHeight + 1,
          scrollArea: transcript.clientHeight,
          smallTargets: visibleButtons.filter(b => b.getBoundingClientRect().height < 43).map(b => b.textContent.trim()) };
      });
      assert(!geometry.horizontalOverflow && geometry.composerInPanel && geometry.composerOnScreen && geometry.smallTargets.length === 0,
        `Bố cục và vùng bấm: ${name}`, width, geometry);
      if (captureStates.includes(name)) {
        const filename = `${width}-${name}.png`;
        await page.screenshot({ path: path.join(base, 'mockups/png', filename), fullPage: true });
        screenshots.push({ file: `mockups/png/${filename}`, width, height, state: name });
      }
    }
    await state('products');
    const cards = await page.locator('.message-list .product-card').evaluateAll(nodes => nodes.map(n => ({ id: Number(n.dataset.productId), text: n.textContent })));
    assert(cards.length === 2 && source.products.every(p => cards.some(c => c.id === p.productId && c.text.includes(p.name) && c.text.includes(p.baseCode))), 'Hai sản phẩm khớp tên/mã nguồn', width);
    assert(await page.locator('img').count() === 0 && await page.locator('.message-list .image-placeholder').count() === 2, 'Chưa có ảnh: dùng placeholder, không tải ảnh khác', width);
    assert(await page.getByText('Mô tả đang chờ xác nhận', { exact: true }).count() === 1, 'Ẩn mô tả DA0837 mâu thuẫn', width);
    await page.locator('.product-view').first().click();
    assert(await page.locator('#product-dialog').evaluate(n => n.open), 'Xem thông tin mở dialog chỉ đọc', width);
    await page.keyboard.press('Escape');
    assert(await page.locator('.product-view').first().evaluate(n => n === document.activeElement), 'Đóng dialog trả focus về nút xem', width);
    await page.click('#close-chat');
    assert(!(await snapshot()).open && await page.locator('#open-chat').evaluate(n => n === document.activeElement), 'Thu gọn và trả focus launcher', width);
    await page.keyboard.press('Enter');
    assert((await snapshot()).open && (await snapshot()).messages.length === 2, 'Mở lại bằng bàn phím giữ hội thoại', width);
    await state('initial');
    await page.locator('#message-input').fill('   ');
    await page.locator('#message-input').press('Enter');
    assert((await snapshot()).messages.length === 0 && await page.locator('#send').isDisabled(), 'Chặn nội dung trắng', width);
    await page.locator('#message-input').fill('Kiểm tra xuống dòng');
    await page.locator('#message-input').press('Shift+Enter');
    assert((await snapshot()).sendCount === 0 && (await page.inputValue('#message-input')).includes('\n'), 'Shift+Enter chỉ xuống dòng', width);
    await page.locator('#message-input').dispatchEvent('compositionstart');
    await page.locator('#message-input').dispatchEvent('keydown', { key: 'Enter', isComposing: true });
    assert((await snapshot()).sendCount === 0, 'IME đang nhập: Enter không gửi', width);
    await page.locator('#message-input').dispatchEvent('compositionend');
    await page.locator('#message-input').fill('Kiểm tra gửi bằng Enter');
    await page.locator('#message-input').press('Enter');
    await page.locator('#message-input').press('Enter');
    assert((await snapshot()).sendCount === 1 && (await snapshot()).pending, 'Chặn yêu cầu trùng trong khi chờ', width);
    await page.locator('#message-input').fill('Bản nháp tiếp theo');
    await page.waitForTimeout(820);
    assert((await snapshot()).messages.length === 2 && await page.inputValue('#message-input') === 'Bản nháp tiếp theo', 'Có phản hồi, giữ bản nháp sửa trong khi chờ', width);
    await page.click('#close-chat');
    await page.click('#open-chat');
    assert(await page.inputValue('#message-input') === 'Bản nháp tiếp theo', 'Đóng/mở giữ bản nháp trong phiên tab', width);
    await state('error');
    const original = await snapshot();
    const failedDraft = await page.inputValue('#message-input');
    await page.click('#retry-send');
    await page.waitForTimeout(820);
    const retried = await snapshot();
    assert(Boolean(failedDraft.trim()) && retried.messages.filter(m => m.role === 'user').length === 1 && retried.messages[0].id === original.messages[0].id && !retried.pending,
      'Thử lại giữ câu hỏi và ID, không nhân đôi tin người dùng', width);
    await state('text');
    assert(await page.locator('#messages .product-card').count() === 0 && await page.locator('#messages .result-notice').count() === 0, 'Văn bản không sản phẩm khác tìm kiếm rỗng', width);
    await state('empty');
    assert(await page.getByRole('heading', { name: 'Chưa tìm được sản phẩm phù hợp' }).count() === 1, 'Tìm kiếm rỗng có thông báo riêng', width);
    await state('clarify');
    await page.locator('.clarifying-actions button').first().click();
    assert((await page.inputValue('#message-input')).includes('áo') && !(await snapshot()).pending, 'Gợi ý hỏi thêm điền bản nháp có thể sửa', width);
    await state('long');
    await page.locator('#message-input').fill('x'.repeat(2001));
    assert(await page.locator('#send').isDisabled() && await page.locator('#message-input').getAttribute('aria-invalid') === 'true', 'Chặn trên 2.000 ký tự', width);
    await page.locator('#message-input').fill('Kiểm tra đọc tin cũ');
    await page.click('#send');
    await page.locator('#transcript').evaluate(n => { n.scrollTop = 0; });
    await page.waitForTimeout(820);
    assert(await page.locator('#transcript').evaluate(n => n.scrollTop < 2) && await page.locator('#latest').isVisible(), 'Tin mới không kéo người đang đọc tin cũ', width);
    await page.click('#latest');
    assert(await page.locator('#transcript').evaluate(n => n.scrollHeight - n.scrollTop - n.clientHeight < 2), 'Nút đến phản hồi mới cuộn đúng cuối', width);
    if (width === 375) {
      await page.setViewportSize({ width: 375, height: 450 });
      await state('typing');
      assert(await page.locator('#composer').evaluate(n => n.getBoundingClientRect().bottom <= innerHeight + 1), 'Mô phỏng viewport co: composer còn nhìn thấy', width);
    }
    await page.close();
  }
  assert(errors.length === 0, 'Không có lỗi JavaScript trong lần chạy', 'all', errors);
  assert(network.length === 0, 'Không gọi HTTP/API/dịch vụ ngoài trong mockup', 'all', network);
} catch (error) { fatal = error.stack; }
await fs.writeFile(path.join(here, 'observations.json'), JSON.stringify({
  executedAt: new Date().toISOString(), timezone: 'UTC+7 (Việt Nam)',
  scope: 'Tự kiểm tra HTML/CSS/JS mockup; không xác minh AI Service, API, thiết bị thật hoặc review nhóm.',
  browser: 'Microsoft Edge headless (Playwright)', browserVersion: browser.version(),
  checks, screenshots, pageErrors: errors, httpRequests: network, fatal,
  passed: checks.filter(c => c.pass).length, failed: checks.filter(c => !c.pass).length,
  limitations: ['Không thử bàn phím iOS/Android thực tế hoặc safe area phần cứng.', 'Không thử trình đọc màn hình thực tế.', 'Không gọi pipeline/API; lời thoại và chuyển trạng thái là mô phỏng có kiểm soát.']
}, null, 2) + '\n');
await browser.close();
console.log(JSON.stringify({ passed: checks.filter(c => c.pass).length, failed: checks.filter(c => !c.pass).length, screenshots: screenshots.length, fatal }, null, 2));
if (fatal || checks.some(c => !c.pass)) process.exitCode = 1;
