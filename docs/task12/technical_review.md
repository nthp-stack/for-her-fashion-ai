# Task 12.2 — Review Docker và kỹ thuật triển khai

**Người review:** Trần Hữu Lợi
**Ngày review:** 19/12/2026
**Nhánh/commit:** `task12-docker-integration-preparation` / `c7e07df`
**Phạm vi:** Dockerfile và Compose, dependencies và biến môi trường, kiểm tra chạy trực tiếp so với Docker, lỗi khởi động, trạng thái hội thoại, ảnh hưởng restart/multi-worker và đề xuất trước production.

## 1. Kết luận

Cấu hình hiện tại phù hợp cho PoC cục bộ: image chạy bằng user không phải root, chỉ đóng gói ứng dụng và dữ liệu cần dùng, Compose chỉ bind cổng ra loopback, và Uvicorn được giới hạn một worker để phù hợp với state trong RAM.

Chưa nên dùng cấu hình này làm deployment production. Trạng thái quote/đơn nháp không bền vững và chỉ dùng chung trong một process; restart hoặc vượt giới hạn cache làm mất phiên, còn nhiều worker/replica có thể nhìn thấy trạng thái khác nhau. Luồng Task 11 vẫn là fixture, không phải báo giá/tồn kho có thẩm quyền từ Backend. Image và dependencies cũng chưa được khóa đầy đủ để tái lập build.

Kiểm thử trực tiếp trên commit được review đạt **233 passed, 1 cảnh báo deprecation**. Tôi đã xác nhận cấu hình Compose hợp lệ. Không thể build/chạy Docker mới trong lần review này vì Docker Engine không chạy trên máy; vì vậy kết quả Docker bên dưới được phân biệt rõ là minh chứng đã lưu trước đó, không phải kết quả kiểm thử lại trên `c7e07df`.

## 2. Cấu hình và kiểm tra đã thực hiện

| Hạng mục | Kết quả |
|---|---|
| [Dockerfile](../../Dockerfile) | Python `3.12-slim`; cài dependencies runtime và chạy `pip check`; chỉ copy `app/` và hai fixture; chạy bằng UID/GID `10001`; healthcheck gọi `/health`; Uvicorn chạy `--workers 1`. |
| [Compose](../../docker-compose.yml) | Cấu hình một service; ánh xạ cổng vào `127.0.0.1`; `.env` là tùy chọn; mock và fixture có mặc định an toàn (`LLM_MODE=mock`, `SALES_FIXTURE_ENABLED=false`). `docker compose config --quiet` thành công. |
| Build context/secrets | [`.dockerignore`](../../.dockerignore) loại `.env*`, `.venv`, cache, test và tài liệu; Dockerfile không copy `.env`. Không thấy đường dẫn đưa khóa vào image trong cấu hình đã review. |
| Dependencies | [`requirements.txt`](../../requirements.txt) pin phiên bản bốn dependency runtime trực tiếp; `pip check` trong môi trường review không phát hiện dependency thiếu hoặc xung đột. [`requirements-dev.txt`](../../requirements-dev.txt) tách pytest khỏi image runtime. |
| Biến môi trường | [`.env.example`](../../.env.example) mô tả mock/live, provider, khóa, timeout/retry, circuit breaker, fixture và service key. Live mode yêu cầu `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`; cấu hình thiếu/sai sẽ bị từ chối khi khởi tạo settings trong [`app/config.py`](../../app/config.py). |
| Kiểm thử trực tiếp | Trên commit `c7e07df`, `pytest -q`: **233 passed**, **1 warning** từ `BlockingPortal` của Starlette/AnyIO; `pip check`: không có lỗi. |
| Docker hiện tại | Docker CLI `29.6.2`, Compose `5.3.1`; Docker Engine không khả dụng (`dockerDesktopLinuxEngine` named pipe không tồn tại). Do đó không thể build image, xem log startup hoặc gửi HTTP tới container trong lần review này. |

### Minh chứng Docker đã lưu trong repository

[`docker_evidence/docker_test_results.json`](docker_evidence/docker_test_results.json) ghi lại một lần chạy trước đó với mode mock và fixture bật: 24 request trực tiếp và 24 request qua Docker, không có khác biệt sau khi chuẩn hóa ID sinh ngẫu nhiên; pytest ghi nhận 233 passed, 0 failed ở cả hai môi trường; có kiểm tra sau restart. [`docker_setup.md`](docker_setup.md) ghi image/container healthy và `/health`, `/docs` truy cập được.

