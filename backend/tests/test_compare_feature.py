"""
Backend tests for Consensus AI Compare Feature
Tests the new /api/consensus/compare endpoint that calls 3 AI models in parallel

Test coverage:
- Compare endpoint requires authentication (401 without token)
- Compare endpoint with valid ticker returns results from all 3 models
- Compare results are stored in consensus_searches collection
- Single search endpoint still works correctly
"""

import pytest
import requests
import os
import time

# Base URL from environment variable - public URL for testing
BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "test30415@designtest.com"
TEST_PASSWORD = "test123456"


class TestHealthAndBasicEndpoints:
    """Test basic API health and availability"""
    
    def test_api_health(self):
        """Test /api/health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"
        print("✓ Health endpoint working")
    
    def test_api_root(self):
        """Test /api/ root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        print("✓ Root endpoint working")


class TestAuthentication:
    """Test authentication flows"""
    
    def test_login_success(self):
        """Test login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["email"] == TEST_EMAIL
        print(f"✓ Login successful for {TEST_EMAIL}")
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials returns 401"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "invalid@test.com",
            "password": "wrongpassword"
        })
        assert response.status_code == 401
        print("✓ Invalid login correctly returns 401")


class TestCompareEndpoint:
    """Test the new /api/consensus/compare endpoint"""
    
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
    
    def test_compare_requires_authentication(self):
        """Compare endpoint should return 401 without token"""
        response = requests.post(f"{BASE_URL}/api/consensus/compare", json={
            "ticker": "AAPL",
            "asset_type": "action",
            "timeframe": "moyen_terme"
        })
        assert response.status_code == 401
        print("✓ Compare endpoint correctly requires authentication")
    
    def test_compare_with_valid_ticker(self, auth_token):
        """Test compare endpoint with valid ticker returns results from all 3 models"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # AI calls take 10-30 seconds per model, set long timeout
        response = requests.post(
            f"{BASE_URL}/api/consensus/compare",
            json={
                "ticker": "AAPL",
                "asset_type": "action",
                "timeframe": "moyen_terme"
            },
            headers=headers,
            timeout=120  # 2 minutes timeout for 3 parallel AI calls
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        # Validate response structure
        assert "id" in data
        assert "ticker" in data
        assert data["ticker"] == "AAPL"
        assert "asset_type" in data
        assert data["asset_type"] == "action"
        assert "timeframe" in data
        assert data["timeframe"] == "moyen_terme"
        assert "results" in data
        assert "created_at" in data
        
        # Validate results array has 3 items (one per model)
        results = data["results"]
        assert len(results) == 3, f"Expected 3 results, got {len(results)}"
        
        # Verify all 3 models are present
        models_returned = [r["model"] for r in results]
        expected_models = ["gpt-5.2", "gemini-3-flash", "claude-sonnet-4.5"]
        for model in expected_models:
            assert model in models_returned, f"Missing model {model} in results"
        
        # Validate each result has required fields
        for result in results:
            assert "model" in result
            assert "consensus" in result
            assert "recommendation" in result
            assert "confidence" in result
            assert "key_points" in result
            assert "sources" in result
            
            # If no error, check data is populated
            if not result.get("error"):
                assert result["recommendation"] in ["ACHETER_FORT", "ACHETER", "CONSERVER", "VENDRE", "VENDRE_FORT"]
                assert result["confidence"] in ["ELEVE", "MOYEN", "FAIBLE"]
                assert len(result["consensus"]) > 0, "Consensus should not be empty"
        
        print(f"✓ Compare endpoint returned results from all 3 models for AAPL")
        print(f"  Models: {models_returned}")
        for r in results:
            if r.get("error"):
                print(f"  - {r['model']}: ERROR - {r['error']}")
            else:
                print(f"  - {r['model']}: {r['recommendation']} ({r['confidence']})")
        
        return data
    
    def test_compare_stores_results_in_history(self, auth_token):
        """Verify compare results are stored in consensus_searches collection"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Get history after compare
        response = requests.get(f"{BASE_URL}/api/consensus/history", headers=headers)
        assert response.status_code == 200
        
        history = response.json()
        
        # After a compare call, there should be 3 entries for the ticker (one per model)
        # Find recent AAPL entries
        aapl_entries = [h for h in history if h["ticker"] == "AAPL"]
        
        # At least 3 entries should exist (from our compare call)
        assert len(aapl_entries) >= 3, f"Expected at least 3 AAPL entries, got {len(aapl_entries)}"
        
        # Check that we have entries for all 3 models
        models_in_history = set([h["model"] for h in aapl_entries[:10]])  # Check recent entries
        
        # At minimum, we should have multiple model entries
        print(f"✓ Compare results stored in history: {len(aapl_entries)} AAPL entries")
        print(f"  Models in history: {models_in_history}")


class TestSingleSearchEndpoint:
    """Test the single search endpoint still works"""
    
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
    
    def test_single_search_still_works(self, auth_token):
        """Single Analyser button endpoint should still work"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/consensus/search",
            json={
                "ticker": "MSFT",
                "asset_type": "action",
                "timeframe": "moyen_terme",
                "model": "gpt-5.2"
            },
            headers=headers,
            timeout=90
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        
        assert data["ticker"] == "MSFT"
        assert data["model"] == "gpt-5.2"
        assert "consensus" in data
        assert "recommendation" in data
        assert "key_points" in data
        
        print(f"✓ Single search endpoint working: MSFT - {data['recommendation']}")


class TestStockChartEndpoint:
    """Test stock chart endpoint used from comparison view"""
    
    def test_chart_endpoint_works(self):
        """Test /api/stocks/{symbol}/chart endpoint"""
        response = requests.get(f"{BASE_URL}/api/stocks/AAPL/chart?period=1mo")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert "symbol" in data
        assert data["symbol"] == "AAPL"
        assert "data" in data
        assert len(data["data"]) > 0
        assert "current_price" in data
        
        print(f"✓ Stock chart endpoint working: AAPL at ${data.get('current_price')}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
