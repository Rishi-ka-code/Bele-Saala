"""urllib with a proper CA bundle (python.org macOS builds ship without one)."""
import ssl
import urllib.request

try:
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:                     # pragma: no cover
    _CTX = ssl.create_default_context()


UA = "BELE-SAALA/1.0"   # some government APIs (data.gov.in) silently drop Python's default user agent


def urlopen(req, timeout: int = 20):
    if isinstance(req, str):
        req = urllib.request.Request(req)
    if not req.has_header("User-agent"):
        req.add_header("User-Agent", UA)
    return urllib.request.urlopen(req, timeout=timeout, context=_CTX)
