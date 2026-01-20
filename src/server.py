# Copyright (c) 2026 Dedalus Labs, Inc. and its contributors
# SPDX-License-Identifier: MIT

"""MCP server entrypoint.

Exposes read-only X/Twitter tools via Dedalus MCP framework.
Credentials (bearer token) provided by clients at runtime via token exchange.
"""

import os

from dedalus_mcp import MCPServer
from dedalus_mcp.server import TransportSecuritySettings

from smoke import smoke_tools
from x import x, x_tools


def create_server() -> MCPServer:
    """Create MCP server with current env config.

    Set DEDALUS_AS_URL="" to disable auth for local testing.
    """
    as_url = os.getenv("DEDALUS_AS_URL", "https://as.dedaluslabs.ai")
    kwargs: dict = {
        "name": "x-mcp",
        "connections": [x],
        "http_security": TransportSecuritySettings(enable_dns_rebinding_protection=False),
        "streamable_http_stateless": True,
    }
    if as_url:  # Only add auth if URL is non-empty
        kwargs["authorization_server"] = as_url
    return MCPServer(**kwargs)


async def main() -> None:
    """Start MCP server."""
    server = create_server()
    server.collect(*smoke_tools, *x_tools)
    await server.serve(port=8080)
