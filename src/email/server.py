import logging
import sys

from src.core.mcp import create_mcp_app, run_mcp_server
from src.email.tools import (
    get_email_thread_tool,
    get_email_tool,
    search_emails_unified_tool,
    summarize_emails_tool,
)

logger = logging.getLogger("mcp_server")

mcp = create_mcp_app("Lilith Email")


@mcp.tool()
def unified_search(
    query: str = "",
    methods: list[str] | None = None,
    filters: list[dict] | None = None,
    top_k: int = 10,
    account_id: int | None = None,
    mode: str = "search",
    group_by: str | None = None,
    aggregate_top_n: int = 10,
) -> dict:
    """Hybrid search over emails (Gmail).

    Supports search, count, and aggregate modes.

    Supported methods: structured, fulltext, vector

    Supported filters:
        - from_email (string, contains): Sender email address (partial match)
        - from_name (string, contains): Sender display name (partial match)
        - to_email (string, eq|contains): Recipient email address
        - labels (string[], in): Gmail label IDs or names
        - has_attachments (boolean, eq): Has attachments filter
        - date_after (date, gte): Emails sent on or after (ISO format)
        - date_before (date, lte): Emails sent on or before (ISO format)
        - account_id (integer, eq): Restrict to specific email account

    Filter format: Each filter is a dict with keys: field (or name), operator, value.
        Example: {"field": "from_name", "operator": "contains", "value": "John"}

    Supported group_by: from_email, from_name

    Entity extraction: from_name and from_email are extracted from the From header

    Args:
        query: Free-text search query
        methods: Which search methods to use (default: all available)
        filters: Structured filters to apply as list of {name, operator, value}
        top_k: Maximum results to return (default: 10, max: 100)
        account_id: Specific email account to search (uses default if not specified)
        mode: Search mode - "search", "count", or "aggregate"
        group_by: Field to group results by ("from_email" or "from_name")
        aggregate_top_n: Number of groups to return in aggregate mode (default: 10, max: 100)

    Returns:
        Search results with timing_ms, methods_executed, and total_available count
    """
    return search_emails_unified_tool(
        query=query,
        methods=methods,
        filters=filters,
        top_k=top_k,
        account_id=account_id,
        mode=mode,
        group_by=group_by,
        aggregate_top_n=aggregate_top_n,
    )


@mcp.tool()
def email_get(email_id: str, account_id: int | None = None) -> dict:
    """Get a single email by Gmail message ID.

    Returns the full email including headers, body text, HTML content (if present),
    and attachment metadata.

    Args:
        email_id: Gmail message ID (e.g., "189e2a7b3f5c1example")
        account_id: Specific email account (uses default if not specified)

    Returns:
        Full email object with subject, from, to, date, body, attachments
    """
    try:
        return get_email_tool(email_id, account_id=account_id)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def email_get_thread(thread_id: str, account_id: int | None = None) -> dict:
    """Get all emails in a thread by Gmail thread ID.

    Returns an ordered list of messages in the conversation, from oldest to newest.
    Each message includes headers, body, and attachment metadata.

    Args:
        thread_id: Gmail thread ID (e.g., "189e2a7b3f5c1example")
        account_id: Specific email account (uses default if not specified)

    Returns:
        Thread object with messages array and thread metadata
    """
    try:
        return get_email_thread_tool(thread_id, account_id=account_id)
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def emails_summarize(
    email_ids: list[str] | None = None,
    thread_id: str | None = None,
    account_id: int | None = None,
) -> dict:
    """Summarize one or more emails or a full thread.

    Provides a brief overview of email contents, including sender, subject,
    date, and a text summary of the message body.

    Args:
        email_ids: List of Gmail message IDs to summarize (mutually exclusive with thread_id)
        thread_id: Gmail thread ID to summarize all messages in the thread
        account_id: Specific email account (uses default if not specified)

    Returns:
        Summary object with overview of each email
    """
    try:
        return summarize_emails_tool(
            email_ids=email_ids,
            thread_id=thread_id,
            account_id=account_id,
        )
    except Exception as e:
        return {"success": False, "error": str(e)}


def main(transport="stdio", port=8001):
    """Run the Email MCP server."""
    try:
        run_mcp_server(mcp, transport=transport, port=port)
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception:
        return 1


if __name__ == "__main__":
    sys.exit(main())
