class SensitiveApiNoCacheMiddleware:
    """Prevent browsers and intermediary caches from storing sensitive API responses."""

    SENSITIVE_PREFIXES = ('/api/admin/', '/api/auth/', '/api/csrf/')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.path.startswith(self.SENSITIVE_PREFIXES):
            response['Cache-Control'] = 'no-store, private'
            response['Pragma'] = 'no-cache'
        return response
