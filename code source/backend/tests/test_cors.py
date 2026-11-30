"""Tests for CORS origin restrictions (T06)."""


class TestCORSOrigins:
    """Verify that only configured origins receive CORS headers."""

    def test_disallowed_origin_gets_no_cors_header(self, client):
        """An unknown origin must NOT receive Access-Control-Allow-Origin."""
        response = client.options(
            '/api/v1/majors',
            headers={
                'Origin': 'http://evil.test',
                'Access-Control-Request-Method': 'GET',
            },
        )
        assert response.headers.get('Access-Control-Allow-Origin') is None

    def test_allowed_origin_gets_cors_header(self, client):
        """A configured origin must receive Access-Control-Allow-Origin."""
        response = client.options(
            '/api/v1/majors',
            headers={
                'Origin': 'http://localhost:3000',
                'Access-Control-Request-Method': 'GET',
            },
        )
        assert response.headers.get('Access-Control-Allow-Origin') == 'http://localhost:3000'
