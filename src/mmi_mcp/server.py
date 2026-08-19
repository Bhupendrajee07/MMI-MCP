import os
import sys
import argparse
import logging
from fastmcp import FastMCP

from mmi_mcp.tools.geocode import (
    mappls_geocode,
    mappls_reverse_geocode,
    mappls_autosuggest
)
from mmi_mcp.tools.routing import (
    mappls_get_directions,
    mappls_distance_matrix,
    mappls_snap_to_road
)
from mmi_mcp.tools.places import (
    mappls_search_nearby,
    mappls_place_details,
    mappls_text_search
)
from mmi_mcp.prompts import register_prompts

# Setup logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("mmi_mcp.server")

# Initialize FastMCP Server
mcp = FastMCP(
    name="MapmyIndia Mappls MCP Server",
    instructions=(
        "MapmyIndia (Mappls) MCP server providing geocoding, reverse geocoding, "
        "turn-by-turn routing directions, distance matrix, nearby POI discovery, "
        "and eLoc place details across India."
    )
)

# Register Tools
mcp.tool()(mappls_geocode)
mcp.tool()(mappls_reverse_geocode)
mcp.tool()(mappls_autosuggest)
mcp.tool()(mappls_get_directions)
mcp.tool()(mappls_distance_matrix)
mcp.tool()(mappls_snap_to_road)
mcp.tool()(mappls_search_nearby)
mcp.tool()(mappls_place_details)
mcp.tool()(mappls_text_search)

# Register Prompts
register_prompts(mcp)


def main():
    """Main entrypoint for running the Mappls MCP server."""
    parser = argparse.ArgumentParser(description="MapmyIndia (Mappls) FastMCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default=os.getenv("MCP_TRANSPORT", "stdio"),
        help="Transport mode (stdio or sse). Default: stdio"
    )
    parser.add_argument(
        "--host",
        default=os.getenv("MCP_HOST", "127.0.0.1"),
        help="Host binding for SSE mode. Default: 127.0.0.1"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("MCP_PORT", "8000")),
        help="Port for SSE mode. Default: 8000"
    )

    args = parser.parse_args()

    logger.info("Starting MapmyIndia (Mappls) FastMCP Server...")
    logger.info("Transport: %s", args.transport)

    if args.transport == "sse":
        logger.info("Listening on http://%s:%d/sse", args.host, args.port)
        mcp.run(transport="sse", host=args.host, port=args.port)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
