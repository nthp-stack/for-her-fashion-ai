# Task 13.6 – Thiết kế và kiểm thử CRM Lite

**Dự án** For Her Fashion AI Service · **Nhánh** `task13-sales-assistant-crm-mvp` · **Mốc đối chiếu** `db8829f`

**Phụ trách** Đỗ Thanh Tiến · **Hỗ trợ và review** Trần Hữu Lợi · **Kiểm tra kiến trúc** Trần Phú Quốc

## 1. Phạm vi và trạng thái

CRM Lite lưu hồ sơ **thử nghiệm** trên máy chạy AI Service. Khi khách quay lại, module cung cấp các nhu cầu và sở thích đã xác nhận cùng một phần lịch sử giao dịch để người tư vấn có thể hỏi tiếp. MVP chưa phân nhóm khách hàng, chưa xử lý dữ liệu Web thật và chưa tạo đơn chính thức.

**Sẵn sàng review ở cấp module.** Sau khi bổ sung đối chiếu dữ liệu Task 13.3, cả 40 ca CRM Lite và 373 ca trong bộ kiểm thử toàn dự án đều đạt trên Windows. Kết quả toàn dự án đã bao gồm 40 ca CRM Lite.

**Phần còn chờ tích hợp.** Mã khởi động và điều phối chung vẫn giữ nguyên. Gọi API từ Swagger chưa tự ghi hồ sơ CRM. Task 13.5 và 13.7 cần thống nhất cách xác minh chủ phiên, nguồn cấp `session_id` và tín hiệu khách đã xác nhận, sau đó kiểm tra luồng qua API.

| Yêu cầu 13.6 | Cách thực hiện | Điểm kiểm tra |
|---|---|---|
| 1. Hồ sơ cơ bản | `Profile` lưu tên, liên hệ tùy chọn, danh sách mua sắm và thời điểm UTC | Hồ sơ chưa có trả về `None` |
| 2. Thông tin xác nhận | `ConfirmedUpdate` yêu cầu `confirmed=true` và nguồn | Từ chối `false`, chuỗi `"true"`, nguồn NLU |
| 3. Nhu cầu và sở thích | `purchase_needs`, `interests`, `confirmed_preferences` | Hỏi hộ hoặc xem báo giá không tự đổi sở thích |
| 4. Lịch sử | Mỗi lượt ghi nhận ý định, kết quả, tóm tắt tùy chọn và sự kiện giao dịch | Phân biệt báo giá chờ xác nhận và đơn nháp |
| 5. Hội thoại sau | `resume()` trả phần dữ liệu phù hợp cho Context | Khách đã xác minh mở phiên mới vẫn thấy nhu cầu cũ |
| 6. Cập nhật | Thay trường đã xác nhận, giữ trường còn lại | Đổi màu yêu thích vẫn giữ nhu cầu, kiểu dáng và lịch sử |
| 7. Liên kết | Kiểm tra `customer_id`, `session_id`, `conversation_id` khi đọc và ghi | Từ chối liên kết mâu thuẫn và không gộp Guest |
| 8. Khởi động lại | JSON Store có đường dẫn cố định, ghi tệp tạm rồi thay tệp đích | Hai tiến trình FastAPI mock lần lượt ghi và đọc cùng kho bằng cầu nối trong test |

## 2. Đối chiếu mã nguồn và phân công tích hợp

| Thành phần ở bản đối chiếu | Điều cần giữ khi tích hợp |
|---|---|
| `app/schemas.py` | `OrchestrateRequest` yêu cầu `request_id`, `conversation_id`, `message`. `history` và `context` có mặc định. Chưa có trường định danh khách và phiên riêng được định kiểu. |
| `app/main.py` | `create_app()` khởi tạo Orchestrator. `X-Service-Key` xác thực bên gọi ở mức dịch vụ khi có cấu hình. Việc xác minh chủ hồ sơ thuộc lớp tích hợp. |
| `app/pipeline.py` | `Orchestrator.handle()` gắn `request_id` vào kết quả ở cuối luồng. Chỉ ghi sau bước này và khi đã có phản hồi cuối của lượt. |
| `app/modules/quotation_order/service.py` | `QuotationOrder.sessions` dùng `OrderedDict` theo `conversation_id`. Khởi động lại có thể mất báo giá đang chờ. CRM chỉ lưu diễn biến đã quan sát. |
| `app/pii.py`, `app/sanitize.py` | Tái sử dụng bộ che email, số di động Việt Nam và làm sạch tóm tắt. |
| Tài liệu 01, 02, 03 và 04 của Task 13 | Tách phiên tạm với hồ sơ dài hạn. TH16 và TH17 yêu cầu nhận diện người quay lại, hỏi rõ khi có nhiều lựa chọn và kiểm tra lại thông tin đã đổi. |

