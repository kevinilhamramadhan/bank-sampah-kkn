import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

# Rate limit sederhana per-IP di memori proses (cukup untuk skala bank sampah;
# dengan beberapa worker uvicorn, limit efektifnya = limit x jumlah worker).
_MAX_PER_MINUTE = 30
_hits: dict[str, deque] = defaultdict(deque)


def rate_limit_auth(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()

    q = _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= _MAX_PER_MINUTE:
        raise HTTPException(429, "Terlalu banyak permintaan. Tunggu sebentar lalu coba lagi.")
    q.append(now)

    # jaga-jaga biar dict tidak tumbuh tanpa batas
    if len(_hits) > 10_000:
        for key in [k for k, v in _hits.items() if not v or now - v[-1] > 60]:
            del _hits[key]
