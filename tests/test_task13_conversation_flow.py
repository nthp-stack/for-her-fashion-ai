
"""Task 13.1 - Kiểm thử luồng hội thoại của AI Orchestrator.

Phạm vi:
- Tiếp nhận và chuyển history vào LLM đúng thứ tự.
- Hỗ trợ request có và không có history trên nhánh sử dụng LLM.
- Kiểm tra giới hạn và validation của history.
- Che thông tin cá nhân trong history trước khi gửi LLM.
- Sử dụng dữ liệu sản phẩm đã xác thực từ RequestContext.
- Không ghi đè mã sản phẩm khách đang yêu cầu.
- Không tự tạo thông tin sản phẩm khi thiếu dữ liệu xác thực.
- Kiểm tra prompt có hướng dẫn theo intent.

Không kiểm thử lưu trữ hội thoại lâu dài vì thuộc phạm vi Context và CRM Lite.
"""

from app.prompts import build_system
from app.prompts.intents import instruction_for

from .conftest import FakeLLM, body, completion

URL = "/v1/ai/orchestrate"

D01 = {
    "code": "D01",
    "name": "Đầm D01",
    "price": 550000,
    "in_stock": True,
    "colors": ["đỏ", "đen"],
    "sizes": ["S", "M", "L"],
}


def test_conversation_history_is_forwarded_to_llm(client, live):
    """History được chuyển vào LLM và giữ đúng thứ tự."""
    fake = live(
        FakeLLM(
            completion("Dạ mẫu D01 có giá 550.000đ ạ.")
        )
    )

    history = [
        {"role": "user", "content": "Chị đang xem mẫu D01."},
        {"role": "assistant", "content": "Dạ em hỗ trợ chị ạ."},
    ]

    response = client.post(
        URL,
        json=body(
            "Mẫu này giá bao nhiêu?",
            history=history,
            context={"product": D01},
        ),
    )

    assert response.status_code == 200
    assert len(fake.calls) == 1

    sent_messages = fake.calls[0]["messages"]
    contents = [item["content"] for item in sent_messages]

    first_history_index = next(
        i for i, content in enumerate(contents)
        if "Chị đang xem mẫu D01." in content
    )
    second_history_index = next(
        i for i, content in enumerate(contents)
        if "Dạ em hỗ trợ chị ạ." in content
    )

    assert first_history_index < second_history_index
    assert sent_messages[first_history_index]["role"] == "user"
    assert sent_messages[second_history_index]["role"] == "assistant"


def test_empty_history_is_supported_on_llm_path(client, live):
    """Tin nhắn đầu tiên vẫn được gửi LLM khi không có history."""
    fake = live(
        FakeLLM(
            completion("Dạ em có thể hỗ trợ chị ạ.")
        )
    )

    response = client.post(
        URL,
        json=body(
            "Tôi có một câu hỏi",
            history=[],
        ),
    )

    assert response.status_code == 200
    assert len(fake.calls) == 1

    messages = fake.calls[0]["messages"]

    assert messages[-1]["role"] == "user"
    assert messages[-1]["content"] == "Tôi có một câu hỏi"


def test_maximum_six_history_turns_are_accepted(client, live):
    """API chấp nhận tối đa 6 lượt history theo schema."""
    fake = live(
        FakeLLM(
            completion("Dạ em hỗ trợ chị ạ.")
        )
    )

    history = [
        {
            "role": "assistant",
            "content": f"Phản hồi trước đó số {i}.",
        }
        for i in range(6)
    ]

    response = client.post(
        URL,
        json=body(
            "Tôi có một câu hỏi",
            history=history,
        ),
    )

    assert response.status_code == 200
    assert len(fake.calls) == 1


def test_more_than_six_history_turns_are_rejected(client):
    """API từ chối history vượt quá MAX_HISTORY = 6."""
    history = [
        {
            "role": "assistant",
            "content": f"Phản hồi số {i}.",
        }
        for i in range(7)
    ]

    response = client.post(
        URL,
        json=body(
            "Tôi có một câu hỏi",
            history=history,
        ),
    )

    assert response.status_code == 422