Minh chứng này được ghi với base `a4d6c23` **cùng thay đổi Docker chưa commit tại thời điểm build**, không phải build được tái lập trên commit review hiện tại. Kết quả test trực tiếp hiện tại xác nhận bộ test vẫn đạt, nhưng chưa thay thế được lần build/run Docker lại.

## 3. Vấn đề kỹ thuật và mức độ ưu tiên

### T12-R1 — Trạng thái hội thoại chỉ nằm trong RAM (**P1 — chặn production**)

[`QuotationOrder`](../../app/modules/quotation_order/service.py) giữ `sessions` trong `OrderedDict` và dùng `Lock` trong process. Cache bị giới hạn 1.024 hội thoại; phiên cũ nhất bị loại khi vượt giới hạn. Quote hiện hành, phiên bản quote và draft được giữ trong cùng state này.

**Ảnh hưởng:** restart/crash/deploy làm mất quote và draft; vượt giới hạn cache cũng làm mất state. Sau restart, xác nhận quote cũ không thể khôi phục draft từ state trong RAM. Dùng lịch sử request để khôi phục lựa chọn không tương đương khôi phục một quote đã phát hành hoặc draft đã tạo.

**Đề xuất:** lưu quote và draft vào kho bền vững dùng chung, ưu tiên database giao dịch. Ghi rõ trạng thái, thời hạn, phiên bản và dấu thời gian; xác nhận quote và tạo draft trong transaction. Dùng unique idempotency key/constraint cho việc xác nhận để retry hoặc nhiều request đồng thời không tạo draft trùng. Nếu dùng Redis cho state ngắn hạn, vẫn cần nơi lưu đơn nháp có thẩm quyền và cơ chế đồng bộ nguyên tử.

### T12-R2 — Không hỗ trợ an toàn nhiều worker/replica (**P1 — chặn scale ngang**)

Dockerfile cố định `--workers 1`, phù hợp với giới hạn hiện tại. `Lock` chỉ đồng bộ các request trong một process, không chia sẻ state hoặc khóa giữa worker/container. Compose hiện có một service nhưng môi trường triển khai có thể tăng worker/replica độc lập với cấu hình này.

**Ảnh hưởng:** các request liên tiếp của cùng hội thoại có thể tới process khác nhau; process đó không có quote mới nhất và có thể từ chối xác nhận hợp lệ. Nếu nhiều process cùng tạo draft, khóa cục bộ không ngăn tạo trùng.

**Đề xuất:** trước khi tăng worker/replica, chuyển state và idempotency sang kho dùng chung có thao tác nguyên tử. Bổ sung kiểm thử nhiều worker với cùng conversation/quote, xác nhận đồng thời và retry; không dùng sticky session như đảm bảo tính đúng đắn.

### T12-R3 — Báo giá còn dựa trên fixture (**P1 — chặn nghiệp vụ live**)

Task 11 chỉ khởi tạo quote state machine khi bật sales fixture trong [`app/main.py`](../../app/main.py) và [`app/pipeline.py`](../../app/pipeline.py). Giá và tồn kho trong luồng này đến từ catalog mẫu, không phải kiểm tra inventory/price có thẩm quyền tại Backend tại lúc báo giá và xác nhận.

**Ảnh hưởng:** dữ liệu mẫu có thể cũ hoặc không tương ứng giao dịch thực; tạo draft từ fixture không chứng minh Backend đã nhận hoặc lưu đơn. Bật fixture nhầm trong production có nguy cơ hiển thị giá mẫu.

**Đề xuất:** tắt fixture mặc định ở production và xác thực cấu hình deploy; tích hợp API quote/order chính thức của Backend. Backend phải kiểm tra lại giá, biến thể và tồn kho lúc xác nhận, đồng thời xử lý idempotency và trả trạng thái cuối cùng.

### T12-R4 — Khả năng tái lập và kiểm tra bảo mật image còn hạn chế (**P2**)

`python:3.12-slim` là tag có thể thay đổi. `requirements.txt` pin dependency trực tiếp nhưng chưa khóa toàn bộ dependency bắc cầu bằng lockfile/hash. `pip check` kiểm tra tương thích dependency, không kiểm tra CVE.

