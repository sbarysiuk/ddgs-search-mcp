import yaml
import time
import logging
from mcp.server.fastmcp import FastMCP
from ddgs import DDGS

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("ddgs-search-mcp")

# Load settings
try:
    with open("settings.yaml", "r") as f:
        settings = yaml.safe_load(f) or {}
except FileNotFoundError:
    settings = {}

# Extract settings
MAX_RESULTS = settings.get("max_results", 10)
REGION = settings.get("region", "us-en")
SAFESEARCH = settings.get("safesearch", "moderate")
BACKEND = settings.get("backend", "auto")
PROXY = settings.get("proxy")
TIMEOUT = settings.get("timeout", 10)
RETRIES = settings.get("retries", 3)
DELAY = settings.get("delay", 2.0)

# Initialize FastMCP server
mcp = FastMCP("ddgs-search-mcp")

@mcp.tool()
def search(query: str, max_results: int = MAX_RESULTS):
    """
    Search the web using DDGS (Dux Distributed Global Search).
    
    Args:
        query: The search query.
        max_results: Maximum number of results to return.
    """
    # Initialize DDGS with proxy and timeout if configured
    # We initialize it per request or keep it global? 
    # DDGS class is a context manager, but can be used as an instance.
    # Re-initializing it might be safer to pick up new settings if we reloaded, 
    # but here we just read settings once.
    # However, initializing it allows passing the proxy.
    
    ddgs = DDGS(proxy=PROXY, timeout=TIMEOUT)
    
    attempt = 0
    last_error = None
    
    while attempt <= RETRIES:
        try:
            logger.info(f"Performing search for '{query}' (attempt {attempt+1}/{RETRIES+1})")
            results_gen = ddgs.text(
                query=query,
                region=REGION,
                safesearch=SAFESEARCH,
                backend=BACKEND,
                max_results=max_results
            )
            return list(results_gen) if results_gen else []
        except Exception as e:
            last_error = e
            logger.warning(f"Search failed on attempt {attempt+1}: {e}")
            if attempt < RETRIES:
                time.sleep(DELAY)
                attempt += 1
            else:
                break
    
    logger.error(f"All search attempts failed. Last error: {last_error}")
    # Return an empty list or raise the error? 
    # Raising the error might be more informative to the model.
    raise RuntimeError(f"Search failed after {RETRIES+1} attempts: {last_error}")

if __name__ == "__main__":
    mcp.run()
