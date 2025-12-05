"""
Simple smoke tests for ddgs-search-mcp server.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from server import search, MAX_RESULTS


class TestSearchFunction:
    """Test the search function with mocked DDGS."""
    
    @patch('server.DDGS')
    def test_search_basic(self, mock_ddgs_class):
        """Test basic search functionality."""
        # Setup mock
        mock_ddgs_instance = Mock()
        mock_ddgs_class.return_value = mock_ddgs_instance
        
        # Mock search results
        mock_results = [
            {"title": "Test Result 1", "href": "https://example.com/1", "body": "Test body 1"},
            {"title": "Test Result 2", "href": "https://example.com/2", "body": "Test body 2"}
        ]
        mock_ddgs_instance.text.return_value = mock_results
        
        # Execute search
        results = search("test query")
        
        # Verify
        assert len(results) == 2
        assert results[0]["title"] == "Test Result 1"
        assert mock_ddgs_instance.text.called
        
        # Check that the query parameter was passed correctly
        call_kwargs = mock_ddgs_instance.text.call_args[1]
        assert call_kwargs["query"] == "test query"
    
    @patch('server.DDGS')
    def test_search_with_max_results(self, mock_ddgs_class):
        """Test search with custom max_results."""
        # Setup mock
        mock_ddgs_instance = Mock()
        mock_ddgs_class.return_value = mock_ddgs_instance
        mock_ddgs_instance.text.return_value = [{"title": "Result"}]
        
        # Execute search with custom max_results
        search("test query", max_results=5)
        
        # Verify max_results was passed
        call_kwargs = mock_ddgs_instance.text.call_args[1]
        assert call_kwargs["max_results"] == 5
    
    @patch('server.DDGS')
    def test_search_empty_results(self, mock_ddgs_class):
        """Test search returns empty list when no results."""
        # Setup mock
        mock_ddgs_instance = Mock()
        mock_ddgs_class.return_value = mock_ddgs_instance
        mock_ddgs_instance.text.return_value = []
        
        # Execute search
        results = search("nonexistent query")
        
        # Verify
        assert results == []
    
    @patch('server.time.sleep')
    @patch('server.DDGS')
    def test_search_retries_on_failure(self, mock_ddgs_class, mock_sleep):
        """Test search retries on failure and eventually raises error."""
        # Setup mock to always fail
        mock_ddgs_instance = Mock()
        mock_ddgs_class.return_value = mock_ddgs_instance
        mock_ddgs_instance.text.side_effect = Exception("Connection error")
        
        # Execute search and expect RuntimeError
        with pytest.raises(RuntimeError) as exc_info:
            search("test query")
        
        # Verify error message
        assert "Search failed after" in str(exc_info.value)
        
        # Verify retries happened (default is 3 retries = 4 total attempts)
        assert mock_ddgs_instance.text.call_count == 4
    
    @patch('server.time.sleep')
    @patch('server.DDGS')
    def test_search_succeeds_after_retry(self, mock_ddgs_class, mock_sleep):
        """Test search succeeds after a failed attempt."""
        # Setup mock to fail once, then succeed
        mock_ddgs_instance = Mock()
        mock_ddgs_class.return_value = mock_ddgs_instance
        
        mock_results = [{"title": "Result", "href": "https://example.com"}]
        mock_ddgs_instance.text.side_effect = [
            Exception("Temporary error"),
            mock_results
        ]
        
        # Execute search
        results = search("test query")
        
        # Verify success after retry
        assert len(results) == 1
        assert results[0]["title"] == "Result"
        assert mock_ddgs_instance.text.call_count == 2


class TestSettings:
    """Test that settings are loaded correctly."""
    
    def test_default_values(self):
        """Test that default settings values are set."""
        assert MAX_RESULTS >= 1
        from server import REGION, SAFESEARCH, BACKEND
        assert REGION is not None
        assert SAFESEARCH is not None
        assert BACKEND is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

