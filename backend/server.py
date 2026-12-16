"""Only this packaged server can be launched by the application."""

from mcp.server.fastmcp import FastMCP

server = FastMCP("DevMentor")


@server.tool()
def text_metrics(text: str) -> dict:
    """Count lines, words and characters locally."""
    if len(text) > 16000:
        raise ValueError("Input too large")
    return {
        "lines": len(text.splitlines()),
        "words": len(text.split()),
        "characters": len(text),
    }


if __name__ == "__main__":
    server.run(transport="stdio")
