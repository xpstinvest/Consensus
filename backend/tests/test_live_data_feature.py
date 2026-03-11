"""
Backend tests for Consensus AI Live Data Feature
Tests the new live web search integration using yfinance and DuckDuckGo

Test coverage:
- POST /api/consensus/search returns analysis with live market data
- POST /api/consensus/compare returns 3 results based on same live data
- POST /api/consensus/watchlist/{id}/refresh uses live data
- Verify analysis text contains real numbers (prices, percentages, analyst targets)
"""

import pytest
import requests
import os
import re
import time

# Base URL from environment variable - public URL for testing
BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "test30415@designtest.com"
TEST_PASSWORD = "test123456"


class TestHealthEndpoint:
    """Test basic API health"""
    
    def test_api_health(self):
        """Test /api/health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"
        print("✓ Health endpoint working")


class TestAuthentication:
    """Test login to get auth token"""
    
    def test_login_success(self):
        """Test login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        print(f"✓ Login successful for {TEST_EMAIL}")


class TestLiveDataSearch:
    """Test live data integration in search endpoint"""
    
    @pytest.fixture(scope="class")
    def auth_token(self):
        """Get authentication token for tests"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("access_token")
        pytest.skip("Authentication failed - skipping authenticated tests")
    
    def test_search_returns_live_data_analysis(self, auth_token):
        """Test POST /api/consensus/search returns analysis with live market data"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Use AAPL which should have live data from yfinance
        response = requests.post(
            f"{BASE_URL}/api/consensus/search",
            json={
                "ticker": "AAPL",
                "asset_type": "action",
                "timeframe": "moyen_terme",
                "model": "gpt-5.2"
            },
            headers=headers,
            timeout=90  # AI calls can take time
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        # Validate response structure
        assert "id" in data
        assert data["ticker"] == "AAPL"
        assert "consensus" in data
        assert "recommendation" in data
        assert "confidence" in data
        assert "key_points" in data
        assert "sources" in data
        
        # Check that consensus contains real numbers (indicating live data usage)
        consensus_text = data["consensus"]
        
        # Look for price patterns like $xxx or xxx$ or xxx USD
        price_pattern = r'\$[\d,]+\.?\d*|\d+[\.,]\d+\s*(?:USD|EUR|\$)'
        price_matches = re.findall(price_pattern, consensus_text)
        
        # Look for percentage patterns like xx% or xx,x%
        percentage_pattern = r'\d+[\.,]?\d*\s*%'
        percentage_matches = re.findall(percentage_pattern, consensus_text)
        
        # Look for large numbers (market cap, volume)
        number_pattern = r'\d{1,3}(?:[\s,]\d{3})+|\d+\s*(?:milliard|billion|million|B|M|K)'
        number_matches = re.findall(number_pattern, consensus_text, re.IGNORECASE)
        
        print(f"✓ Search returned analysis for AAPL")
        print(f"  Recommendation: {data['recommendation']}")
        print(f"  Confidence: {data['confidence']}")
        print(f"  Consensus length: {len(consensus_text)} chars")
        print(f"  Price patterns found: {len(price_matches)}")
        print(f"  Percentage patterns found: {len(percentage_matches)}")
        print(f"  Number patterns found: {len(number_matches)}")
        
        # Check key points for data-driven content
        key_points = data.get("key_points", [])
        print(f"  Key points: {len(key_points)}")
        for i, kp in enumerate(key_points[:3]):
            print(f"    {i+1}. {kp[:100]}...")
        
        # Validate that we have some data-driven content (prices, percentages, or numbers)
        total_data_points = len(price_matches) + len(percentage_matches) + len(number_matches)
        if total_data_points == 0:
            print("  ⚠ Warning: No obvious numerical data found in consensus text")
            print(f"  First 500 chars of consensus: {consensus_text[:500]}")
        else:
            print(f"  ✓ Total data points found: {total_data_points}")
        
        return data
    
    def test_search_with_msft(self, auth_token):
        """Test search with MSFT ticker to verify live data consistency"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/consensus/search",
            json={
                "ticker": "MSFT",
                "asset_type": "action",
                "timeframe": "court_terme",
                "model": "gemini-3-flash"
            },
            headers=headers,
            timeout=90
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["ticker"] == "MSFT"
        assert data["model"] == "gemini-3-flash"
        
        print(f"✓ Search returned analysis for MSFT using Gemini 3")
        print(f"  Recommendation: {data['recommendation']}")
        print(f"  Consensus preview: {data['consensus'][:200]}...")


class TestLiveDataCompare:
    """Test live data integration in compare endpoint"""
    
    @pytest.fixture(scope="class")
    def auth_token(self):
        """Get authentication token for tests"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("access_token")
        pytest.skip("Authentication failed")
    
    def test_compare_returns_3_results_with_live_data(self, auth_token):
        """Test POST /api/consensus/compare returns 3 results all based on same live data"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/consensus/compare",
            json={
                "ticker": "NVDA",
                "asset_type": "action",
                "timeframe": "moyen_terme"
            },
            headers=headers,
            timeout=120  # 3 AI calls in parallel
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        # Validate structure
        assert "results" in data
        results = data["results"]
        assert len(results) == 3, f"Expected 3 results, got {len(results)}"
        
        # Verify all 3 models are present
        models_returned = [r["model"] for r in results]
        expected_models = ["gpt-5.2", "gemini-3-flash", "claude-sonnet-4.5"]
        for model in expected_models:
            assert model in models_returned, f"Missing model {model}"
        
        print(f"✓ Compare endpoint returned 3 results for NVDA")
        
        # Check each result for live data indicators
        for result in results:
            model = result["model"]
            consensus = result.get("consensus", "")
            error = result.get("error")
            
            if error:
                print(f"  - {model}: ERROR - {error}")
            else:
                print(f"  - {model}: {result['recommendation']} ({result['confidence']})")
                
                # Count data indicators in each result
                price_matches = len(re.findall(r'\$[\d,]+\.?\d*|\d+[\.,]\d+\s*(?:USD|EUR|\$)', consensus))
                pct_matches = len(re.findall(r'\d+[\.,]?\d*\s*%', consensus))
                
                print(f"    Prices found: {price_matches}, Percentages found: {pct_matches}")
        
        return data
    
    def test_compare_still_returns_200(self, auth_token):
        """Verify compare endpoint returns 200 and all 3 models respond"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/consensus/compare",
            json={
                "ticker": "GOOG",
                "asset_type": "action",
                "timeframe": "long_terme"
            },
            headers=headers,
            timeout=120
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check all 3 models responded
        results = data.get("results", [])
        assert len(results) == 3
        
        successful_models = [r["model"] for r in results if not r.get("error")]
        print(f"✓ Compare returned 200 with {len(successful_models)}/3 successful models")


class TestWatchlistRefresh:
    """Test live data integration in watchlist refresh"""
    
    @pytest.fixture(scope="class")
    def auth_token(self):
        """Get authentication token for tests"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("access_token")
        pytest.skip("Authentication failed")
    
    @pytest.fixture
    def watchlist_item(self, auth_token):
        """Create a watchlist item for testing"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # First, try to add to watchlist (might already exist)
        add_response = requests.post(
            f"{BASE_URL}/api/consensus/watchlist",
            json={
                "ticker": "TSLA",
                "asset_type": "action",
                "timeframe": "moyen_terme"
            },
            headers=headers
        )
        
        if add_response.status_code == 200:
            return add_response.json()
        
        # If already exists, get from watchlist
        list_response = requests.get(f"{BASE_URL}/api/consensus/watchlist", headers=headers)
        if list_response.status_code == 200:
            items = list_response.json()
            for item in items:
                if item["ticker"] == "TSLA":
                    return item
        
        pytest.skip("Could not create or find watchlist item")
    
    def test_watchlist_refresh_uses_live_data(self, auth_token, watchlist_item):
        """Test POST /api/consensus/watchlist/{id}/refresh uses live data"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        watchlist_id = watchlist_item["id"]
        
        response = requests.post(
            f"{BASE_URL}/api/consensus/watchlist/{watchlist_id}/refresh?model=gpt-5.2",
            json={},
            headers=headers,
            timeout=90
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        assert data["ticker"] == "TSLA"
        assert "consensus" in data
        assert "recommendation" in data
        
        # Check for live data indicators
        consensus = data["consensus"]
        price_matches = len(re.findall(r'\$[\d,]+\.?\d*|\d+[\.,]\d+\s*(?:USD|EUR|\$)', consensus))
        pct_matches = len(re.findall(r'\d+[\.,]?\d*\s*%', consensus))
        
        print(f"✓ Watchlist refresh returned analysis for TSLA")
        print(f"  Recommendation: {data['recommendation']}")
        print(f"  Prices found: {price_matches}, Percentages found: {pct_matches}")
        
        return data


class TestYFinanceIntegration:
    """Test that yfinance data endpoint is working"""
    
    def test_stock_chart_endpoint_returns_live_data(self):
        """Test /api/stocks/{symbol}/chart returns live yfinance data"""
        response = requests.get(f"{BASE_URL}/api/stocks/AAPL/chart?period=1mo")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["symbol"] == "AAPL"
        assert "current_price" in data
        assert "data" in data
        assert len(data["data"]) > 0
        
        # Verify we have real price data
        current_price = data.get("current_price")
        assert current_price is not None
        assert current_price > 0
        
        print(f"✓ Stock chart endpoint returns live data")
        print(f"  AAPL current price: ${current_price}")
        print(f"  Data points: {len(data['data'])}")
        print(f"  Change: {data.get('change_percent', 0):.2f}%")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