**Đề xuất:** pin base image theo digest; tạo lock có toàn bộ dependency và hash; cập nhật theo lịch có kiểm thử. Trong CI, quét image/dependency, tạo SBOM và lưu artifact build theo commit.

### T12-R5 — Healthcheck chỉ kiểm tra HTTP liveness cơ bản (**P2**)

Healthcheck chỉ gọi `/health` từ [Dockerfile](../../Dockerfile). Endpoint trong [`app/main.py`](../../app/main.py) trả trạng thái ứng dụng/provider breaker, nhưng không chứng minh dịch vụ LLM live có thể truy cập, dữ liệu Backend hợp lệ hoặc giao dịch quote có thể lưu bền vững. Compose hiện không khai báo restart policy.

**Ảnh hưởng:** container có thể healthy trong khi dependency nghiệp vụ không sẵn sàng; process thoát bất ngờ có thể không tự khởi động lại theo cấu hình Compose.

**Đề xuất:** tách liveness và readiness; readiness phản ánh cấu hình/dependency bắt buộc cho chế độ triển khai nhưng không để probe gây tải hoặc gọi giao dịch thật. Chọn restart policy theo nền tảng, thêm log/metrics/alert và kiểm tra startup failure qua CI.

### T12-R6 — Hardening và exposure cần chốt theo môi trường triển khai (**P2**)

User không phải root và port Compose chỉ bind loopback là điểm tốt cho máy dev. Cấu hình hiện chưa thể hiện giới hạn CPU/RAM, read-only filesystem, `no-new-privileges`, drop Linux capabilities hoặc cấu hình ingress/TLS cho deployment.

**Đề xuất:** giữ loopback cho local; production đặt sau ingress/reverse proxy có TLS và xác thực phù hợp. Áp dụng giới hạn tài nguyên, filesystem tối thiểu cần ghi, bỏ capabilities không cần và quản lý secrets bằng secret manager của nền tảng. Không đưa `.env` hay khóa vào image/log.

## 4. Khởi động lại và triển khai

- Với cấu hình hiện tại, một process chạy một worker và state quote nằm trong RAM. Restart container/process làm mất state; minh chứng cũ cũng ghi xác nhận quote cũ bị từ chối sau restart.
- Lệnh chạy Compose với `--wait` có thể phát hiện container không healthy, nhưng không làm state bền vững. Healthcheck hiện không kiểm tra kết nối LLM live.
- Trước khi restart hoặc deploy nhiều replica, cần hoàn thành T12-R1 đến T12-R3. Không coi history do caller gửi là nguồn xác thực để chốt lại quote/draft.
- Giữ `SALES_FIXTURE_ENABLED=false` và `LLM_MODE=mock`/cấu hình live được kiểm duyệt theo môi trường; không dùng fixture làm nguồn giá/tồn kho production.

## 5. Danh sách hành động đề xuất

1. **P1:** thống nhất mô hình persistence cho quote và draft; thiết kế expiry, phiên bản quote, transaction và idempotency.
2. **P1:** tích hợp quote/stock/price/order API của Backend; revalidate ở lúc xác nhận và tắt fixture ở production.
3. **P1:** thêm test restart, nhiều worker/replica, xác nhận đồng thời và retry; chỉ scale sau khi các test này đạt.
4. **P2:** pin base image và toàn bộ dependencies; thêm quét CVE/SBOM vào pipeline build.
5. **P2:** chốt policy restart, health/readiness, giới hạn tài nguyên và hardening container theo nền tảng deploy.
6. **P2:** khởi động Docker Engine, build lại đúng commit, chạy API smoke test và pytest trong container; lưu commit, image digest, log startup và kết quả đối chiếu làm evidence mới.

## 6. Lệnh kiểm tra tái lập

Chạy tại thư mục gốc repository sau khi Docker Engine ở trạng thái hoạt động:

```powershell
docker compose config --quiet
$env:LLM_MODE = 'mock'
$env:SALES_FIXTURE_ENABLED = 'true'
$env:AI_HOST_PORT = '18012'
docker compose build ai
docker compose up -d --no-build --wait --wait-timeout 90 ai
Invoke-RestMethod 'http://127.0.0.1:18012/health'
python -m pytest -q
docker compose down
```

Sau khi có Docker Engine, cần chạy lại cả đối chiếu trực tiếp/Docker và smoke test trên đúng commit cần phát hành; không dùng số liệu evidence cũ thay cho xác nhận trên image mới.
