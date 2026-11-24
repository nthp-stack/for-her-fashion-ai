"""Circuit breaker cho từng nhà cung cấp LLM (review 2.3).

CLOSED  : gọi bình thường, ghi nhận kết quả trong cửa sổ trượt.
OPEN    : tỷ lệ lỗi trong cửa sổ vượt ngưỡng (mặc định 15%) và đủ số lượt tối thiểu
          → chặn gọi provider này trong `open_seconds`, chuyển sang provider dự phòng.
HALF_OPEN: hết thời gian chặn → cho 1 lượt thử; thành công thì CLOSED, lỗi thì OPEN lại.
"""
from __future__ import annotations

import time
from collections import deque
from typing import Callable


class CircuitBreaker:
    def __init__(self, name: str, failure_rate: float = 0.15, min_requests: int = 10,
                 window_seconds: float = 60.0, open_seconds: float = 30.0,
                 clock: Callable[[], float] = time.monotonic):
        self.name = name
        self.failure_rate = failure_rate
        self.min_requests = min_requests
        self.window_seconds = window_seconds
        self.open_seconds = open_seconds
        self.clock = clock
        self._events: deque[tuple[float, bool]] = deque()
        self._opened_at: float | None = None
        self._trial_in_flight = False

    # ------------------------------------------------------------------ state
    @property
    def state(self) -> str:
        if self._opened_at is None:
            return "closed"
        if self.clock() - self._opened_at >= self.open_seconds:
            return "half_open"
        return "open"

    def allow(self) -> bool:
        st = self.state
        if st == "closed":
            return True
        if st == "half_open" and not self._trial_in_flight:
            self._trial_in_flight = True
            return True
        return False

    # ---------------------------------------------------------------- results
    def record(self, ok: bool) -> None:
        now = self.clock()
        if self.state == "half_open" or self._trial_in_flight:
            self._trial_in_flight = False
            if ok:
                self._opened_at = None
                self._events.clear()
            else:
                self._opened_at = now
            return
        self._events.append((now, ok))
        while self._events and now - self._events[0][0] > self.window_seconds:
            self._events.popleft()
        total = len(self._events)
        failures = sum(1 for _, good in self._events if not good)
        if total >= self.min_requests and failures / total > self.failure_rate:
            self._opened_at = now

    def snapshot(self) -> dict:
        total = len(self._events)
        failures = sum(1 for _, good in self._events if not good)
        return {"provider": self.name, "state": self.state, "window_requests": total,
                "window_failures": failures}
