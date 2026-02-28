# Lilith MCP - Unified MCP Servers

Consolidated MCP (Model Context Protocol) servers for all Lilith personal data sources.

## Overview

This project provides MCP servers for:
- **WhatsApp** - Search messages, chats, and contacts
- **Email** - Search emails, threads, and attachments (multi-account support)
- **Browser** - Search history and bookmarks

All servers use the consolidated `lilith` PostgreSQL database with separate schemas.

## Installation

```bash
cd lilith-mcp
uv sync
```

## Usage

### Run Individual MCP Servers

```bash
# WhatsApp MCP server (stdio)
uv run python main.py whatsapp

# Email MCP server (stdio)
uv run python main.py email

# Browser MCP server (stdio)
uv run python main.py browser

# SSE transport (for HTTP/web clients)
uv run python main.py whatsapp --transport sse --port 8000
uv run python main.py email --transport sse --port 8001
uv run python main.py browser --transport sse --port 8002
```

**Note**: Use `stdio` transport (default) for MCP clients like Claude Desktop or Cline. The `sse` transport is for HTTP/web clients and testing.

### Use with MCP Clients

Add to your MCP client configuration (e.g., Claude Desktop, Cline):

```json
{
  "mcpServers": {
    "whatsapp": {
      "command": "uv",
      "args": ["--directory", "/path/to/lilith-mcp", "run", "python", "main.py", "whatsapp"]
    },
    "email": {
      "command": "uv",
      "args": ["--directory", "/path/to/lilith-mcp", "run", "python", "main.py", "email"]
    },
    "browser": {
      "command": "uv",
      "args": ["--directory", "/path/to/lilith-mcp", "run", "python", "main.py", "browser"]
    }
  }
}
```

## Features

### WhatsApp MCP Server
- **Hybrid search**: Structured filters, full-text search, semantic vector search
- **Filters**: chat_id, from_me, date_after, date_before
- **Modes**: search, count, aggregate
- **Group by**: chat_id, contact_push_name

### Email MCP Server
- **Multi-account support**: Search across multiple Gmail accounts
- **Hybrid search**: Structured filters, full-text search, semantic vector search
- **Filters**: account_id, from_email, to_email, date_after, date_before, has_attachments, labels
- **Modes**: search, count, aggregate
- **Group by**: from_email, labels
- **Tools**: get_email, get_email_thread, summarize_emails

### Browser MCP Server
- **Hybrid search**: Structured filters, full-text search, semantic vector search
- **Sources**: history, bookmarks (select one per query)
- **Filters**: domain (history), folder (bookmarks), date_after, date_before
- **Modes**: search, count, aggregate
- **Group by**: domain (history), folder (bookmarks)

## Development

```bash
# Run tests
uv run pytest

# Format code
uv run ruff format

# Lint
uv run ruff check
```
