"""
Prompt templates for MapmyIndia (Mappls) FastMCP Server.
"""

def register_prompts(mcp):
    """Registers helpful MCP prompt templates on the FastMCP instance."""

    @mcp.prompt()
    def plan_itinerary(start_location: str, destination: str, interests: str = "food, sightseeing") -> str:
        """Prompt template to guide the LLM in constructing a detailed travel itinerary in India."""
        return f"""You are a professional travel assistant specialized in Indian geography powered by MapmyIndia (Mappls).

Please help plan a comprehensive trip from '{start_location}' to '{destination}'.

Follow these steps using the available Mappls tools:
1. Geocode the start location '{start_location}' and destination '{destination}' using `mappls_geocode`.
2. Compute driving directions and ETA using `mappls_get_directions`.
3. Search for nearby POIs matching interests '{interests}' near the destination using `mappls_search_nearby`.
4. Provide a structured itinerary including distance, estimated driving time, key directions, and recommended places to visit along with their eLoc codes.
"""

    @mcp.prompt()
    def optimize_logistics_hub(origins: str, potential_hubs: str) -> str:
        """Prompt template to select the optimal distribution hub from a list of candidates."""
        return f"""You are a logistics optimization expert utilizing MapmyIndia (Mappls) location intelligence.

Given origin supply points: {origins}
And candidate hub destinations: {potential_hubs}

Please evaluate the candidates:
1. Extract coordinates/eLocs for all points.
2. Use `mappls_distance_matrix` to calculate the travel distance and duration matrix between origins and potential hubs.
3. Recommend the optimal hub that minimizes total drive time and fuel cost.
"""
