"""Disk-backed PNG cache with stale-while-revalidate.

Cached plots survive server restarts and deploys. A plot between one hour
and one day old is served instantly while a fresh one generates in the
background. Older than that, or invalidated because the data changed, it is
regenerated before the response.

Usage in a route:
    @router.get("/plot_foo")
    def plot_foo(
        background_tasks: BackgroundTasks,
        current_user=Depends(...), db=Depends(...),
    ):
        def generate() -> BytesIO:
            ...
            return buf
        return cached_png(f"foo_{current_user.user_id}", generate, background_tasks)

Invalidate when data changes (e.g. after a successful POST):
    from app.core.plot_cache import invalidate_cache
    invalidate_cache(f"foo_{current_user.user_id}")
"""
import hashlib
import json
import logging
import os
import time
from io import BytesIO
from pathlib import Path
from fastapi import BackgroundTasks
from fastapi.responses import StreamingResponse

from app.core.atomic import atomic_write

logger = logging.getLogger(__name__)

CACHE_DIR = Path(os.getenv("PLOT_CACHE_DIR", "/opt/foodbodyconnection/plot_cache"))
FRESH_TTL = 3600  # seconds — serve without regenerating for 1 hour
# Past this, an old plot is not served even once: it is regenerated before the
# response. Stale-while-revalidate is only honest when "stale" means minutes.
# Without a bound, a plot viewed every few weeks always showed the previous
# visit's data — the triptan chart served an October image on 24 December.
# invalidate_cache sets ts=0, so an invalidated entry is always past this.
MAX_STALE = 86400  # seconds


def _png_path(key: str) -> Path:
    return CACHE_DIR / f"{hashlib.md5(key.encode()).hexdigest()}.png"


def _meta_path(key: str) -> Path:
    return CACHE_DIR / f"{hashlib.md5(key.encode()).hexdigest()}.json"


def _atomic_write(path: Path, data: bytes) -> None:
    """Replace a cache file in one indivisible step.

    Without this, a reader arriving mid-write gets a short or empty file — a
    corrupt PNG, which the browser drops silently with no server-side error.
    See app.core.atomic for why renaming is the only thing that can work here.
    """
    atomic_write(path, data)


def _read(key: str) -> tuple[bytes | None, float]:
    """Return (data, age_seconds). data=None if no cache entry exists."""
    try:
        png, meta = _png_path(key), _meta_path(key)
        if png.exists() and meta.exists():
            ts = json.loads(meta.read_text())["ts"]
            data = png.read_bytes()
            # A cached entry that is somehow empty is worse than no entry: it
            # would be served as a broken image. Treat it as a miss.
            if not data:
                return None, float("inf")
            return data, time.time() - ts
    except Exception:
        pass
    return None, float("inf")


def _write(key: str, data: bytes) -> None:
    # PNG first, then the timestamp. If a reader lands between the two it sees
    # the new image with the old timestamp — it serves a correct plot and
    # schedules a needless refresh. The other order would serve a stale image
    # while claiming it is fresh.
    _atomic_write(_png_path(key), data)
    _atomic_write(_meta_path(key),
                  json.dumps({"ts": time.time(), "key": key}).encode())


def invalidate_cache(key: str) -> None:
    """Mark a cache entry as out of date. The next request regenerates it
    before responding, so new data is never hidden behind the old plot."""
    meta = _meta_path(key)
    if meta.exists():
        _atomic_write(meta, json.dumps({"ts": 0, "key": key}).encode())


def cached_png(
    key: str,
    generate_fn,
    background_tasks: BackgroundTasks | None = None,
) -> StreamingResponse:
    data, age = _read(key)

    if data is not None and age < FRESH_TTL:
        return _response(data)

    if data is not None and age < MAX_STALE and background_tasks is not None:
        # Slightly stale — return old plot immediately, regenerate behind the scenes
        def _regen():
            try:
                _write(key, generate_fn().getvalue())
                logger.info("Background cache refresh done: %s", key)
            except Exception as e:
                logger.error("Background cache refresh failed %s: %s", key, e)

        background_tasks.add_task(_regen)
        return _response(data)

    # No cache, too old, or invalidated by new data — generate synchronously
    buf = generate_fn()
    data = buf.getvalue()
    _write(key, data)
    return _response(data)


def _response(data: bytes) -> StreamingResponse:
    return StreamingResponse(
        BytesIO(data), media_type="image/png",
        headers={"Cache-Control": "private, max-age=300"},
    )
