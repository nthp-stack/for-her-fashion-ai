import dressImage from '../assets/dress.svg'
import blazerImage from '../assets/blazer.svg'
import skirtImage from '../assets/skirt.svg'
export { createTask8MockAdapter, createMockActions, TASK8_SCENARIOS } from './task8'
export type { Task8MockScenario } from './task8'

import {
  MAX_HISTORY_TURNS,
  MAX_MESSAGE_CODE_POINTS,
  type ChatAdapter,
  type ChatRequest,
  type ChatResponse,
  type ProductSuggestion,
  type UiError,
} from '../types/chat';

export type MockScenario =
  | 'auto'
  | 'products'
  | 'single'
  | 'text_only'
  | 'empty'
  | 'product_error'
  | 'network_error'
  | 'timeout'
  | 'partial'
  | 'long_reply'
  | 'fallback'
  | 'slow';

export const SCENARIOS: { value: MockScenario; label: string }[] = [
  { value: 'auto', label: 'Tự nhận diện câu hỏi' },
  { value: 'products', label: 'Gợi ý nhiều sản phẩm' },
  { value: 'single', label: 'Gợi ý một sản phẩm' },
  { value: 'text_only', label: 'Chỉ trả lời bằng chữ' },
  { value: 'empty', label: 'Không có mẫu phù hợp' },
  { value: 'product_error', label: 'Lỗi tải phần sản phẩm' },
  { value: 'network_error', label: 'Lỗi mạng, thử lại thành công' },
  { value: 'timeout', label: 'Hết thời gian, thử lại thành công' },
  { value: 'partial', label: 'Thiếu ảnh, giá và mô tả' },
  { value: 'long_reply', label: 'Phản hồi và tên dài' },
  { value: 'fallback', label: 'Phản hồi dự phòng' },
  { value: 'slow', label: 'Phản hồi chậm' },
];

/** Original synthetic fixtures, not live For Her Fashion products or prices. */
const BASE_PRODUCTS: ProductSuggestion[] = [
  {
    id: 'demo-01',
    name: 'Đầm liền tay ngắn',
    imageUrl: dressImage,
    imageAlt: 'Minh họa đầm liền tay ngắn màu xanh xám',
    currency: 'VND',
    price: 690_000,
    description: 'Mẫu minh họa dáng liền, tay ngắn và đường nhấn nhẹ ở eo. Thông tin và giá chỉ dùng trong bản demo.',
    colors: ['Xanh xám'],
    sizes: ['S', 'M', 'L'],
  },
  {
    id: 'demo-02',
    name: 'Blazer dáng suông',
    imageUrl: blazerImage,
    imageAlt: 'Minh họa blazer dáng suông màu nâu trầm',
    currency: 'VND',
    price: 890_000,
    description: 'Mẫu minh họa áo khoác dáng suông, cổ ve và hai túi phía trước. Thông tin và giá chỉ dùng trong bản demo.',
    colors: ['Nâu trầm'],
    sizes: ['S', 'M', 'L'],
  },
  {
    id: 'demo-03',
    name: 'Chân váy chữ A',
    imageUrl: skirtImage,
    imageAlt: 'Minh họa chân váy chữ A màu mận nhạt',
    currency: 'VND',
    price: 490_000,
    description: 'Mẫu minh họa chân váy chữ A với đường xếp nhẹ. Thông tin và giá chỉ dùng trong bản demo.',
    colors: ['Mận nhạt'],
    sizes: ['S', 'M', 'L'],
  },
];

const PARTIAL_PRODUCTS: ProductSuggestion[] = [
  {
    id: 'demo-partial-01',
    name: 'Đầm minh họa dáng suông với tên sản phẩm rất dài để kiểm tra cách xuống dòng trên màn hình nhỏ và trong cửa sổ chi tiết',
    imageUrl: null,
    imageAlt: 'Minh họa sản phẩm hiện chưa được cung cấp',
    currency: 'VND',
    price: null,
    description: null,
  },
  {
    id: 'demo-partial-02',
    name: 'Blazer minh họa có ảnh không tải được',
    imageUrl: 'data:image/svg+xml,invalid',
    imageAlt: 'Minh họa blazer dùng để kiểm tra khi tải ảnh thất bại',
    currency: 'VND',
    price: 890_000,
    description: 'Mẫu giả lập cố ý dùng ảnh SVG hỏng để kiểm tra giao diện dự phòng.',
  },
];

