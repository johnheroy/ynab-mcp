"""
HTTP transport wrapper for ynab-mcp-server.

Imports the upstream MCP server (which only supports stdio) and exposes it
over Streamable HTTP so it can run as a Render private service.

The upstream ynab-mcp-server registers all its tools on a global `Server`
instance at import time. We reuse that instance and wire it to the
StreamableHTTPSessionManager for stateless HTTP operation.
"""

import contextlib
import logging
import os
from collections.abc import AsyncIterator

import uvicorn
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.applications import Starlette
from starlette.routing import Mount
from starlette.types import Receive, Scope, Send

# Importing this module triggers tool registration on the global `server` object.
from ynab_mcp_server.server import server as mcp_server  # noqa: F401

logger = logging.getLogger(__name__)


def create_app() -> Starlette:
    """Create the Starlette ASGI app with MCP Streamable HTTP transport."""

    session_manager = StreamableHTTPSessionManager(
        app=mcp_server,
        event_store=None,
        json_response=True,
        stateless=True,
    )

    async def handle_streamable_http(
        scope: Scope, receive: Receive, send: Send
    ) -> None:
        await session_manager.handle_request(scope, receive, send)

    @contextlib.asynccontextmanager
    async def lifespan(app: Starlette) -> AsyncIterator[None]:
        async with session_manager.run():
            logger.info("ynab-mcp HTTP server started")
            try:
                yield
            finally:
                logger.info("ynab-mcp HTTP server shutting down")

    starlette_app = Starlette(
        debug=False,
        routes=[
            Mount("/mcp", app=handle_streamable_http),
        ],
        lifespan=lifespan,
    )

    return starlette_app


app = create_app()


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "10000"))

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    uvicorn.run(app, host=host, port=port)
