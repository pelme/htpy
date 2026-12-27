from __future__ import annotations

import typing as t
from collections.abc import (
    AsyncIterable,
    AsyncIterator,
    Awaitable,
    Iterable,
    Mapping,
)

import markupsafe

from ._types import HasHtml, KnownInvalidChildren, Node

if t.TYPE_CHECKING:
    from ._contexts import Context


async def aiter_chunks_node(
    x: Node, context: Mapping[Context[t.Any], t.Any] | None
) -> AsyncIterator[str]:
    from ._elements import BaseElement

    while True:
        if isinstance(x, Awaitable):
            x = await x
            continue

        if not isinstance(x, BaseElement) and callable(x):
            x = x()
            continue

        break

    if x is None:
        return

    if x is True:
        return

    if x is False:
        return

    if hasattr(x, "aiter_chunks"):
        async for chunk in x.aiter_chunks(context):
            yield chunk
    elif isinstance(x, str | HasHtml):
        yield str(markupsafe.escape(x))
    elif isinstance(x, int):
        yield str(x)
    elif isinstance(x, Iterable) and not isinstance(x, KnownInvalidChildren):
        for child in x:
            async for chunk in aiter_chunks_node(child, context):
                yield chunk
    elif isinstance(x, AsyncIterable):
        async for child in x:
            async for chunk in aiter_chunks_node(child, context):
                yield chunk
    else:
        raise TypeError(f"{x!r} is not a valid child element")