**13.5 – Trần Hữu Lợi** phụ trách dữ liệu tạm, phân biệt hỏi thử với xác nhận và xác định trường nào được chuyển sang CRM. **13.6 – Đỗ Thanh Tiến** phụ trách lưu, cập nhật, tra cứu và bảo vệ liên kết. **13.7 – Trần Đình Thiện Nhân** phụ trách gắn các lời gọi vào luồng hiện tại, kiểm soát nguồn định danh và xử lý lỗi tích hợp.

## 3. Cấu trúc bàn giao

| Tệp | Chức năng |
|---|---|
| `app/modules/crm_lite/__init__.py` | Xuất giao diện dùng chung của module |
| `app/modules/crm_lite/models.py` | Kiểu dữ liệu Pydantic, kiểm tra định danh và thông tin cập nhật |
| `app/modules/crm_lite/service.py` | `record()`, `get_profile()`, `resume()` |
| `app/modules/crm_lite/adapter.py` | Đọc thẻ báo giá và đơn nháp, đối chiếu cặp dữ liệu Task 13.3 qua `prepare_task13()` |
| `app/modules/crm_lite/storage.py` | Đọc, kiểm tra và ghi JSON cục bộ |
| `app/modules/crm_lite/__main__.py` | Chạy minh họa bằng kho tạm |
| `data/task13/crm_lite_samples.json` | Năm lượt giả lập có request, response rút gọn và dữ liệu xác nhận riêng |
| `tests/test_task13_crm_lite.py` | Bộ kiểm thử tự động bằng `unittest`, cũng có thể thu thập bằng pytest |
| `docs/task13/07_crm_lite_design.md` | Quy ước, cách chạy và tiêu chí đối chiếu |

## 4. Nhận diện khách và phiên

Quy ước dưới đây là **đề xuất cho MVP**, cần xác nhận cùng nhóm Context và tích hợp. Mapping 13.3 yêu cầu giữ `conversation_id`. CRM lưu thêm `session_id` để đáp ứng 13.6. Bản này yêu cầu lớp tích hợp truyền rõ cả hai, kể cả khi nhóm quyết định dùng cùng một giá trị trong PoC.

| Trường | Quy tắc |
|---|---|
| `customer_id` | Ưu tiên `User.id` nguyên dương do Backend xác minh. Cho phép khóa chuỗi đã được cấp. Số `1306` và chuỗi `"1306"` là hai khóa khác nhau. |
| `session_id` | Mã phiên có chủ sở hữu đã xác minh. Một phiên chỉ gắn một khách. Một khách có thể có nhiều phiên. |
| `conversation_id` | Mã luồng AI từ request. Một luồng gắn với một phiên. Một phiên có thể chứa nhiều luồng của cùng khách. Giữ tách biệt với mã checkout. |
| `request_id` | Mã một lượt, phải khớp response. Trong một hội thoại, lần ghi đầu tiên được giữ khi phát lại cùng mã. Sửa thông tin bằng mã lượt mới. |

- Khi chưa xác minh được khách hoặc phiên, bên gọi bỏ qua tra cứu và truyền `identity=None` nếu gọi `record()`. Lượt này chỉ dùng Context.
- Nếu lớp phiên cấp khóa Guest, dùng đúng `guest_<conversation_id>`. Ví dụ `guest_cv-03` gắn với `cv-03`. Không gộp các tab bằng thiết bị, số điện thoại, email hoặc nội dung hội thoại. Khi Guest đăng nhập, mở liên kết mới theo quy tắc của Backend. Chưa tự chuyển lịch sử Guest.
- Một mã phiên trỏ sang khách khác hoặc một hội thoại trỏ sang phiên khác gây `IdentityConflict`. Dừng truy xuất và yêu cầu lớp quản lý phiên kiểm tra lại. Không thử tìm theo tên hay thông tin liên hệ.
- **Điều kiện tích hợp** · ID chỉ là khóa tra cứu. `resume()` cho phép phiên mới của khách đã xác minh đọc dữ liệu cũ. Lớp tích hợp phải kiểm tra quyền truy cập trước khi gọi. Không lấy ID hoặc cờ xác nhận từ câu chat, output LLM hay khóa tùy ý trong `request.context`.

