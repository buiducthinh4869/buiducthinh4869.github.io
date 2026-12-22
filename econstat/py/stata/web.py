"""Synchronous HTTP fetch inside a Pyodide web worker (used by `use "https://..."`)."""


def fetch_bytes(url):
    try:
        import js  # Pyodide only
    except ImportError:                      # local engine: ordinary Python
        if not str(url).lower().startswith(('http://', 'https://')):
            raise RuntimeError('only http and https addresses are supported')
        from urllib.request import Request, urlopen
        with urlopen(Request(url, headers={'User-Agent': 'EconStat'}), timeout=60) as r:  # noqa: S310
            return r.read()
    xhr = js.XMLHttpRequest.new()
    xhr.open('GET', url, False)
    xhr.responseType = 'arraybuffer'
    xhr.send(None)
    if xhr.status != 200:
        raise RuntimeError(f'HTTP {xhr.status}')
    return bytes(js.Uint8Array.new(xhr.response).to_py())
