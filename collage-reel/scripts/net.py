"""Polite requests with retries; every answer is cached so a run repeats offline."""
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

import common

UA = "collage-reel/1.0 (Claude Code skill; python-urllib)"
_last = [0.0]


def cache_file(p, url):
    return common.path(p, "research", "cache", hashlib.sha256(url.encode()).hexdigest()[:24])


def get(p, url, params=None, refresh=False, binary=False, pause=1.0):
    """Fetch url (cached under PROJECT/research/cache)."""
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    f = cache_file(p, url)
    if os.path.exists(f) and not refresh:
        with open(f, "rb") as h:
            data = h.read()
        return data if binary else data.decode("utf-8", "replace")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(6):
        wait = _last[0] + pause - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 5:
                common.fail("HTTP %s for %s" % (e.code, url))
            retry = e.headers.get("Retry-After", "")
            if retry.isdigit() and int(retry) > 300:
                common.fail("rate limit at %s; try again in %d minutes" % (url, int(retry) // 60))
            time.sleep(min(120, int(retry) if retry.isdigit() else 5 * 2 ** attempt))
        except (urllib.error.URLError, OSError) as e:
            if attempt == 5:
                common.fail("cannot reach %s (%s)" % (url, e))
            time.sleep(3 * (attempt + 1))
    with open(f, "wb") as h:
        h.write(data)
    return data if binary else data.decode("utf-8", "replace")


def api(p, host, params, refresh=False):
    """A MediaWiki call. An error answer (they arrive as HTTP 200) is retried, never cached."""
    params = dict(params, format="json", formatversion="2")
    url = "https://%s/w/api.php?%s" % (host, urllib.parse.urlencode(params))
    for attempt in range(6):
        data = json.loads(get(p, url, refresh=refresh))
        err = data.get("error")
        if not err:
            return data
        os.remove(cache_file(p, url))
        code = err.get("code", "")
        if not any(k in code for k in ("busy", "ratelimit", "maxlag", "readonly", "timeout")) or attempt == 5:
            common.fail("%s answered: %s" % (host, err.get("info", code)))
        time.sleep(5 * 2 ** attempt)
