"""
Integration tests for ddgs-search-mcp server.
These tests make real calls to DDGS and require network access.
"""
import pytest
from server import search


@pytest.mark.integration
def test_search_real_query():
    """Test actual search with real DDGS call."""
    # Use a simple, stable query
    results = search("Python programming language", max_results=3)
    
    # Verify we got results
    assert isinstance(results, list)
    assert len(results) > 0, "Should return at least one result"
    assert len(results) <= 3, "Should respect max_results limit"
    
    # Verify result structure
    first_result = results[0]
    assert "title" in first_result, "Result should have a title"
    assert "href" in first_result, "Result should have a URL"
    assert "body" in first_result, "Result should have a description"
    
    # Verify content makes sense
    assert first_result["title"], "Title should not be empty"
    assert first_result["href"].startswith("http"), "URL should be valid"
    
    print(f"\n✓ Found {len(results)} results")
    print(f"  First result: {first_result['title'][:60]}...")

