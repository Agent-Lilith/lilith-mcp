import logging
import sys

from common.config import get_base_settings
from common.database import DatabaseManager
from common.embeddings import Embedder

from src.core.mcp import create_mcp_app, run_mcp_server
from src.whatsapp.hybrid_search import HybridMessageSearchEngine

logger = logging.getLogger("mcp_server")

# Initialize database manager
settings = get_base_settings()
db_manager = DatabaseManager(settings.DATABASE_URL)

mcp = create_mcp_app("Lilith WhatsApp")


@mcp.tool()
def unified_search(
    query: str = "",
    methods: list[str] | None = None,
    filters: list[dict] | None = None,
    top_k: int = 10,
    mode: str = "search",
    group_by: str | None = None,
    aggregate_top_n: int = 10,
) -> dict:
    """Hybrid search over WhatsApp messages.

    Supports search, count, and aggregate modes.

    Supported methods: structured, fulltext, vector

    Supported filters:
        - chat_id (integer, eq): Filter by chat
        - from_me (boolean, eq): Sent by me (true) or received (false)
        - date_after (date, gte): Message on or after
        - date_before (date, lte): Message on or before

    Supported group_by: chat_id, contact_push_name

    Entity extraction: from_name is extracted from contact_push_name

    Args:
        query: Free-text search query
        methods: Which search methods to use (default: all available)
        filters: Structured filters to apply as list of {name, operator, value}
        top_k: Maximum results to return (default: 10, max: 100)
        mode: Search mode - "search", "count", or "aggregate"
        group_by: Field to group results by ("chat_id" or "contact_push_name")
        aggregate_top_n: Number of groups to return in aggregate mode (default: 10, max: 100)

    Returns:
        Search results with timing_ms, methods_executed, and total_available count
    """
    top_k = min(max(1, top_k), 100)
    aggregate_top_n = min(max(1, aggregate_top_n), 100)
    try:
        with db_manager.db_session() as db:
            embedder = Embedder(settings.EMBEDDING_URL, 768)
            engine = HybridMessageSearchEngine(db, embedder)
            if mode == "count":
                return {
                    "success": True,
                    **engine.count(filters=filters),
                }
            if mode == "aggregate" and group_by in ("chat_id", "contact_push_name"):
                return {
                    "success": True,
                    **engine.aggregate(
                        group_by=group_by,
                        filters=filters,
                        top_n=aggregate_top_n,
                    ),
                }
            results, timing_ms, methods_executed = engine.search(
                query=query,
                methods=methods,
                filters=filters,
                top_k=top_k,
            )
        return {
            "success": True,
            "results": results,
            "total_available": len(results),
            "methods_executed": methods_executed,
            "timing_ms": timing_ms,
            "error": None,
        }
    except Exception as e:
        logger.exception("unified_search failed")
        return {
            "success": False,
            "results": [],
            "total_available": 0,
            "methods_executed": [],
            "timing_ms": {},
            "error": str(e),
        }


def main(transport="stdio", port=8000):
    """Run the WhatsApp MCP server."""
    try:
        run_mcp_server(mcp, transport=transport, port=port)
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception:
        return 1


if __name__ == "__main__":
    sys.exit(main())
