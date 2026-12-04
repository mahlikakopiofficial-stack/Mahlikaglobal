def test_fastapi_app_imports_and_has_health_route():
    from app.main import app
    paths = {route.path for route in app.routes}
    assert "/" in paths
    assert "/api/health" in paths
    assert "/api/youtube/live/prepare" in paths
    assert "/api/publish/youtube/drafts/{draft_id}" in paths
