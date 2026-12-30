from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_and_allowed_request():
    assert client.get("/health").json()["status"] == "ok"
    response = client.get("/demo")
    assert response.status_code == 200
    assert response.headers["X-WAF-Action"] == "ALLOW"


def test_sql_injection_is_blocked():
    response = client.get("/demo?q=1%27%20OR%201%3D1")
    assert response.status_code == 403
    assert response.json()["rule"] == "SQL_INJECTION"


def test_xss_is_blocked():
    response = client.get("/demo?q=%3Cscript%3Ealert(1)%3C/script%3E")
    assert response.status_code == 403
    assert response.json()["rule"] == "XSS"