## 5. Quy tắc ghi và đọc

### 5.1 Ghi dữ liệu có căn cứ

`record(identity, request, response, update=..., summary=...)` trả `True` khi ghi thành công. Kết quả `False` cho biết lượt đã ghi, thiếu định danh hoặc không thuộc diện lưu. Lỗi định danh, dữ liệu và lưu trữ có ngoại lệ riêng.

- Ghi các lượt cuối có `status=success` hoặc `need_more_info` và không có `error`. Bỏ qua `need_backend_data` để lần gọi bổ sung của Backend có thể dùng lại cùng mã. Bỏ qua `fallback`, `rejected`, `out_of_scope` và `error`.
- Nếu chưa có dữ liệu xác nhận, truyền `update=None`. CRM vẫn có thể lưu lịch sử tư vấn của khách đã xác minh. `entities`, thẻ sản phẩm, size được đề xuất và lựa chọn trên đơn chưa đủ căn cứ để tự ghi sở thích.
- Mỗi `ConfirmedUpdate` chứa duy nhất các trường đã xác nhận trong lượt, nguồn `customer` hoặc `backend`, cùng `confirmed=True`. Cờ này do lớp tích hợp cung cấp sau khi kiểm tra. CRM không thể tự xác thực lời khách.
- `customer_name`, `phone`, `email` tùy chọn. `interests` chứa mã sản phẩm hoặc nhóm quan tâm đã xác nhận. `purchase_needs` nhận cả chuỗi cũ và đối tượng gồm `category`, `occasion`, `budget_min`, `budget_max`, `status`. Ngân sách tính bằng VND, số nguyên không âm, cận dưới không vượt cận trên. `confirmed_preferences` có thể chứa `preferred_colors`, `preferred_sizes`, `materials`, `styles`, `size_code`, `max_price`. Dùng `preferred_sizes` cho danh sách hoặc `size_code` theo cách cũ. Khi đổi cách biểu diễn, CRM xóa giá trị ở cách cũ để tránh xung đột. Chỉ lưu size như sở thích khi khách xác nhận muốn dùng lại. Ngân sách khách nêu không quyết định giá bán.
- Bỏ qua trường vắng mặt hoặc `null`. Cập nhật riêng từng khóa trong `confirmed_preferences`. Mặc định `list_mode="replace"` thay danh sách được gửi. Để bổ sung `AO0839` và giữ `AO0474`, truyền `["AO0474", "AO0839"]`. Mảng rỗng ở chế độ này xóa danh sách đó. Với `list_mode="append"`, CRM bổ sung các phần tử mới trong `interests` và `purchase_needs`, bỏ qua phần tử trùng hoàn toàn. Nếu sửa ngân sách của cùng nhu cầu, truyền danh sách đã sửa ở chế độ `replace` để tránh tạo hai nhu cầu. Các danh sách sở thích vẫn thay theo từng khóa được gửi. Bản MVP chưa có thao tác xóa trường liên hệ riêng lẻ.
- Lịch sử lưu thời gian UTC, các mã phiên và lượt, `current_intent`, `status`, `changed_fields`, `source`, sự kiện giao dịch và tóm tắt tối đa 200 ký tự nếu có. Không sao chép nguyên văn request, `history` hay `reply_text`. Cần tạo tóm tắt ngắn đã loại thông tin nhạy cảm trước khi chuyển vào CRM.

### 5.2 Tra cứu cho phiên sau

- `get_profile(identity)` trả hồ sơ nội bộ đầy đủ khi liên kết đã từng được ghi. Khi phiên chưa ghi, trả `None`. Không gửi toàn bộ hồ sơ vào prompt hoặc trả ra API.
- `resume(identity)` trả `None` nếu chưa có hồ sơ. Với khách đã xác minh, hàm trả nhu cầu, sản phẩm quan tâm, sở thích, ý định và thời điểm gần nhất cùng tối đa ba sự kiện giao dịch rút gọn. Kết quả loại các trường tên, liên hệ, mã đơn, mã báo giá và giá trị giao dịch. Ngân sách cá nhân đã xác nhận có thể được dùng khi tiếp tục tư vấn.
- Khi khách đổi yêu cầu, ưu tiên lựa chọn mới của phiên. Hỏi lại nếu có nhiều đơn hoặc chưa xác định được biến thể. Kiểm tra lại giá, tồn kho và điều kiện áp dụng trước khi tiếp tục. Sự kiện cũ không cho phép tự tạo đơn.