/** Includes edge-case fixtures so local detail lookup can resolve every card ID. */
export const MOCK_PRODUCTS: ProductSuggestion[] = [...BASE_PRODUCTS, ...PARTIAL_PRODUCTS];

type AutoOutcome = 'products' | 'text_only' | 'need_more_info' | 'out_of_scope' | 'order_guard';
interface RequestSnapshot {
  scenario: MockScenario;
  autoOutcome: AutoOutcome;
  delayMs: number;
}

function normalizeVietnamese(value: string): string {
  return value.toLowerCase().replace(/đ/g, 'd').normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ').trim();
}

function autoOutcome(message: string): AutoOutcome {
  const text = normalizeVietnamese(message);
  if (text.includes('may giat')) return 'out_of_scope';
  if (/(dat hang|chot don|len don|tao don|them (vao )?gio|gio hang|thanh toan)/.test(text)) return 'order_guard';
  if (text.includes('ngan sach')) return 'need_more_info';
  if (text.includes('phoi do')) return 'text_only';
  return 'products';
}

function publicError(code: UiError['code'], message: string, requestId: string, retryable: boolean): UiError {
  return { code, message, requestId, retryable };
}

function cancelled(requestId: string): UiError {
  return publicError('CANCELLED', 'Đã dừng chờ phản hồi.', requestId, false);
}

/** The abort listener is removed on both completion and cancellation. */
function waitForMock(delayMs: number, signal: AbortSignal, requestId: string): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal.aborted) {
      reject(cancelled(requestId));
      return;
    }
    let timer: ReturnType<typeof setTimeout>;
    const onAbort = () => {
      clearTimeout(timer);
      signal.removeEventListener('abort', onAbort);
      reject(cancelled(requestId));
    };
    signal.addEventListener('abort', onAbort, { once: true });
    timer = setTimeout(() => {
      signal.removeEventListener('abort', onAbort);
      resolve();
    }, delayMs);
    if (signal.aborted) onAbort();
  });
}

function cloneProduct(product: ProductSuggestion): ProductSuggestion {
  return {
    ...product,
    ...(product.colors ? { colors: [...product.colors] } : {}),
    ...(product.sizes ? { sizes: [...product.sizes] } : {}),
  };
}

function cloneResponse(response: ChatResponse): ChatResponse {
  return {
    ...response,
    products: response.products.map(cloneProduct),
    ...(response.quickReplies ? { quickReplies: [...response.quickReplies] } : {}),
    ...(response.error ? { error: { ...response.error } } : {}),
  };
}

