import logging
import os

from mcp.server.fastmcp import FastMCP


def create_mcp_app(name: str, port: int | None = None) -> FastMCP:
    """Creates a FastMCP application instance with standardized logging.

    Args:
        name: Name of the MCP server
        port: Port for SSE transport (default: 8000, or from PORT env var)

    Returns:
        FastMCP instance configured with the specified port
    """
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("mcp.server.lowlevel.server").setLevel(logging.WARNING)

    # Get port from parameter, environment variable, or default
    if port is None:
        port = int(os.environ.get("PORT", "8000"))

    return FastMCP(name, port=port)


def run_mcp_server(mcp: FastMCP, transport: str = "stdio", port: int = 8000):
    """Runs the MCP server with the specified transport.

    Args:
        mcp: FastMCP instance
        transport: "stdio" for MCP clients (default), "sse" for HTTP/SSE
        port: Port for SSE transport

    Note: FastMCP supports:
    - stdio: Standard input/output (for MCP clients like Claude Desktop)
    - sse: Server-Sent Events over HTTP (for web clients)
    """
    if transport == "stdio":
        mcp.run()
    elif transport == "sse":
        # Update the port in the FastMCP settings
        mcp.settings.port = port
        logging.info(f"Starting SSE server on {mcp.settings.host}:{port}")
        try:
            mcp.run(transport="sse")
        except KeyboardInterrupt:
            logging.info("SSE server stopped by user")
        except Exception as e:
            logging.error(f"SSE server error: {e}")
            raise
    else:
        logging.error(f"Unknown transport: {transport}. Use 'stdio' or 'sse'")
        raise ValueError(f"Unknown transport: {transport}")
