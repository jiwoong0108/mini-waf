# Mini WAF

FastAPI 기반의 교육용 애플리케이션 레벨 웹 방화벽입니다. 요청을 검사해 SQL Injection, XSS, 민감 경로, IP 차단, 과도한 요청을 차단하고 관제용 이벤트 API를 제공합니다.

## 실행

```bash
docker compose up -d --build
```

확인:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/demo
curl "http://localhost:8000/demo?q=1%27%20OR%201%3D1"
curl http://localhost:8000/admin/events
```

## 테스트

```bash
python -m pip install -r requirements.txt
pytest -q
```

## 주요 API

- `GET /health`: 상태 확인
- `GET /demo`: 허용 요청 테스트
- `GET /admin/events`: 차단 이벤트 조회
- `GET /admin/summary`: 관제 요약
- `POST /admin/blocked-ips/{ip}`: IP 차단
- `DELETE /admin/blocked-ips/{ip}`: IP 차단 해제

이 프로젝트는 학습용 WAF이며 상용 보안 제품을 대체하지 않습니다.
