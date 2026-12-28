/* Editable design simulation. No API, model, storage, checkout or live inventory. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const products = window.FOR_HER_PRODUCTS.products;
  const input = $('message-input');
  const viewport = $('transcript');
  const list = $('messages');
  const picker = $('state-picker');
  const MAX = 2000;
  const question = 'Cho mình xem sản phẩm trong bộ dữ liệu mẫu.';
  const explanations = {
    initial: 'Lời chào và câu gợi ý là nội dung đề xuất, chưa phải phản hồi AI đã duyệt.',
    typing: 'Nhập tối đa 2.000 ký tự; Enter gửi, Shift+Enter xuống dòng. Không gửi khi bộ gõ đang hoàn tất ký tự.',
    invalid: 'Nội dung chỉ có khoảng trắng không được gửi; thông báo xuất hiện bằng chữ ngay dưới ô nhập.',
    loading: 'Trạng thái chờ minh họa. Chưa xác nhận cơ chế phát tiến độ từ Task 8 tới giao diện.',
    text: 'Phản hồi chỉ có văn bản là một kết quả hợp lệ, không đồng nghĩa tìm kiếm không có sản phẩm.',
    products: 'Hai bản ghi có nguồn đối chiếu. Không có ảnh hợp lệ; giá và size là dữ liệu mẫu, không phải thông tin bán hàng trực tiếp.',
    empty: 'Minh họa không có kết quả. Tín hiệu tìm kiếm rỗng cần Đức/Lợi xác nhận; không suy từ mảng UI rỗng.',
    clarify: 'Minh họa hỏi thêm đúng phần còn thiếu. Không buộc khách cung cấp màu, ngân sách hoặc số đo trước mọi tìm kiếm.',
    error: 'Mô phỏng không nhận được phản hồi. Giữ câu hỏi để thử lại; khác HTTP 200 fallback có lời đáp dùng được.',
    retry: 'Thử lại dùng lại tin nhắn cũ; không thêm hai bong bóng cùng nội dung.',
    missing: 'DA0837 có mô tả mâu thuẫn mã và màu chưa xác định. Khung thiếu giá riêng chưa gắn sản phẩm; không sửa giá bản ghi thật.',
    long: 'Nội dung dài xuống dòng trong khung; khi đang đọc tin cũ, phản hồi mới không kéo người đọc xuống.',
    closed: 'Thu gọn giữ hội thoại và bản nháp trong bộ nhớ của tab. Tải lại trang sẽ đặt lại; không lưu dài hạn.'
  };

  const API_MODE = true//new URLSearchParams(location.search).get('mode') === 'api';
  const API_URL = 'http://127.0.0.1:8000/v1/ai/orchestrate';
  const CONVERSATION_ID = 'ui-session-' + Date.now();

  let selected = 'products';
  let messages = [];
  let pending = false;
  let failed = null;
  let timer = null;
  let serial = 0;
  let sendCount = 0;
  let composing = false;
  let open = false;
  let unread = false;
  let detailTrigger = null;

  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  };
  function icon(kind) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    node.setAttribute('viewBox', '0 0 24 24');
    node.setAttribute('aria-hidden', 'true');
    const path = document.createElementNS(node.namespaceURI, 'path');
    path.setAttribute('d', kind === 'image' ? 'm3 3 18 18M10.5 3H19a2 2 0 0 1 2 2v8.5M21 21H5a2 2 0 0 1-2-2V5m0 12 5-5 4 4m2-2 7 7M15 7h.01' : 'M12 8v5m0 3v.1M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0');
    node.append(path);
    return node;
  }
  const announce = (text) => { $('announcement').textContent = text; };
  const nearBottom = () => viewport.scrollHeight - viewport.scrollTop - viewport.clientHeight < 56;
  function latest() {
    viewport.scrollTop = viewport.scrollHeight;
    unread = false;
    $('latest').hidden = true;
  }
  function added(follow) {
    if (follow) requestAnimationFrame(latest);
    else { unread = true; $('latest').hidden = false; }
  }
  

function productCard(product, detail = false) {
  const card = el('article', 'product-card');
  card.dataset.productId = String(product.productId ?? '');

  // Khung ảnh sản phẩm
  const image = el('div', 'product-image');

  if (product.imageUrl) {
    const img = el('img');
    img.src = product.imageUrl;
    img.alt = product.imageAlt || product.name || 'Hình ảnh sản phẩm';
    img.loading = 'lazy';
    img.onerror = () => {
      image.replaceChildren(
        icon('image'),
        el('span', '', 'Chưa có ảnh')
      );
    };
    image.append(img);
  } else {
    image.append(
      icon('image'),
      el('span', '', 'Hình ảnh sản phẩm')
    );
  }

  const body = el('div', 'product-body');

  body.append(
    el('h3', 'product-name', product.name || 'Tên sản phẩm'),
    el('p', 'product-code', 'Mã SP: ' + (product.productCode || product.baseCode || 'Đang cập nhật'))
  );

  body.append(
    el(
      'p',
      'product-price',
      product.price != null
        ? new Intl.NumberFormat('vi-VN', {
            style: 'currency',
            currency: product.currency || 'VND',
            maximumFractionDigits: 0
          }).format(product.price)
        : 'Chưa có giá'
    )
  );

  body.append(
    el('p', 'product-meta', product.descriptionExcerpt || 'Mô tả sản phẩm đang được cập nhật'),
    el('p', 'product-meta', product.colors?.length
      ? 'Màu sắc: ' + product.colors.join(' · ')
      : 'Màu sắc: Đang cập nhật'),
    el('p', 'product-meta', product.sizes?.length
      ? 'Kích thước: ' + product.sizes.join(' · ')
      : 'Kích thước: Đang cập nhật')
  );

  if (!detail) {
    const button = el('button', 'secondary-button product-view', 'Xem thông tin');
    button.type = 'button';
    button.addEventListener('click', () => showProduct(product, button));
    body.append(button);

    if (product.productUrl) {
      const link = el('a', 'product-link', 'Xem sản phẩm');
      link.href = product.productUrl;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      body.append(link);
    }
  }

  card.append(image, body);
  return card;
}


  function showProduct(product, trigger) {
    detailTrigger = trigger;
    $('product-detail').replaceChildren(productCard(product, true), el('p', 'detail-note', 'Thông tin thử nghiệm từ bộ mẫu. Size liệt kê không xác nhận còn hàng; màn hình này không thực hiện mua hàng.'));
    $('product-dialog').showModal();
    $('close-detail').focus();
  }
  function notice(title, copy) {
    const box = el('div', 'result-notice');
    const content = el('div');
    content.append(el('h3', '', title), el('p', '', copy));
    box.append(icon('info'), content);
    return box;
  }
  function renderMessage(message) {
    const item = el('li', 'message message-' + message.role);
    item.dataset.messageId = message.id;
    item.append(el('p', 'message-author', message.role === 'user' ? 'Bạn' : 'AI Sales Assistant'));
    item.append(el('p', 'message-text', message.text));
    if (message.delivery) item.append(el('span', 'delivery', message.delivery));
    if (message.productIds) {
      const group = el('div', 'product-list');
      group.setAttribute('aria-label', 'Thông tin sản phẩm mẫu');
      for (const id of message.productIds) group.append(productCard(products.find(p => p.productId === id)));
      item.append(group);
    }
    if (message.kind === 'empty') item.append(notice('Chưa tìm được sản phẩm phù hợp', 'Bạn có thể thay đổi loại sản phẩm hoặc nêu thêm tiêu chí để tiếp tục.'));
    if (message.kind === 'clarify') {
      const actions = el('div', 'clarifying-actions');
      for (const copy of ['Mình muốn xem áo.', 'Mình muốn xem váy/đầm.']) {
        const button = el('button', '', copy);
        button.type = 'button';
        button.addEventListener('click', () => setDraft(copy, true));
        actions.append(button);
      }
      item.append(actions);
    }
    if (message.kind === 'missing') item.append(notice('Khung chờ dữ liệu · chưa gắn sản phẩm', 'Chưa có tên, ảnh và giá để hiển thị. Khi thiếu giá, giao diện sẽ ghi “Chưa có giá”, không thay bằng 0 đồng.'));
    return item;
  }
  function renderMessages() { list.replaceChildren(...messages.map(renderMessage)); }
  function push(message, follow = nearBottom()) {
    messages.push(message);
    list.append(renderMessage(message));
    added(follow);
  }
  function setDraft(text, focus = false) {
    input.value = text;
    validate(false);
    if (focus) input.focus();
  }
  function validate(showBlank = false) {
    const length = [...input.value].length;
    const invalid = length > MAX || (showBlank && !input.value.trim());
    $('validation').textContent = length > MAX ? 'Vui lòng rút gọn còn tối đa 2.000 ký tự.' : invalid ? 'Vui lòng nhập nội dung trước khi gửi.' : '';
    input.setAttribute('aria-invalid', String(invalid));
    input.closest('.composer-field').classList.toggle('invalid', invalid);
    $('send').disabled = pending || !input.value.trim() || length > MAX;
    $('character-count').textContent = length > 1500 ? length.toLocaleString('vi-VN') + '/2.000' : '';
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 120) + 'px';
    return !invalid && Boolean(input.value.trim());
  }
  function updatePending(copy = 'Đang xử lý câu hỏi…') {
    $('processing').hidden = !pending;
    $('processing-copy').textContent = copy;
    $('processing').setAttribute('aria-busy', String(pending));
    $('retry-send').disabled = pending;
    validate(false);
  }
  function setOpen(value, focus = true) {
    open = value;
    $('chat-panel').hidden = !value;
    $('open-chat').hidden = value;
    $('open-chat').setAttribute('aria-expanded', String(value));
    if (focus) (value ? input : $('open-chat')).focus();
  }
 
  function welcome() {
    const box = el('div', 'welcome');

    const brand = el('div', 'welcome-brand', 'FOR HER FASHION');
    const title = el('h3', '', 'Xin chào chị!');

    const intro = el(
      'p',
      '',
      'Em là trợ lý tư vấn của For Her Fashion. Em có thể giúp chị tìm trang phục, chọn size và tìm hiểu thông tin sản phẩm.'
    );

    const sectionTitle = el(
      'p',
      'welcome-section-title',
      'HÔM NAY CHỊ MUỐN TÌM HIỂU?'
    );

    const suggestions = [
      ['⌕', 'Tìm kiếm sản phẩm', 'Mình muốn tìm một mẫu váy.'],
      ['♡', 'Tư vấn chọn size', 'Mình cần tư vấn chọn size.'],
      ['₫', 'Thông tin giá sản phẩm', 'Mình muốn hỏi về giá sản phẩm.'],
      ['⌑', 'Hỗ trợ đơn hàng', 'Mình muốn kiểm tra đơn hàng.']
    ];

    const options = el('div', 'welcome-options');

    for (const [symbol, label, copy] of suggestions) {
      const button = el('button', 'welcome-option');

      const icon = el('span', 'welcome-option-icon', symbol);
      const text = el('span', 'welcome-option-text', label);
      const arrow = el('span', 'welcome-option-arrow', '›');

      button.append(icon, text, arrow);
      button.type = 'button';
      button.addEventListener('click', () => {
        setDraft(copy, true);
        send();
      })

      options.append(button);
    }

    const footnote = el(
      'p',
      'welcome-footnote',
      'Trợ lý AI · Đồng hành cùng chị trong hành trình chọn trang phục.'
    );

    box.append(
      brand,
      title,
      intro,
      sectionTitle,
      options,
      footnote
    );

    $('welcome').replaceChildren(box);
  }

  function response(kind) {
    const id = 'a-' + ++serial;
    if (kind === 'text') return { id, role: 'assistant', text: 'Bạn có thể tiếp tục hỏi về sản phẩm hoặc thay đổi tiêu chí bạn muốn tìm.' };
    if (kind === 'empty') return { id, role: 'assistant', text: 'Chưa có sản phẩm phù hợp với tiêu chí trong tình huống minh họa này.', kind: 'empty' };
    if (kind === 'clarify') return { id, role: 'assistant', text: 'Bạn muốn tìm loại sản phẩm nào?', kind: 'clarify' };
    if (kind === 'missing') return { id, role: 'assistant', text: 'Một số thông tin trong bộ mẫu cần được xác nhận. Các trường chưa rõ được ghi trực tiếp trên thẻ.', productIds: [18], kind: 'missing' };
    return { id, role: 'assistant', text: 'Bạn có thể xem thông tin hai sản phẩm trong bộ mẫu bên dưới.', productIds: [2, 18] };
  }
  
  async function send(retry = false) {
    if (pending || composing) return;
    if (!retry && !validate(true)) return;
    if (!retry && failed && input.value.trim() === failed.text) retry = true;

    const request = retry
      ? failed
      : { id: 'u-' + ++serial, role: 'user', text: input.value.trim() };

    if (!request) return;

    const draftAtSend = input.value;

    if (!retry) {
      $('welcome').replaceChildren();
      push(request);
    } else {
      const old = messages.find(m => m.id === request.id);
      if (old) delete old.delivery;

      const priorScroll = viewport.scrollTop;
      renderMessages();
      viewport.scrollTop = priorScroll;
    }

    failed = null;
    $('request-error').hidden = true;
    pending = true;
    sendCount++;
    updatePending(retry ? 'Đang thử lại câu hỏi…' : 'Đang xử lý câu hỏi…');
    announce(retry ? 'Đang thử lại tin nhắn.' : 'Đã gửi. Đang chờ phản hồi.');

    // Chế độ gọi AI Service thật
    if (API_MODE) {
      const requestId = 'ui-' + Date.now() + '-' + sendCount;

      const history = messages
        .filter(message => message.id !== request.id)
        .filter(message => ['user', 'assistant'].includes(message.role))
        .slice(-6)
        .map(message => ({
          role: message.role,
          content: message.text
        }));

      try {
        const response = await fetch(API_URL, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Request-ID': requestId
          },
          body: JSON.stringify({
            request_id: requestId,
            conversation_id: CONVERSATION_ID,
            message: request.text,
            history,
            context: {}
          })
        });

        const data = await response.json();

        if (!response.ok) {
          throw new Error(
            data.detail?.message ||
            data.detail ||
            data.error?.message ||
            'AI Service trả về HTTP ' + response.status
          );
        }

        if (!data.reply_text || typeof data.reply_text !== 'string') {
          throw new Error('Phản hồi API không có reply_text hợp lệ.');
        }

        const follow = nearBottom();

        pending = false;
        updatePending();

        push({
          id: 'a-' + ++serial,
          role: 'assistant',
          text: data.reply_text
        }, follow);

        if (input.value === draftAtSend) setDraft('');

        announce('AI Service đã phản hồi. Intent: ' + (data.intent || 'chưa xác định'));

      } catch (error) {
        pending = false;
        failed = request;
        request.delivery = 'Chưa nhận được phản hồi từ AI Service.';

        renderMessages();
        $('request-error').hidden = false;
        updatePending();

        announce('Gửi tin nhắn thất bại. Bạn có thể thử lại.');

        console.error('[AI Service]', error);
      }

      return;
    }

    // Giữ nguyên chế độ mockup phục vụ review giao diện
    const resultKind = ['text', 'empty', 'clarify', 'missing'].includes(selected)
      ? selected
      : 'products';

    timer = setTimeout(() => {
      timer = null;
      const follow = nearBottom();
      pending = false;
      updatePending();
      push(response(resultKind), follow);

      if (input.value === draftAtSend) setDraft('');

      announce('Đã có phản hồi mẫu.');
    }, 700);
  }

  function setState(state, resetCounter = false) {
    clearTimeout(timer);
    timer = null;
    selected = explanations[state] ? state : 'products';
    picker.value = selected;
    $('state-explanation').textContent = explanations[selected];
    messages = [];
    serial = 0;
    if (resetCounter) sendCount = 0;
    pending = false;
    failed = null;
    unread = false;
    composing = false;
    $('latest').hidden = true;
    $('request-error').hidden = true;
    $('welcome').replaceChildren();
    if ($('product-dialog').open) $('product-dialog').close();
    setOpen(true, false);
    setDraft('');
    if (['initial', 'typing', 'invalid'].includes(selected)) {
      welcome();
      if (selected === 'typing') setDraft('Cho mình xem sản phẩm trong bộ mẫu.');
      if (selected === 'invalid') { setDraft('   '); validate(true); }
    } else {
      messages.push({ id: 'u-' + ++serial, role: 'user', text: selected === 'clarify' ? 'Mình muốn tìm đồ.' : question });
      if (['loading', 'retry'].includes(selected)) pending = true;
      else if (selected === 'error') {
        messages[0].delivery = 'Chưa nhận được phản hồi';
        failed = { ...messages[0] };
        $('request-error').hidden = false;
        setDraft(question);
      } else if (selected === 'long') {
        for (let i = 0; i < 10; i++) {
          messages.push({ id: 'a-' + ++serial, role: 'assistant', text: 'Nội dung minh họa bố cục dài: bạn có thể đọc lại các trao đổi trước, thay đổi tiêu chí và tiếp tục đặt câu hỏi. Đoạn chữ này chỉ dùng kiểm tra xuống dòng, không phải tư vấn sản phẩm đã được xác nhận.' });
          messages.push({ id: 'u-' + ++serial, role: 'user', text: 'Mình đang đọc lại thông tin đã trao đổi.\nNội dung nhiều dòng vẫn cần nằm gọn trong khung.' });
        }
      } else messages.push(response(selected));
    }
    renderMessages();
    updatePending(selected === 'retry' ? 'Đang thử lại câu hỏi…' : 'Đang xử lý câu hỏi…');
    if (selected === 'invalid') validate(true);
    requestAnimationFrame(() => { viewport.scrollTop = 0; });
    if (selected === 'closed') setOpen(false, false);
  }
  input.addEventListener('input', () => validate(false));
  input.addEventListener('compositionstart', () => { composing = true; });
  input.addEventListener('compositionend', () => { composing = false; });
  input.addEventListener('keydown', event => {
    if (event.key === 'Enter' && !event.shiftKey) {
      if (composing || event.isComposing || event.keyCode === 229) return;
      event.preventDefault(); send();
    }
  });
  $('composer').addEventListener('submit', event => { event.preventDefault(); send(); });
  $('retry-send').addEventListener('click', () => send(true));
  picker.addEventListener('change', () => setState(picker.value));
  $('reset-mockup').addEventListener('click', () => setState('initial', true));
  $('latest').addEventListener('click', latest);
  viewport.addEventListener('scroll', () => { if (nearBottom()) { unread = false; $('latest').hidden = true; } });
  $('close-chat').addEventListener('click', () => setOpen(false));
  $('open-chat').addEventListener('click', () => setOpen(true));
  $('close-detail').addEventListener('click', () => $('product-dialog').close());
  $('product-dialog').addEventListener('close', () => { if (detailTrigger?.isConnected) detailTrigger.focus(); });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && open && !$('product-dialog').open && !composing) { event.preventDefault(); setOpen(false); }
  });
  function fitVisibleViewport() {
    const view = window.visualViewport;
    document.documentElement.style.setProperty('--visible-height', (view?.height || window.innerHeight) + 'px');
    document.documentElement.style.setProperty('--visible-top', (view?.offsetTop || 0) + 'px');
  }
  window.visualViewport?.addEventListener('resize', fitVisibleViewport);
  window.visualViewport?.addEventListener('scroll', fitVisibleViewport);
  window.addEventListener('resize', fitVisibleViewport);
  fitVisibleViewport();

  // Khởi tạo chatbot với hội thoại trống
  welcome();
  renderMessages();
  updatePending();

  //setState(new URLSearchParams(location.search).get('state') || 'products', true);
  setOpen(false, false);
  // Read-only observability for local mockup checks; this is not an API contract.
  window.__UI_MOCKUP__ = Object.freeze({ snapshot: () => ({ selected, pending, failedId: failed?.id || null, open, unread, sendCount, messages: messages.map(m => ({ ...m })) }) });
})();
