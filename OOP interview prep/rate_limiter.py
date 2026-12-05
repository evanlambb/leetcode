from collections import defaultdict, deque

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.users = defaultdict(deque)
        self.max_requests = max_requests
        self.window_seconds = window_seconds


# Window boundary: a previous request at t_prev is still active at time t if t - t_prev is strictly 
# less than window_seconds. Once t - t_prev equals or exceeds window_seconds, it has expired.

# timestamp - 

    def allow_request(self, user_id: str, timestamp: int) -> bool:
        h = self.users[user_id]

        # they want to insert another 
        while len(h) > 0 and timestamp - h[0] >= self.window_seconds:
            h.popleft()
        if len(h) >= self.max_requests:
            return False
        else:
            h.append(timestamp) 
            return True


# --- Basic Test Cases ---
if __name__ == "__main__":
    rl = RateLimiter(max_requests=3, window_seconds=10)

    # Basic quota enforcement
    assert rl.allow_request("u1", 1) is True
    assert rl.allow_request("u1", 2) is True
    assert rl.allow_request("u1", 5) is True
    assert rl.allow_request("u1", 8) is False   # 4th request in window [1, 8]

    # User isolation
    assert rl.allow_request("u2", 8) is True

    # Exact boundary expiration (11 - 1 == 10, so timestamp 1 expired)
    assert rl.allow_request("u1", 11) is True
    assert rl.allow_request("u1", 11) is False  # Active: 2, 5, 11

    # Duplicate timestamps within quota
    rl2 = RateLimiter(max_requests=2, window_seconds=5)
    assert rl2.allow_request("u1", 10) is True
    assert rl2.allow_request("u1", 10) is True
    assert rl2.allow_request("u1", 10) is False
    assert rl2.allow_request("u1", 15) is True  # Both timestamp 10s expired

    print("All tests passed.")