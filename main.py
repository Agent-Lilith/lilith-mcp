#!/usr/bin/env python3
"""
Lilith MCP - Unified MCP servers for personal data sources.

Usage:
    python -m lilith-mcp whatsapp [--transport stdio|http] [--port 8000]
    python -m lilith-mcp email [--transport stdio|http] [--port 8001]
    python -m lilith-mcp browser [--transport stdio|http] [--port 8002]

Or via uv:
    uv run -m lilith-mcp whatsapp
    uv run -m lilith-mcp email
    uv run -m lilith-mcp browser
"""

import argparse
import os
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lilith MCP - Unified MCP servers for personal data"
    )
    parser.add_argument(
        "source",
        choices=["whatsapp", "email", "browser"],
        help="Which MCP server to run",
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="Transport protocol: stdio for MCP clients (recommended), sse for HTTP/SSE (default: stdio)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for SSE transport (default: 8000)",
    )

    args = parser.parse_args()

    # Set PORT environment variable for SSE transport (must be set before importing FastMCP)
    if args.transport == "sse":
        os.environ["PORT"] = str(args.port)

    if args.source == "whatsapp":
        from src.whatsapp.server import main as whatsapp_main

        return whatsapp_main(transport=args.transport, port=args.port)
    elif args.source == "email":
        from src.email.server import main as email_main

        return email_main(transport=args.transport, port=args.port)
    elif args.source == "browser":
        from src.browser.server import main as browser_main

        return browser_main(transport=args.transport, port=args.port)

    return 1


if __name__ == "__main__":
    sys.exit(main())
