from rest_framework.throttling import SimpleRateThrottle


class BaseIPRateThrottle(SimpleRateThrottle):
    """Per-client-IP rate throttle honoring DRF NUM_PROXIES behind reverse proxies."""

    def get_cache_key(self, request, view):
        return self.cache_format % {
            'scope': self.scope,
            'ident': self.get_ident(request),
        }


class LoginRateThrottle(BaseIPRateThrottle):
    scope = 'login'


class ContactRateThrottle(BaseIPRateThrottle):
    scope = 'contact'
