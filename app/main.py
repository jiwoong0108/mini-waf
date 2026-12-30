import re
import time
import uuid
from collections import defaultdict, deque
from typing import Deque

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="Mini WAF", version="0.1.0")

RULES = {
    "SQL_INJECTION": re.compile(r"(?:union\s+select|or\s+1\s*=\s*1|drop\s+table|--|/\*)", re.I),
    "XSS": re.compile(r"(?:<script|javascript:|onerror\s*=|onload\s*=)", re.I),
    "SENSITIVE_PATH": re.compile(r"(?:^|/)(?:\.env|\.git|wp-admin|admin/config)", re.I),
}
REQUESTS: dict[str, Deque[float]] = defaultdict(deque)
EVENTS: Deque[dict] = deque(maxlen=500)
BLOCKED_IPS: set[str] = set()
RATE_LIMIT = 30
WINDOW_SECONDS = 60


def record_event(request_id: str, request: Request, action: str, rule: str, status: int):
    event = {
        "request_id": request_id,
        "method": request.method,
        "path": request.url.path,
        "client_ip": request.client.host if request.client else "unknown",
        "action": action,
        "rule": rule,
        "status": status,
        "created_at": time.time(),
    }
    EVENTS.appendleft(event)
    return event


def inspect(request: Request) -> str | None:
    path_and_query = str(request.url)
    for rule, pattern in RULES.items():
        if pattern.search(path_and_query):
            return rule
    return None


@app.middleware("http")
async def waf_middleware(request: Request, call_next):
    started = time.perf_counter()
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    client_ip = request.client.host if request.client else "unknown"

    if client_ip in BLOCKED_IPS:
        record_event(request_id, request, "BLOCK", "IP_BLOCKED", 403)
        response = JSONResponse({"code": "WAF_BLOCKED", "message": "차단된 IP입니다.", "rule": "IP_BLOCKED"}, 403)
    else:
        now = time.time()
        recent = REQUESTS[client_ip]
        while recent and recent[0] <= now - WINDOW_SECONDS:
            recent.popleft()
        recent.append(now)
        rule = inspect(request)
        if rule:
            record_event(request_id, request, "BLOCK", rule, 403)
            response = JSONResponse({"code": "WAF_BLOCKED", "message": "의심스러운 요청이 차단되었습니다.", "rule": rule}, 403)
        elif len(recent) > RATE_LIMIT:
            record_event(request_id, request, "BLOCK", "RATE_LIMIT", 429)
            response = JSONResponse({"code": "WAF_RATE_LIMITED", "message": "요청이 너무 많습니다.", "rule": "RATE_LIMIT"}, 429, headers={"Retry-After": str(WINDOW_SECONDS)})
        else:
            response = await call_next(request)

    response.headers["X-Request-ID"] = request_id
    response.headers["X-WAF-Action"] = "BLOCK" if response.status_code in (403, 429) else "ALLOW"
    response.headers["X-Process-Time"] = f"{(time.perf_counter() - started) * 1000:.2f}ms"
    return response


@app.get("/")
async def root():
    return {"service": "mini-waf", "status": "ok"}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/demo")
async def demo():
    return {"message": "요청이 허용되었습니다."}


@app.get("/admin/events")
async def events():
    return {"items": list(EVENTS), "total": len(EVENTS)}


@app.get("/admin/summary")
async def summary():
    blocked = sum(1 for event in EVENTS if event["action"] == "BLOCK")
    return {"total_events": len(EVENTS), "blocked_events": blocked, "blocked_ips": len(BLOCKED_IPS)}


@app.post("/admin/blocked-ips/{ip}", status_code=201)
async def block_ip(ip: str):
    BLOCKED_IPS.add(ip)
    return {"ip": ip, "blocked": True}


@app.delete("/admin/blocked-ips/{ip}")
async def unblock_ip(ip: str):
    BLOCKED_IPS.discard(ip)
    return {"ip": ip, "blocked": False}