### 5.3 Báo giá và đơn nháp

| Dữ liệu nhận được | CRM ghi nhận |
|---|---|
| `quotation_card` | Lưu mã, phiên bản, trạng thái và các giá trị có trong thẻ. Giữ riêng `total_price` với `total`. |
| `order_confirmation` thành công, có `order_id` và `status=DRAFT` | Ghi sự kiện đơn nháp, giữ `quote_id` nếu được gửi. Không nâng lên đơn đã thanh toán hoặc hoàn thành. |
| Thẻ đơn thiếu `order_id` | Ghi lượt tư vấn, bỏ qua sự kiện tạo đơn. |
| `intent=order` và `entities.quote_status` là `CANCELLED` hoặc `OUT_OF_STOCK`, không có thẻ | Ghi trạng thái riêng. Để trống mã thay vì gán cho báo giá gần nhất. |
| `size` trong thẻ | Ánh xạ sang `size_code` trong lịch sử. Không sửa schema cũ. |
| Thiếu phí vận chuyển hoặc giảm giá | Để trống. Giữ nguyên số 0 nếu được cung cấp. Dùng `discount_amount` theo mapping và chưa tự quy đổi trường mở rộng `discount`. |
| Nhiều thẻ giao dịch cùng lượt hoặc dữ liệu sai | Từ chối cả lần ghi, không tạo hồ sơ dở dang. |

Ví dụ trong dữ liệu mẫu, thẻ báo giá ghi `total_price=690000`. Thẻ đơn nháp sau đó ghi `subtotal=690000` và `total=690000`. CRM lưu riêng hai sự kiện. Không suy ra miễn phí vận chuyển hay mức giảm giá. Mọi số liệu được lưu chỉ để đối chiếu lịch sử thử nghiệm.

## 6. Chạy thử trên Windows CMD

Từ thư mục gốc của dự án, dùng Python của môi trường đã chạy được AI Service. Module dùng Pydantic có sẵn của dự án và thư viện chuẩn. Nếu mới tạo môi trường, cài `python -m pip install -r requirements.txt` trước.

```bat
cd /d D:\HKDN\for-her-fashion-ai
git branch --show-current
git status -sb
python -m app.modules.crm_lite
python -m unittest tests.test_task13_crm_lite -v
```

Nếu môi trường ảo chưa kích hoạt, thay `python` bằng `.venv\Scripts\python.exe` khi đó là Python đã cài dự án. Nếu CMD hiển thị sai dấu, dùng `chcp 65001` và `set PYTHONUTF8=1` trước khi chạy.

**Cách đọc kết quả minh họa**

| Lượt | Dữ liệu đầu vào mẫu | Kết quả cần quan sát |
|---|---|---|
| `crm-01` | Khách 1306 xác nhận màu trắng và nhu cầu áo đi làm | Tạo hồ sơ có `AO0474` |
| `crm-02` | Báo giá hai áo trắng | Ghi `PENDING_CONFIRMATION`, giữ màu trắng |
| `crm-03` | Thẻ đơn nháp trả về | Ghi `DRAFT` cùng mã báo giá |
| `crm-04` | Cùng khách, phiên khác, đổi màu và thêm sản phẩm | Màu yêu thích thành đen, vẫn giữ nhu cầu áo đi làm và lịch sử áo trắng |
| `crm-05` | Guest hỏi hộ size M | Sở thích của Guest là `{}`, không trộn với hồ sơ khách 1306 |

Demo mở lại kho, in phần dữ liệu mà phiên mới được phép tham khảo, sau đó dọn thư mục tạm. Bộ test có 30 ca CRM cũ và 10 ca đối chiếu Task 13.3. Cần có hai file mẫu của Task 13.3 trong `data/task13/`. Kết quả kỳ vọng là `Ran 40 tests` và `OK`. Nếu dự án đã cài pytest, có thể chạy thêm `python -m pytest tests/test_task13_crm_lite.py -q`.