function responseFor(requestId: string, snapshot: RequestSnapshot): ChatResponse {
  const base: ChatResponse = {
    requestId,
    replyText: 'Bạn có thể tham khảo hai mẫu minh họa dưới đây. Chọn “Xem sản phẩm” để gọi thao tác xem chi tiết của website.',
    products: MOCK_PRODUCTS.slice(0, 2).map(cloneProduct),
    productResult: 'found',
    status: 'success',
    handoff: false,
    quickReplies: ['Phối đồ đi làm', 'Tìm mẫu theo ngân sách'],
  };
  const scenario = snapshot.scenario === 'auto' ? snapshot.autoOutcome : snapshot.scenario;
  switch (scenario) {
    case 'single':
      return { ...base, replyText: 'Đây là một mẫu minh họa để bạn tham khảo. Bạn có thể mở chi tiết để xem ảnh, giá demo và mô tả.', products: [cloneProduct(MOCK_PRODUCTS[0]!)] };
    case 'text_only':
      return {
        ...base,
        replyText: 'Bạn có thể thử phối một chiếc đầm dáng đơn giản cùng blazer để tạo tổng thể gọn gàng. Chọn một tông màu chính và giữ các phụ kiện tiết chế sẽ giúp trang phục dễ kết hợp hơn. Bạn muốn hướng tới phong cách đi làm hay dạo phố?',
        products: [],
        productResult: 'not_requested',
        quickReplies: ['Gợi ý mẫu đi làm', 'Xem mẫu dạo phố'],
      };
    case 'need_more_info':
      return {
        ...base,
        replyText: 'Bạn muốn tìm đầm, áo khoác hay chân váy, và khoảng ngân sách bạn dự định là bao nhiêu? Thêm một chút thông tin sẽ giúp phần gợi ý sát nhu cầu hơn.',
        products: [],
        productResult: 'not_requested',
        status: 'need_more_info',
        quickReplies: ['Gợi ý đầm', 'Gợi ý blazer'],
      };
    case 'out_of_scope':
      return {
        ...base,
        replyText: 'Câu hỏi này nằm ngoài phạm vi tư vấn thời trang của bản demo. Bạn có thể hỏi về trang phục hoặc xem các mẫu minh họa.',
        products: [],
        productResult: 'not_requested',
        status: 'out_of_scope',
        quickReplies: ['Xem mẫu minh họa', 'Phối đồ đi làm'],
      };
    case 'order_guard':
      return {
        ...base,
        replyText: 'Bản demo hiện hỗ trợ hội thoại và xem thông tin sản phẩm minh họa. Chức năng giỏ hàng, tạo đơn và thanh toán chưa được kết nối. Bạn có thể tiếp tục xem mẫu để tham khảo.',
        products: [],
        productResult: 'not_requested',
        status: 'rejected',
        quickReplies: ['Xem mẫu minh họa'],
      };
    case 'empty':
      return {
        ...base,
        replyText: 'Chưa có mẫu phù hợp với yêu cầu này trong bộ dữ liệu minh họa. Bạn có thể đổi kiểu trang phục hoặc mô tả thêm màu bạn muốn tìm.',
        products: [],
        productResult: 'empty',
        quickReplies: ['Xem mẫu khác', 'Gợi ý trang phục đi làm'],
      };
    case 'product_error':
      return {
        ...base,
        replyText: 'Mình đã nhận yêu cầu của bạn, nhưng phần thông tin sản phẩm hiện chưa tải được. Bạn vẫn có thể tiếp tục hội thoại hoặc đổi câu hỏi để thử một gợi ý khác.',
        products: [],
        productResult: 'error',
      };
    case 'partial':
      return {
        ...base,
        replyText: 'Hai thẻ dưới đây minh họa trường hợp nguồn dữ liệu còn thiếu hoặc ảnh tải thất bại. Thông tin chưa có sẽ được để rõ, không tự bổ sung giá hay mô tả.',
        products: PARTIAL_PRODUCTS.map(cloneProduct),
      };
    case 'long_reply':
      return {
        ...base,
        replyText: [
          'Để chọn một bộ trang phục dễ dùng, bạn có thể bắt đầu bằng hoàn cảnh mặc: đi làm, gặp bạn bè hay một buổi gặp gỡ trang trọng. Điều này giúp thu hẹp lựa chọn về phom dáng và mức độ thoải mái mà bạn mong muốn.',
          'Tiếp theo, hãy cân nhắc những món bạn đã có trong tủ đồ. Một mẫu dễ kết hợp cùng giày và áo khoác hiện tại thường tạo ra nhiều cách mặc hơn. Bạn có thể chọn một màu chủ đạo rồi bổ sung sắc độ nhẹ hơn để tổng thể có điểm nhấn vừa đủ.',
          'Với ví dụ minh họa bên dưới, hình ảnh được vẽ riêng cho bản demo. Mô tả, màu và giá hiển thị là dữ liệu giả lập để kiểm tra trải nghiệm giao diện, không phải danh mục sản phẩm đang bán. Nút xem sản phẩm gọi callback do website cung cấp.',
          'Nếu bạn muốn tư vấn cụ thể hơn, hãy cho biết loại trang phục đang tìm và phong cách bạn thích. Thông tin về số đo hoặc độ vừa cần được đối chiếu bằng bảng size đã xác thực; bản demo này không tự kết luận kích cỡ từ mô tả chung.',
          'Bạn cũng có thể tiếp tục hỏi trong khi giữ nguyên cuộc hội thoại. Khi cuộn lên đọc phần trước, phản hồi mới nên xuất hiện mà không làm mất vị trí đang xem. Đây là một đoạn trả lời dài để bạn kiểm tra xuống dòng, cuộn nội dung và cách hiển thị thẻ trên màn hình nhỏ.',
        ].join('\n\n'),
        products: [{ ...cloneProduct(MOCK_PRODUCTS[0]!), name: 'Đầm minh họa tay ngắn dáng liền với tên sản phẩm dài dành cho việc kiểm tra xuống dòng và chiều cao thẻ' }],
      };
    case 'fallback':
      return {
        ...base,
        replyText: 'Phần trả lời tự động đang tạm gián đoạn. Bạn vẫn có thể xem mẫu minh họa có sẵn dưới đây và tiếp tục câu hỏi sau.',
        products: [cloneProduct(MOCK_PRODUCTS[0]!)],
        status: 'fallback',
        handoff: false,
        error: publicError('SERVICE_UNAVAILABLE', 'Đang hiển thị phản hồi dự phòng từ dữ liệu demo.', requestId, false),
      };
    default:
      return base;
  }
}

