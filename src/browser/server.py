import logging

from src.browser.tools import search_browser_unified_tool
from src.core.mcp import create_mcp_app, run_mcp_server

logger = logging.getLogger("mcp_server")

mcp = create_mcp_app("Lilith Browser")


@mcp.tool()
def unified_search(
    query: str = "",
    methods: list[str] | None = None,
    filters: list[dict] | None = None,
    top_k: int = 10,
    search_history: bool = False,
    search_bookmarks: bool = False,
    mode: str = "search",
    group_by: str | None = None,
    aggregate_top_n: int = 10,
) -> dict:
    """Hybrid search over browser sources (history or bookmarks).

    Supports search, count, and aggregate modes. Exactly one source must be selected
    via search_history or search_bookmarks (not both).

    Supported methods: structured, fulltext, vector

    For browser_history:
        - Filters: date_after (date, gte), date_before (date, lte), domain (string, contains)
        - group_by: domain

    For browser_bookmarks:
        - Filters: folder (string, contains), date_after (date, gte), date_before (date, lte)
        - group_by: folder

    Args:
        query: Free-text search query
        methods: Which search methods to use (default: all available)
        filters: Structured filters to apply as list of {name, operator, value}
        top_k: Maximum results to return (default: 10, max: 100)
        search_history: Search browser history
        search_bookmarks: Search browser bookmarks
        mode: Search mode - "search", "count", or "aggregate"
        group_by: Field to group results by ("domain" for history, "folder" for bookmarks)
        aggregate_top_n: Number of groups to return in aggregate mode (default: 10, max: 100)

    Returns:
        Search results with timing_ms, methods_executed, and total_available count
    """
    return search_browser_unified_tool(
        query=query,
        methods=methods,
        filters=filters,
        top_k=top_k,
        search_history=search_history,
        search_bookmarks=search_bookmarks,
        mode=mode,
        group_by=group_by,
        aggregate_top_n=aggregate_top_n,
    )


def main(transport="stdio", port=8002):
    """Run the Browser MCP server."""
    try:
        run_mcp_server(mcp, transport=transport, port=port)
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception:
        return 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