## 7. Giao diện đề xuất cho Task 13.5 và 13.7

Đoạn Python này minh họa cách dùng độc lập với dữ liệu giả lập. Đặt trong thư mục gốc dự án khi thử. Khi tích hợp, thay số mẫu bằng định danh đã được bên quản lý phiên xác minh và dùng response thật do Orchestrator tạo.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from app.modules.crm_lite import CRMService, ConfirmedUpdate, Identity
from app.schemas import OrchestrateRequest, OrchestrateResponse

with TemporaryDirectory() as folder:
    path = Path(folder) / "crm.json"
    crm = CRMService(path)
    ref = Identity(customer_id=1306, session_id="ss-01", conversation_id="cv-01")
    request = OrchestrateRequest(request_id="r1", conversation_id="cv-01",
                                 message="Mình thích màu trắng, nhớ giúp mình nhé.")
    response = OrchestrateResponse(request_id="r1", intent="product_search",
                                   status="success", reply_text="Đã nhận thông tin.")
    update = ConfirmedUpdate(confirmed=True, source="customer",
                             confirmed_preferences={"preferred_colors": ["trắng"]})
    assert crm.record(ref, request, response, update=update)
    assert crm.get_profile(ref).conversation_history[0].request_id == "r1"

    new_ref = Identity(customer_id=1306, session_id="ss-02", conversation_id="cv-02")
    next_context = CRMService(path).resume(new_ref)
    assert next_context["confirmed_preferences"]["preferred_colors"] == ["trắng"]
```

**Thứ tự gắn vào luồng thực tế**

1. Xác minh chủ phiên trước khi đọc hồ sơ. Nếu chưa đủ căn cứ, tiếp tục với Context tạm.
2. Gọi `await asyncio.to_thread(crm.resume, ref)` nếu đã có định danh. Chỉ lấy những trường cần để hỗ trợ câu hỏi lần này. Không đổ hồ sơ vào `RequestContext.product` hay `draft_order`.
3. Task 13.5 đối chiếu câu khách vừa gửi với dữ liệu cũ, xác định nội dung nào đã được xác nhận và chuẩn bị `update` hoặc `None`.
4. Task 13.7 giữ luồng xử lý cũ và gọi `await asyncio.to_thread(crm.record, ref, req, resp, update=update)` sau khi hoàn tất phản hồi. Đây là thao tác I/O đồng bộ nên cần tránh chặn vòng lặp FastAPI.
5. Nếu có `IdentityConflict`, dừng dùng CRM cho lượt đó. Nếu `StorageError`, giữ tệp cũ, ghi log kỹ thuật tối thiểu theo mã request và tiếp tục tư vấn nếu an toàn. Nếu dữ liệu sai, xử lý `ValueError` ở ranh giới module. Không báo khách rằng thông tin đã được lưu khi ghi thất bại.

## 8. Lưu trữ và giới hạn

- Mặc định `CRMService()` lưu ở `Path.home() / ".for_her_fashion_ai" / "task13" / "crm_lite.json"`. Trên Windows thường nằm ở `%USERPROFILE%\.for_her_fashion_ai\task13\crm_lite.json`. Có thể truyền đường dẫn cố định vào hàm khởi tạo. Tệp được tạo vào lần ghi đầu tiên. Tệp mẫu trong Git chỉ để đọc.
- Kho chứa `schema_version=1`, `is_test_data=true` và danh sách `profiles`. Sau mỗi lần đọc, module kiểm tra schema và quan hệ khách – phiên – hội thoại. Kho bị hỏng hoặc sai phiên bản gây `StorageError`. Cần kiểm tra hoặc khôi phục bản sao trước khi dùng lại.
- Khóa trong cùng tiến trình bảo vệ chu kỳ đọc, sửa và ghi. Tệp tạm được ghi cùng thư mục, gọi `fsync` rồi `os.replace`. **MVP dùng một worker ghi trên một instance.** Nhiều tiến trình có thể cùng đọc bản cũ rồi thay đổi đè lên nhau. Chưa có khóa liên tiến trình, giao dịch phân tán hay cơ chế hợp nhất.
- Đọc và ghi toàn bộ kho mỗi lượt, chưa cắt lịch sử. Chỉ dùng với tập thử nhỏ. Khởi động lại cần cùng tài khoản dịch vụ và cùng đường dẫn. Nếu thay container, cần volume bền vững. Đặt kho ngoài thư mục Git và tách đường dẫn cho từng môi trường.
- Tệp JSON lưu dạng văn bản, chưa có mã hóa ở tầng ứng dụng. Chỉ dùng dữ liệu giả lập và giới hạn quyền đọc tệp. Bộ che thông tin không phát hiện mọi loại dữ liệu cá nhân. Không đưa tên, địa chỉ, số đo nhạy cảm hay thông tin liên hệ vào trường sở thích hoặc tóm tắt. Không kết nối database Web.
- CRM không khôi phục phiên `QuotationOrder` trong RAM. Sau khi khởi động lại, yêu cầu báo giá mới nếu module bán hàng không còn xác minh được báo giá trước. Không sử dụng sự kiện cũ để xác nhận đơn.

## 9. Kết quả kiểm thử và phạm vi xác nhận

### 9.1. Kết quả trên máy phát triển ngày 24/12/2026

Môi trường Windows sử dụng Python 3.14.2, FastAPI 0.115.12, Pydantic 2.14.4 và pytest 8.3.5. Số liệu dưới đây lấy từ kết quả chạy lệnh tại thư mục gốc dự án trên nhánh `task13-sales-assistant-crm-mvp`.

| Phạm vi | Trước khi bổ sung đối chiếu Task 13.3 | Sau khi bổ sung |
|---|---|---|
| CRM Lite · `python -m unittest tests.test_task13_crm_lite -v` | 30/30 đạt trong 3,155 giây | **40/40 đạt trong 3,023 giây** |
| Toàn dự án · `python -m pytest -q --tb=short` | 363 ca đạt trong 88,68 giây | **373 ca đạt trong 87,44 giây** |
| Cảnh báo của pytest | 393 | 393 |

Cả 30 ca ban đầu trong `TestCRMLite` và 10 ca mới trong `TestTask13Mapping` đều đạt. Bộ kiểm thử toàn dự án đã bao gồm các ca này. Số ca đạt tăng thêm 10, không có ca thất bại hoặc lỗi thực thi trong lần chạy được ghi nhận.

Kết quả cuối của hai lệnh trên, theo thứ tự trong bảng.

```text
Ran 40 tests in 3.023s