def test_invalid_history_role_is_rejected(client):
    """History chỉ chấp nhận role user hoặc assistant."""
    response = client.post(
        URL,
        json=body(
            "Tôi có một câu hỏi",
            history=[
                {
                    "role": "system",
                    "content": "Nội dung không hợp lệ.",
                }
            ],
        ),
    )

    assert response.status_code == 422


def test_blank_history_content_is_rejected(client):
    """API từ chối nội dung history rỗng hoặc chỉ chứa khoảng trắng."""
    response = client.post(
        URL,
        json=body(
            "Tôi có một câu hỏi",
            history=[
                {
                    "role": "user",
                    "content": "   ",
                }
            ],
        ),
    )

    assert response.status_code == 422


def test_conversation_history_pii_is_masked_before_llm(client, live):
    """Thông tin cá nhân trong history phải được che trước khi gửi LLM."""
    fake = live(
        FakeLLM(
            completion("Dạ em đã nhận được thông tin của chị ạ.")
        )
    )

    history = [
        {
            "role": "user",
            "content": "Số điện thoại của chị là 0901234567.",
        },
        {
            "role": "assistant",
            "content": "Dạ em đã tiếp nhận thông tin ạ.",
        },
        {
            "role": "user",
            "content": "Email của chị là khachhang@example.com.",
        },
    ]

    response = client.post(
        URL,
        json=body(
            "Mẫu D01 giá bao nhiêu?",
            history=history,
            context={"product": D01},
        ),
    )

    assert response.status_code == 200
    assert len(fake.calls) == 1

    # Kiểm tra toàn bộ payload thực tế gửi tới LLM.
    serialized_payload = str(fake.calls[0])

    assert "0901234567" not in serialized_payload
    assert "khachhang@example.com" not in serialized_payload

    assert "[PHONE]" in serialized_payload
    assert "[EMAIL]" in serialized_payload


def test_verified_product_context_is_used_when_message_has_no_product_code(
    client, live
):
    """Dùng sản phẩm đã xác thực trong context khi khách không nhắc mã."""
    fake = live(
        FakeLLM(
            completion("Dạ mẫu Đầm D01 có giá 550.000đ ạ.")
        )
    )

    response = client.post(
        URL,
        json=body(
            "Mẫu này giá bao nhiêu?",
            context={"product": D01},
        ),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["entities"]["product_code"] == "D01"
    assert len(fake.calls) == 1

    sent_messages = str(fake.calls[0]["messages"])

    assert "D01" in sent_messages
    assert "Đầm D01" in sent_messages
    assert "550000" in sent_messages


def test_explicit_product_code_is_not_overwritten_by_context(client):
    """Mã sản phẩm khách yêu cầu phải được ưu tiên hơn mã trong context."""
    response = client.post(
        URL,
        json=body(
            "Mẫu AO0998 giá bao nhiêu?",
            context={"product": D01},
        ),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["entities"]["product_code"] == "AO0998"
    assert data["status"] == "need_backend_data"
    assert "550000" not in data["reply_text"]


def test_missing_verified_product_does_not_invent_price(client):
    """Không tự tạo giá khi chưa có dữ liệu sản phẩm xác thực."""
    response = client.post(
        URL,
        json=body("Mẫu AO9999 giá bao nhiêu?"),
    )

    assert response.status_code == 200

    data = response.json()
    reply = data["reply_text"].lower()

    assert data["status"] == "need_backend_data"
    assert data["entities"]["product_code"] == "AO9999"

    # Không được tự đưa ra giá khi chưa có dữ liệu xác thực.
    assert "550" not in reply
    assert "vnd" not in reply
    assert "đồng" not in reply
    assert "₫" not in reply


def test_prompt_contains_instruction_for_intent():
    """System prompt phải chứa hướng dẫn tương ứng với intent."""
    intent = "size_advice"

    prompt = build_system(
        intent,
        {
            "size_recommendation": {
                "recommended_size": "M",
            }
        },
    )

    expected_instruction = instruction_for(intent)

    assert expected_instruction in prompt
    assert "DỮ LIỆU XÁC THỰC" in prompt
    assert '"recommended_size": "M"' in prompt
