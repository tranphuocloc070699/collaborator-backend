"""Work around aiomysql event loop mismatch during teardown.

When pytest-asyncio finalizers run, the current event loop can differ from the
loop that created an aiomysql connection, which makes ``rollback`` raise
``RuntimeError``.  The helper below proxies rollback onto the original loop
when possible, or force-closes the connection as a fallback.
"""

from __future__ import annotations

import asyncio
from typing import Awaitable, Callable

import aiomysql


_Rollback = Callable[[aiomysql.connection.Connection], Awaitable[None]]
_original: _Rollback | None = None


async def _run_on_loop(loop: asyncio.AbstractEventLoop, coro: Awaitable[None]) -> None:
    """Execute *coro* on *loop*, bridging between loops safely."""
    if loop.is_closed():  # pragma: no cover - defensive guard
        await coro
        return
    try:
        future = asyncio.run_coroutine_threadsafe(coro, loop)
        await asyncio.wrap_future(future)
    except RuntimeError:
        # run_coroutine_threadsafe can fail if the loop is not running yet.
        await coro


async def _patched_rollback(self: aiomysql.connection.Connection) -> None:
    assert _original is not None
    current_loop = asyncio.get_running_loop()
    target_loop: asyncio.AbstractEventLoop = getattr(self, "_loop", current_loop)

    async def invoke_original() -> None:
        await _original(self)

    if target_loop is current_loop:
        await invoke_original()
        return

    try:
        await _run_on_loop(target_loop, invoke_original())
    except RuntimeError as exc:  # pragma: no cover - defensive cleanup
        if "attached to a different loop" not in str(exc):
            raise
        try:
            await self.ensure_closed()
        except Exception:
            pass


def apply_patch() -> None:
    global _original
    if _original is not None:
        return
    _original = aiomysql.connection.Connection.rollback  # type: ignore[attr-defined]
    aiomysql.connection.Connection.rollback = _patched_rollback  # type: ignore[attr-defined]


apply_patch()