OK
```

```text
373 passed, 393 warnings in 87.44s (0:01:27)
```

### 9.2. Cảnh báo và phạm vi kiểm chứng

Log trên Windows ghi nhận hai nhóm `DeprecationWarning`. Starlette dùng `anyio.abc.BlockingPortal` và FastAPI dùng `asyncio.iscoroutinefunction`. Số cảnh báo giữ nguyên qua hai lần chạy. Nhóm có thể theo dõi khi nâng phiên bản thư viện và chạy lại bộ hồi quy sau khi nâng cấp.

Bộ 40 ca CRM Lite cũng đạt trong môi trường đối chiếu dùng Python 3.12, FastAPI 0.141.1 và Pydantic 2.13.4. Giai đoạn kiểm tra ban đầu đã đối chiếu 21/21 kịch bản mock trong `tests/scenarios.json`. Các kết quả trên chưa xác nhận hành vi với LLM live hoặc quy trình đọc và ghi CRM tự động qua API sau khi tích hợp.

### 9.3. Kiểm tra khởi động lại và đơn nháp

Bộ test dùng thư mục tạm riêng. Có thể chạy riêng hai ca trọng tâm sau.

```bat
python -m unittest tests.test_task13_crm_lite.TestCRMLite.test_fastapi_restart_two_processes -v
python -m unittest tests.test_task13_crm_lite.TestCRMLite.test_task11_real_responses_with_stub_catalog -v
```

- **Khởi động lại** · Tiến trình 1 khởi tạo ứng dụng FastAPI mock, gọi route bằng TestClient và chuyển kết quả vào CRM qua mã kiểm thử. Sau khi tiến trình 1 kết thúc, tiến trình 2 mở cùng tệp, tìm thấy `AO0474` ở phiên mới và ghi lượt tiếp theo. Đây là kiểm tra lưu bền với cầu nối do test tạo. Chưa chứng minh ứng dụng mặc định tự ghi hồ sơ.
- **Báo giá và đơn nháp** · Dùng lớp `QuotationOrder` của Task 11 với catalog giả lập một biến thể. Kiểm tra mã báo giá và mã nháp từ response thật của lớp đó. Không yêu cầu hai bộ dữ liệu catalog đầy đủ khi chạy bộ test CRM.
- **Ca biên** · Tách Guest, từ chối mã trùng chủ, gửi lại lượt cũ, sửa sở thích, không tin `context` tự khai, che thông tin liên hệ trong tóm tắt, từ chối kho hỏng, thử lỗi thay tệp và ghi nhiều luồng trong một tiến trình.
- **Cần kiểm tra khi ghép nhánh** · Chốt nguồn cấp `session_id`, quy tắc cấp Guest và tín hiệu xác nhận với 13.5. Cùng 13.7 chạy luồng sản phẩm → size → báo giá → nháp → phiên khác → khởi động lại dịch vụ qua API, rồi kiểm tra hồi quy đầy đủ. Tách kết quả mock và live.

## 10. Đối chiếu mẫu Task 13.3 tại commit `db8829f`

### 10.1. Kết quả và giới hạn

`data/task13/customer_profile_samples.json` có 8 bản ghi trong `customers`, gồm 6 khách đăng ký, 1 Guest và 1 bản ghi chưa xác định. `data/task13/customer_conversation_samples.json` có 10 hội thoại. Cả 10 cặp mã khách và mã hội thoại khớp với `linked_conversation_ids`. Ba khách 101, 103 và 106 có hai hội thoại mỗi người. Không có `session_id` trong cả 10 hội thoại.

Trong 10 hội thoại, hàm đối chiếu tìm được trường đã xác nhận để đề xuất cập nhật ở 001, 004 và 005. Bảy lượt có nhu cầu chờ kiểm tra là 002, 004, 005, 006, 008, 009 và 010. Hai nhóm có thể giao nhau vì mức xác nhận được xét riêng cho từng trường.

Thử nạp nguyên trạng vào kiểu nội bộ của bản ban đầu cho kết quả 0/8 bản ghi phù hợp với `Profile` và 0/10 khối `crm_updates` phù hợp với `ConfirmedUpdate`. Các tệp có mục đích khác nhau. Một bên mô tả hồ sơ và tình huống mẫu, bên còn lại lưu từng lượt thực tế đã kiểm tra. Vì vậy, giữ nguyên hai tệp và đối chiếu qua hàm riêng ở ranh giới tích hợp.

`prepare_task13(identity, profile, conversation)` trong `app/modules/crm_lite/adapter.py` nhận một cặp bản ghi đã biết nguồn và định danh do bên gọi tin cậy cung cấp. Hàm chỉ đọc, không gọi API, không tạo lượt giả và không nhập toàn bộ hồ sơ vào kho. Trường hợp chưa xác định danh tính dùng `identity=None` và bỏ qua CRM. Không lấy dữ liệu trực tiếp từ request công khai để gọi hàm này.

| Dữ liệu mẫu | Quy tắc đối chiếu |
|---|---|
| `customer_id`, `customer_type`, `linked_conversation_ids` | Kiểm tra khách và hội thoại trùng với định danh được truyền. Guest chỉ dùng khóa `guest_<conversation_id>` gắn đúng một hội thoại. Không sao chép danh sách liên kết làm bằng chứng quyền truy cập. |
| `session_id` | Bắt buộc có ở `Identity`. Bộ test tạo mã phiên riêng chỉ cho kiểm thử. Dịch vụ thực tế cần mã do lớp quản lý phiên xác minh. |
| `interests[]` | Chỉ lấy `value` xuất hiện ở cả hồ sơ và cập nhật của lượt, có `confirmed=true` và `source=customer_message` ở cả hai. Bỏ qua dữ liệu suy luận. Chỉ lưu giá trị đã lọc cùng nguồn của lượt, không nhập `recorded_at` gốc. |
| `confirmed_preferences` | Hồ sơ chứa đối tượng có `value` và `confirmed`, trong khi hội thoại dùng danh sách chuỗi. Chỉ nhận cả danh sách của một khóa nếu mọi phần tử được hồ sơ xác nhận. Nếu có `customer_size_confirmed=false`, không dùng size ở lượt đó để cập nhật sở thích. |
| `purchase_needs[]` | Các mẫu không có xác nhận riêng cho từng nhu cầu. Đưa vào `needs_for_review`. Nếu một lượt có đúng một nhu cầu, có thể lấy cận ngân sách còn thiếu từ `context` của lượt đó để đối chiếu. Chỉ ghi các trường đã được xác nhận riêng. `active` và `exploring` là trạng thái nhu cầu. |
| `current_intent` | Giữ `product_search`. Ánh xạ `size_consultation` thành `size_advice`, `quotation` và `order_follow_up` thành `order` cho mục đích tương thích. Ý định không chứng minh đã có giao dịch. |
| `context.size`, `context.chart_id` | Đối chiếu với `size_code`, `size_chart_id`. Từ chối cặp giá trị không khớp. Giữ các trường này trong kết quả đối chiếu, tách khỏi sở thích. |
| `history`, liên hệ, số đo, giá, tồn kho, trạng thái giao dịch | Không tự chuyển từ mẫu sang dữ liệu đã xác nhận. Trạng thái chờ kiểm giá hoặc mã đơn trống không tạo sự kiện giao dịch. |

### 10.2. Đọc kết quả kiểm thử

| Hội thoại | Điều kiểm tra |
|---|---|
| 001 và 002 | Cùng khách 101. Giữ màu `den`. Hồ sơ có sở thích size M nhưng lượt 002 chưa chốt size cho sản phẩm cụ thể. Không gán M từ phép tư vấn. |
| 003 và 007 | Guest và khách 104 có mối quan tâm suy luận, cờ xác nhận là `false`. Không lưu vào sở thích. |
| 004 | Khách 102 có hai màu `trang`, `be` và size L. Sau tín hiệu xác nhận riêng do test mô phỏng, khoảng ngân sách 300.000 đến 600.000 đồng được giữ nguyên khi đọc lại. |
| 005 và 006 | Khách 103 có hai nhu cầu. Nếu xác nhận riêng từng nhu cầu, chế độ bổ sung giữ cả hai. Cận dưới chưa biết của nhu cầu thứ hai vẫn là `null` khi đọc. Mức tối thiểu 500.000 và dịp `di_choi` trong dữ liệu cấu trúc chưa được câu chat xác nhận rõ. Cần hỏi lại trước khi ghi. |
| 008 | Thiếu vòng eo, không mặc định size. |
| 009 và 010 | Cùng khách 106, giá chưa biết và không có mã đơn. Không lập báo giá hoặc khẳng định đã có đơn từ hai câu hỏi này. |

### 10.3. Thử lại với dữ liệu chung

Chạy từ thư mục gốc của dự án. Câu lệnh đầu tiên chạy riêng 10 ca mới. Câu lệnh thứ hai chạy toàn bộ các ca CRM. Câu lệnh cuối chạy hồi quy toàn dự án, nên không cộng các kết quả với nhau.

```bat
python -m unittest tests.test_task13_crm_lite.TestTask13Mapping -v
python -m unittest tests.test_task13_crm_lite -v
python -m pytest -q --tb=short
```

Ví dụ đọc hội thoại 004 bằng Python. Mã phiên trong ví dụ chỉ phục vụ chạy thử.

```python
import json
from pathlib import Path
from app.modules.crm_lite import Identity
from app.modules.crm_lite.adapter import prepare_task13

base = Path("data/task13")
customers = json.loads((base / "customer_profile_samples.json").read_text(encoding="utf-8-sig"))["customers"]
turns = json.loads((base / "customer_conversation_samples.json").read_text(encoding="utf-8-sig"))["conversations"]
ref = Identity(customer_id=102, session_id="test-only-4", conversation_id="conv_task13_004")
profile = next(row for row in customers if row["customer_id"] == ref.customer_id)
conversation = next(row for row in turns if row["conversation_id"] == ref.conversation_id)
mapped = prepare_task13(ref, profile, conversation)
assert mapped.update.confirmed_preferences.preferred_sizes == ["L"]
assert mapped.update.purchase_needs is None
assert mapped.needs_for_review[0].budget_max == 600000
```

Khi tích hợp, chỉ chuyển `mapped.update` vào `record()` với đúng khách, đúng lượt và phản hồi đã xử lý. Với `needs_for_review`, lớp Context phải kiểm tra từng trường và tạo `ConfirmedUpdate` mới từ phần đã được xác nhận. Không tự động chuyển toàn bộ danh sách sang hồ sơ.
