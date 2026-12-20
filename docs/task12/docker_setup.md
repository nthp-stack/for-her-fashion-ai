# Task 12.1 – Chạy AI Service bằng Docker

**Phụ trách triển khai** Đặng Ngọc Anh Đức
**Nhánh** `task12-docker-integration-preparation`
**Phạm vi** FastAPI, dữ liệu mẫu Task 9–11, chế độ mock. Bài thử không gọi LLM thật, không kết nối Website và không tạo đơn kinh doanh.

## 1. Chuẩn bị máy

Cài [Docker Desktop cho Windows](https://docs.docker.com/desktop/setup/install/windows-install/), chọn WSL 2 và mở Docker Desktop. Chờ Engine chạy ở chế độ Linux containers. Máy dùng Docker để chạy ứng dụng không cần cài Python riêng. Cần Internet cho lần tải image và thư viện đầu tiên.

Mở PowerShell tại thư mục gốc của repository, nơi có `docker-compose.yml`. Dùng Docker Compose từ 2.24 trở lên vì cấu hình khai báo tệp môi trường tùy chọn. Các khối lệnh bên dưới dùng chung một cửa sổ PowerShell.

```powershell
git status -sb
git log -1 --oneline
docker version
docker compose version
docker info --format '{{.OSType}}'
```

Kiểm tra đúng nhánh và ghi lại commit. Lệnh cuối cần trả `linux`. Nếu chỉ thấy thông tin Client và lỗi kết nối Server, xem mục 8.

## 2. Build và chạy nhanh với dữ liệu mẫu

Không cần tạo `.env` cho bài thử này. Nếu đã có tệp riêng, kiểm tra mục 3 trước khi chạy. Thay `8000` bằng cổng trống như `8011` nếu cần. Các biến dưới đây chỉ áp dụng trong terminal hiện tại.

```powershell
$env:LLM_MODE = 'mock'
$env:SALES_FIXTURE_ENABLED = 'true'
$env:AI_HOST_PORT = '8000'
$baseUrl = "http://127.0.0.1:$env:AI_HOST_PORT"
docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Compose config failed' }
docker compose build ai
if ($LASTEXITCODE -ne 0) { throw 'Image build failed' }
docker compose up -d --no-build --wait --wait-timeout 90 ai
if ($LASTEXITCODE -ne 0) { throw 'Check docker compose logs ai' }
docker compose ps
docker compose images
```

Khi cột trạng thái hiện `healthy`, kiểm tra khả năng truy cập từ máy chủ.

```powershell
Invoke-RestMethod "$baseUrl/health"
(Invoke-WebRequest -UseBasicParsing "$baseUrl/docs").StatusCode
docker compose logs --tail 20 ai
```

Kết quả mong đợi là `status=ok`, `mode=mock` và HTTP 200 cho Swagger. Kiểm tra thêm một truy vấn sản phẩm ở mục 4 để xác nhận dữ liệu mẫu đã bật.

## 3. Cấu hình và phạm vi đóng gói

| Thành phần | Vai trò |
|---|---|
| [Dockerfile](../../Dockerfile) | Python 3.12 Slim, cài thư viện và chạy pip check. Uvicorn chạy một worker, UID/GID 10001, cổng nội bộ 8000. Healthcheck gọi /health mỗi 15 giây, thời gian chờ 5 giây, giai đoạn khởi động 15 giây, ngưỡng lỗi 3 lần. |
| [.dockerignore](../../.dockerignore) | Giới hạn đầu vào build ở mã Python trong app, requirements.txt và hai JSON. Không đóng gói .env, môi trường ảo, cache, thư mục Git hoặc bộ test vào image ứng dụng. |
| [docker-compose.yml](../../docker-compose.yml) | Dịch vụ ai chỉ công bố cổng trên 127.0.0.1 của máy. Địa chỉ này dùng để thử cục bộ. |
| [requirements.txt](../../requirements.txt) | Thư viện chạy ứng dụng. Pytest được tách trong [requirements-dev.txt](../../requirements-dev.txt). |
| Dữ liệu | [v2.10](../../data/forher_dataset_v2.10.json) cho tư vấn và [v2.11.1](../../data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json) cho báo giá. Khi sửa JSON phải build lại image. |

Muốn giữ cấu hình qua nhiều lần mở terminal, sao chép [.env.example](../../.env.example) thành `.env` nếu chưa có, sau đó sửa giá trị trong tệp cục bộ.

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
```

| Biến | Mặc định | Lưu ý |
|---|---|---|
| AI_HOST_PORT | 8000 | Chỉ thay cổng trên máy. Giữ cổng trong container là 8000. |
| LLM_MODE | mock | Bài thử dùng mock. Chế độ live cần LLM_BASE_URL dùng HTTPS, LLM_MODEL và LLM_API_KEY hợp lệ. |
| SALES_FIXTURE_ENABLED | false | Đặt true cho bài kiểm tra Task 9–11. |
| AI_SERVICE_KEY | Trống | Nếu đặt trong .env, truyền cùng giá trị qua header X-Service-Key khi gọi orchestrate. |

Biến trong terminal được ưu tiên cho ba biến đầu do Compose nội suy từ môi trường. Mở terminal mới nếu muốn dùng riêng các giá trị trong tệp. Sau khi thay đổi cấu hình, chạy lại `docker compose up -d --wait ai`. Lệnh restart chỉ khởi động lại container với cấu hình trước đó.

Không commit `.env` hoặc khóa thật. Không chia sẻ đầu ra cấu hình đầy đủ, ảnh Swagger hay lệnh curl có chứa khóa. Dùng `docker compose config --quiet` khi chỉ cần kiểm tra cú pháp.

## 4. Kiểm tra API

### 4.1. Swagger

Mở [Swagger mặc định](http://127.0.0.1:8000/docs) hoặc địa chỉ tương ứng với cổng đã chọn. Chọn **POST /v1/ai/orchestrate**, **Try it out**, thay Request body bằng JSON sau rồi nhấn **Execute**.

```json
{
  "request_id": "t12-sales-01",
  "conversation_id": "t12-sales-demo",
  "message": "AO0474 giá bao nhiêu?",
  "history": [],
  "context": {}
}
```

Mong đợi HTTP 200, `status=success` và `product_card` có `price=345000`. Khi kiểm tra nhiều lượt, đổi request_id và giữ conversation_id. Bắt đầu hội thoại mới cho mỗi kịch bản độc lập.

### 4.2. Thử tự động trên PowerShell 5.1 hoặc 7

Dùng hàm bên dưới sau khi chạy mục 2. Nếu dịch vụ yêu cầu khóa, cung cấp biến `AI_SERVICE_KEY` tương ứng trong phiên PowerShell bằng phương thức quản lý khóa của nhóm. Hàm giải mã byte UTF-8 để giữ dấu tiếng Việt. Khi lưu thành tệp ps1 cho PowerShell 5.1, chọn UTF-8 có BOM.

```powershell
function Send-Task12Turn {
    param([string]$Conversation, [string]$Message)
    $headers = @{}
    if ($env:AI_SERVICE_KEY) { $headers['X-Service-Key'] = $env:AI_SERVICE_KEY }
    $payload = @{
        request_id = [guid]::NewGuid().ToString()
        conversation_id = $Conversation
        message = $Message
        history = @()
        context = @{}
    } | ConvertTo-Json
    $params = @{
        Uri = "$baseUrl/v1/ai/orchestrate"
        Method = 'Post'
        Headers = $headers
        ContentType = 'application/json; charset=utf-8'
        Body = [Text.Encoding]::UTF8.GetBytes($payload)
        TimeoutSec = 20
    }
    $response = Invoke-WebRequest -UseBasicParsing @params
    [Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) | ConvertFrom-Json
}
$run = [guid]::NewGuid().ToString()
$sale = Send-Task12Turn "$run-sales" 'AO0474 giá bao nhiêu?'
if ($sale.ui_components[0].data.price -ne 345000) { throw 'Task 9 price' }
$size = Send-Task12Turn "$run-size" 'QUA0109 eo 68 mặc size gì?'
$result = $size.ui_components | Where-Object { $_.type -eq 'size_result' }
if ($result.data.recommended_size -ne 'M') { throw 'Task 10 size' }

$session = "$run-order"
$first = (Send-Task12Turn $session 'Báo giá AO0839 màu trắng size M 2 cái').ui_components[0].data
$latest = (Send-Task12Turn $session 'Đổi số lượng thành 3').ui_components[0].data
if ($first.total_price -ne 700000 -or $latest.total_price -ne 1050000 -or
    $first.quote_id -eq $latest.quote_id -or $latest.quote_version -ne 2) { throw 'Quote update' }
$stale = Send-Task12Turn $session $first.confirmation_message
if ($stale.status -ne 'need_more_info' -or $stale.ui_components[0].data.quote_id -ne $latest.quote_id -or
    $stale.ui_components[0].data.order_id) { throw 'Stale quote' }
$draft = (Send-Task12Turn $session $latest.confirmation_message).ui_components[0].data
if ($draft.status -ne 'DRAFT' -or $draft.quote_id -ne $latest.quote_id -or
    $draft.quantity -ne 3 -or $draft.total -ne 1050000) { throw 'Draft mismatch' }
$draft | Select-Object order_id, status, quote_id, quantity, total
```

### 4.3. Ca cần đối chiếu thêm

| Tin nhắn thử | Kết quả mong đợi |
|---|---|
| So sánh giá AO0474 và AO0839, mẫu nào rẻ hơn? | AO0474 rẻ hơn 5.000 đồng. |
| DA0837 ngực 84 eo 68 mặc size gì? | Size M, nguồn bảng size từ danh mục. |
| AO0839 cao 1m60 nặng 50kg mặc size gì? | Hỏi vòng ngực, không tự chọn size. |
| Báo giá giúp mình → AO0839 → Màu trắng size M 2 cái | Hỏi đúng trường thiếu rồi trả báo giá 700.000 đồng. |
| Báo giá SP9999 màu đen size M 2 cái | Hỏi lại mã sản phẩm. |
| Từ báo giá trắng M, đổi sang màu đen size M | OUT_OF_STOCK, mã cũ không tạo nháp. |
| Từ báo giá hợp lệ, đổi thành -2 hoặc nhắn “Thôi không lấy nữa” | Hỏi lại số lượng hoặc hủy theo từng trường hợp. Cả hai đều vô hiệu hóa mã cũ. |
| Gửi lại câu xác nhận vừa tạo nháp | Cùng order_id trong phiên còn hiệu lực. |

## 5. Dừng, chạy lại và kiểm tra mất phiên

Trạng thái báo giá nằm trong RAM của một tiến trình, giới hạn 1.024 hội thoại. Chỉ thử restart khi không có người khác đang dùng container. Dùng tiếp hàm ở mục 4.2 và tạo một báo giá mới đang chờ xác nhận.

```powershell
$restartSession = [guid]::NewGuid().ToString()
$pending = (Send-Task12Turn $restartSession 'Báo giá AO0839 màu trắng size M 2 cái').ui_components[0].data
if (-not $pending.confirmation_message) { throw 'Missing pending quote' }
docker compose restart ai
docker compose up -d --no-build --no-recreate --wait --wait-timeout 90 ai
if ($LASTEXITCODE -ne 0) { throw 'Service not ready' }
$after = Send-Task12Turn $restartSession $pending.confirmation_message
if ($after.status -ne 'need_more_info' -or $after.ui_components.Count -ne 0) { throw 'Old session accepted' }
$after.reply_text
```

Sau restart, khách cần yêu cầu báo giá mới trước khi xác nhận. Để triển khai nhiều worker, nhóm cần thống nhất nơi lưu trạng thái dùng chung, thời hạn hiệu lực và cơ chế chống tạo nháp trùng.

| Mục đích | Lệnh |
|---|---|
| Theo dõi log, nhấn Ctrl+C để thoát xem log | `docker compose logs -f ai` |
| Dừng dịch vụ, giữ container | `docker compose stop ai` |
| Chạy lại container đã dừng | `docker compose start ai` |
| Áp dụng mã hoặc dữ liệu mới | `docker compose up -d --build --wait ai` |
| Kết thúc bài thử, xóa container và mạng của dự án Compose | `docker compose down` |

## 6. Kiểm thử hồi quy

Chạy từ máy có repository và container ở mục 2. Lệnh dưới dùng image của dịch vụ, gắn thư mục tests chỉ đọc, cài pytest theo phiên bản trong requirements-dev.txt vào container tạm. Container này tự xóa khi kết thúc. Không cần cài pytest vào image bàn giao.

```powershell
$image = docker compose images -q ai
if (-not $image) { throw 'Start ai first' }
docker run --rm --mount "type=bind,source=$PWD\tests,target=/app/tests,readonly" `
  -e HOME=/tmp -e PYTHONPATH=/tmp/testlib $image `
  sh -ec 'python -m pip install -q --no-cache-dir --target=/tmp/testlib pytest==8.3.5 && python -m pytest -p no:cacheprovider -q'
```

Để so sánh với bản chạy trực tiếp, dùng môi trường Python đã cài `requirements-dev.txt` và chạy `python -m pytest -q` tại cùng commit. Mở terminal riêng, tránh để các biến thử nghiệm ghi đè thiết lập mặc định của pytest. Phân biệt kết quả bộ test với kiểm tra HTTP thực tế vì bộ test có cả ca mô phỏng nghiệp vụ.

## 7. Kết quả chạy thử của người triển khai

Mốc kiểm tra ngày 15/12/2026 dùng mã nền `a4d6c23` cùng các thay đổi Docker Task 12.1 chưa commit tại thời điểm build. Image ID rút gọn `4e981ba1a27d`, Linux amd64, Python 3.12.16, dung lượng hiển thị 205 MB. Mỗi lần build có thể sinh ID khác. Ghi lại commit và image ID thực tế khi kiểm tra lại.

| Phép kiểm tra | Kết quả |
|---|---|
| Build và chạy | Container healthy, UID/GID 10001, có hai JSON, không có /app/.env. |
| Truy cập từ Windows | /health trả ok ở chế độ mock, /docs trả HTTP 200. |
| Pytest trực tiếp | 233 đạt, 0 lỗi, 373 cảnh báo. |
| Pytest trong container tạm | 233 đạt, 0 lỗi, 1 cảnh báo. |
| Đối chiếu 24 lượt mỗi môi trường | TestClient local và HTTP Docker khớp mã HTTP và JSON sau khi chuẩn hóa ID ngẫu nhiên. Quan hệ giữa mã cũ, mã mới và nháp được kiểm tra riêng trong từng phiên. |
| Sau restart | Mã cũ bị từ chối. Báo giá mới 700.000 đồng và xác nhận mới tạo nháp đúng tiền. |

Đây là kết quả thử nghiệm của Đức để Lợi review và Ánh Nguyên chạy đối chiếu. Bài thử dùng dữ liệu mẫu, chưa xác minh tích hợp NestJS, LLM thật hay dữ liệu kho thực tế.

### 7.1. Đối chiếu kết quả local và Docker

Mở [docker_test_results.json](docker_evidence/docker_test_results.json) để kiểm tra từng lượt. Hai mảng `local` và `docker` có cùng thứ tự. Mỗi phần tử lưu yêu cầu (`request`), mã HTTP (`http`) và phản hồi (`response`). Số lượt dưới đây tính từ 1.

| Lượt | Nội dung cần đối chiếu |
|---|---|
| 1–2 | Tra giá và so sánh hai sản phẩm của Task 9. |
| 3–5 | Tư vấn size và hỏi thêm số đo còn thiếu của Task 10. |
| 6–12 | Thu thập thông tin, báo giá 2 áo, đổi thành 3 áo, từ chối mã cũ, xác nhận mã mới và thử xác nhận lại. Kiểm tra mã đơn nháp để phát hiện tạo trùng. |
| 13–19 | Mã sản phẩm lạ, đổi sang biến thể hết hàng, số lượng âm và thử dùng lại báo giá trước khi đổi. |
| 20–24 | Hủy yêu cầu hoặc trì hoãn quyết định mua. |

Mảng `differences` rỗng sau khi chuẩn hóa mã phát sinh. Xem riêng 3 lượt trong `after_restart` để kiểm tra việc mất phiên khi khởi động lại và mục `pytest` để đối chiếu số test, lỗi và cảnh báo.

### 7.2. Minh chứng chạy trên máy Windows

**Image và container.** Docker Desktop hiển thị image `for-her-fashion-ai-ai` và container `ai-1` đang chạy. [Kết quả docker compose ps và docker compose images](docker_evidence/compose.txt) cho biết trạng thái `healthy` và địa chỉ truy cập từ máy chủ `127.0.0.1:8000`.

![Docker Desktop hiển thị image 4e981ba1a27d](docker_evidence/01_docker_image.png)

![Docker Desktop hiển thị ai-1 và cổng 8000](docker_evidence/02_docker_container.png)

![Kết quả kiểm tra trạng thái và image bằng Compose](docker_evidence/03_container_status.png)

**Swagger và sức khỏe dịch vụ.** Trang `/docs` hiển thị hai endpoint. Truy cập trực tiếp `/health` trả về `status=ok` và `mode=mock`.

![Swagger UI của For Her Fashion AI Service](docker_evidence/04_swagger_docs.png)

![Phản hồi JSON của GET /health](docker_evidence/05_health_check.png)

**Báo giá thử.** Trong một phiên riêng khi chụp ảnh, PowerShell gửi yêu cầu báo giá 2 áo AO0839 trắng size M. API trả HTTP 200, đơn giá 350.000 đồng, thành tiền 700.000 đồng và trạng thái `PENDING_CONFIRMATION`. Mã báo giá của phiên này khác mã trong 24 lượt trên. Xem [yêu cầu và phản hồi đầy đủ](docker_evidence/orchestrate.txt).

![Trích log POST /v1/ai/orchestrate với thẻ báo giá chờ xác nhận](docker_evidence/06_orchestrate_api.png)

**Kiểm thử hồi quy.** Lần chạy lại trong container tạm đạt 233 test trong 8,11 giây. [Log pytest](docker_evidence/pytest.txt) ghi nhận một cảnh báo do Starlette TestClient dùng tên cũ của BlockingPortal trong AnyIO.

![Kết quả pytest trong Docker](docker_evidence/07_pytest_result.png)

Ảnh 01–02 chụp Docker Desktop, ảnh 04–05 chụp trang dịch vụ. Ảnh 03, 06 và 07 chụp các tệp kết quả mở bằng trình duyệt.

## 8. Xử lý lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Không tìm thấy docker hoặc lỗi docker_engine | Mở Docker Desktop, đợi Engine hoạt động, mở lại PowerShell và kiểm tra docker version có cả Client lẫn Server. |
| Cổng 8000 đã bị chiếm | Đổi AI_HOST_PORT và cập nhật $baseUrl trong mục 2 rồi chạy lại Compose. Không dừng dịch vụ khác khi chưa xác định chủ sở hữu. |
| Container unhealthy | Đọc docker compose logs --tail 100 ai, kiểm tra biến môi trường và sự hiện diện của hai JSON. Build lại nếu đổi dữ liệu. |
| Swagger mở được nhưng chức năng mẫu không hoạt động | Kiểm tra SALES_FIXTURE_ENABLED=true và LLM_MODE=mock trong terminal dùng để chạy Compose, sau đó chạy lại docker compose up -d --wait ai. |
| HTTP 401 hoặc 422 | Với 401, kiểm tra X-Service-Key. Với 422, đối chiếu JSON và kiểu dữ liệu trên Swagger. |
| Chữ tiếng Việt sai dấu | Chạy hàm giải mã UTF-8 ở mục 4.2, đối chiếu reply_text trên Swagger. |
| Build hoặc cài pytest không tải được thư viện | Kiểm tra kết nối Docker Hub và PyPI, cấu hình proxy của Docker Desktop và log tải gói. |
