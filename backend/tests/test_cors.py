import pytest


@pytest.mark.parametrize(
    "origin, allowed",
    [("http://localhost:5173", "http://localhost:5173"), ("http://evil.example", None)],
)
def test_only_the_frontend_origin_is_allowed(client, origin, allowed):
    response = client.options(
        "/api/auth/login",
        headers={"Origin": origin, "Access-Control-Request-Method": "POST"},
    )

    assert response.headers.get("access-control-allow-origin") == allowed