/**
 * No HTTP, external AI, secrets or browser persistence.
 * Each request ID keeps its original scenario/delay; successful replays are cached.
 */
export function createMockAdapter(getScenario: () => MockScenario, getDelay: () => number): ChatAdapter {
  const snapshots = new Map<string, RequestSnapshot>();
  const attempts = new Map<string, number>();
  const successes = new Map<string, ChatResponse>();

  return {
    async send(request: ChatRequest, { signal }): Promise<ChatResponse> {
      if (signal.aborted) throw cancelled(request.requestId);
      if (!request.message.trim() || Array.from(request.message).length > MAX_MESSAGE_CODE_POINTS || request.history.length > MAX_HISTORY_TURNS) {
        throw publicError('INVALID_MESSAGE', 'Vui lòng nhập câu hỏi tối đa 2.000 ký tự và gửi kèm tối đa 6 lượt hội thoại gần nhất.', request.requestId, false);
      }
      const replay = successes.get(request.requestId);
      if (replay) return cloneResponse(replay);

      let snapshot = snapshots.get(request.requestId);
      if (!snapshot) {
        const scenario = getScenario();
        const configured = getDelay();
        const delayMs = Number.isFinite(configured) ? Math.min(30_000, Math.max(0, configured)) : 650;
        snapshot = { scenario, autoOutcome: autoOutcome(request.message), delayMs: scenario === 'slow' ? Math.max(2_400, delayMs) : delayMs };
        snapshots.set(request.requestId, snapshot);
      }
      await waitForMock(snapshot.delayMs, signal, request.requestId);
      if (signal.aborted) throw cancelled(request.requestId);

      const attempt = (attempts.get(request.requestId) ?? 0) + 1;
      attempts.set(request.requestId, attempt);
      if (attempt === 1 && snapshot.scenario === 'network_error') {
        throw publicError('NETWORK_ERROR', 'Chưa kết nối được với bản demo. Bạn có thể thử lại câu hỏi này.', request.requestId, true);
      }
      if (attempt === 1 && snapshot.scenario === 'timeout') {
        throw publicError('TIMEOUT', 'Đã hết thời gian chờ phản hồi mô phỏng. Bạn có thể thử lại câu hỏi này.', request.requestId, true);
      }
      const effectiveSnapshot = snapshot.scenario === 'product_error' && attempt > 1
        ? { ...snapshot, scenario: 'products' as const }
        : snapshot;
      const response = responseFor(request.requestId, effectiveSnapshot);
      // A usable text response with failed product loading is not a cached success.
      // Retrying the same logical request replaces its product section with data.
      if (response.productResult !== 'error') successes.set(request.requestId, cloneResponse(response));
      return cloneResponse(response);
    },
  };
}
