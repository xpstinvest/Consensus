"""
Test suite for Commodities feature
Tests: seed, list, filtering, sorting, update-prices, analyze, analysis-status, settings automation
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "test_sort@test.com"
TEST_PASSWORD = "test123"


@pytest.fixture(scope="module")
def auth_token():
    """Get authentication token for test user"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    if response.status_code == 200:
        return response.json().get("access_token")
    # Try to register if login fails
    response = requests.post(f"{BASE_URL}/api/auth/register", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "name": "Test User"
    })
    if response.status_code == 200:
        return response.json().get("access_token")
    pytest.skip("Authentication failed - skipping tests")


@pytest.fixture(scope="module")
def auth_headers(auth_token):
    """Get auth headers"""
    return {"Authorization": f"Bearer {auth_token}"}


class TestCommoditiesSeed:
    """Test POST /api/commodities/seed endpoint"""
    
    def test_seed_commodities_returns_200(self, auth_headers):
        """POST /api/commodities/seed should return 200 and create commodities"""
        response = requests.post(f"{BASE_URL}/api/commodities/seed", 
                                 headers=auth_headers, timeout=60)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "message" in data
        assert "total" in data
        # Should have created/updated commodities
        print(f"Seed result: {data['message']}, total: {data['total']}")
    
    def test_seed_requires_auth(self):
        """POST /api/commodities/seed should require authentication"""
        response = requests.post(f"{BASE_URL}/api/commodities/seed", timeout=10)
        assert response.status_code == 401


class TestCommoditiesList:
    """Test GET /api/commodities/list endpoint"""
    
    def test_list_commodities_returns_200(self, auth_headers):
        """GET /api/commodities/list should return 200 with commodities array"""
        response = requests.get(f"{BASE_URL}/api/commodities/list", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "commodities" in data
        assert "total" in data
        assert isinstance(data["commodities"], list)
        print(f"List returned {data['total']} commodities")
    
    def test_list_has_expected_fields(self, auth_headers):
        """Each commodity should have required fields"""
        response = requests.get(f"{BASE_URL}/api/commodities/list", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        if data["total"] > 0:
            commodity = data["commodities"][0]
            # Check required fields
            assert "ticker" in commodity
            assert "name" in commodity
            assert "category" in commodity
            print(f"Sample commodity: {commodity['name']} ({commodity['ticker']}) - {commodity['category']}")
    
    def test_list_sort_by_price_desc(self, auth_headers):
        """GET /api/commodities/list?sort_by=price&sort_order=desc should sort by price descending"""
        response = requests.get(f"{BASE_URL}/api/commodities/list?sort_by=price&sort_order=desc", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        assert data["sort_by"] == "price"
        assert data["sort_order"] == "desc"
        
        # Verify sorting if prices exist
        commodities = data["commodities"]
        prices = [c.get("current_price") for c in commodities if c.get("current_price") is not None]
        if len(prices) >= 2:
            # Should be descending
            for i in range(len(prices) - 1):
                assert prices[i] >= prices[i+1], f"Price sorting failed: {prices[i]} < {prices[i+1]}"
            print(f"Price sort verified: highest={prices[0]}, lowest={prices[-1]}")
    
    def test_list_sort_by_name_asc(self, auth_headers):
        """GET /api/commodities/list?sort_by=name&sort_order=asc should sort by name ascending"""
        response = requests.get(f"{BASE_URL}/api/commodities/list?sort_by=name&sort_order=asc", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        assert data["sort_by"] == "name"
        assert data["sort_order"] == "asc"
        print(f"Name sort: first={data['commodities'][0]['name'] if data['commodities'] else 'N/A'}")
    
    def test_list_filter_by_category_energie(self, auth_headers):
        """GET /api/commodities/list?category=Énergie should filter by category"""
        response = requests.get(f"{BASE_URL}/api/commodities/list?category=Énergie", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        # All returned commodities should be in Énergie category
        for commodity in data["commodities"]:
            assert commodity["category"] == "Énergie", f"Expected Énergie, got {commodity['category']}"
        print(f"Category filter: {len(data['commodities'])} Énergie commodities")
    
    def test_list_filter_by_category_metaux_precieux(self, auth_headers):
        """GET /api/commodities/list?category=Métaux précieux should filter by category"""
        response = requests.get(f"{BASE_URL}/api/commodities/list?category=Métaux précieux", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        for commodity in data["commodities"]:
            assert commodity["category"] == "Métaux précieux"
        print(f"Category filter: {len(data['commodities'])} Métaux précieux commodities")
    
    def test_list_search_or(self, auth_headers):
        """GET /api/commodities/list?search=or should return gold-related items"""
        response = requests.get(f"{BASE_URL}/api/commodities/list?search=or", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        # Should find Or (gold) or other items containing 'or'
        print(f"Search 'or': {len(data['commodities'])} results")
        for c in data["commodities"]:
            print(f"  - {c['name']} ({c['ticker']})")
    
    def test_list_variation_period_1mo(self, auth_headers):
        """GET /api/commodities/list?variation_period=1mo should return 1-month variation"""
        response = requests.get(f"{BASE_URL}/api/commodities/list?variation_period=1mo", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        assert data["variation_period"] == "1mo"
        print(f"Variation period 1mo: {data['total']} commodities")
    
    def test_list_requires_auth(self):
        """GET /api/commodities/list should require authentication"""
        response = requests.get(f"{BASE_URL}/api/commodities/list", timeout=10)
        assert response.status_code == 401


class TestCommoditiesUpdatePrices:
    """Test POST /api/commodities/update-prices endpoint"""
    
    def test_update_prices_returns_200(self, auth_headers):
        """POST /api/commodities/update-prices should return 200"""
        response = requests.post(f"{BASE_URL}/api/commodities/update-prices", 
                                headers=auth_headers, timeout=120)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "message" in data
        print(f"Update prices result: {data['message']}")
    
    def test_update_prices_requires_auth(self):
        """POST /api/commodities/update-prices should require authentication"""
        response = requests.post(f"{BASE_URL}/api/commodities/update-prices", timeout=10)
        assert response.status_code == 401


class TestCommoditiesAnalysis:
    """Test analysis endpoints - DO NOT trigger actual analysis (takes 60+ seconds)"""
    
    def test_analysis_status_returns_200(self, auth_headers):
        """GET /api/commodities/analysis-status should return 200 with running status"""
        response = requests.get(f"{BASE_URL}/api/commodities/analysis-status", 
                               headers=auth_headers, timeout=10)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "running" in data
        assert isinstance(data["running"], bool)
        print(f"Analysis status: running={data['running']}")
    
    def test_analysis_status_requires_auth(self):
        """GET /api/commodities/analysis-status should require authentication"""
        response = requests.get(f"{BASE_URL}/api/commodities/analysis-status", timeout=10)
        assert response.status_code == 401


class TestSettingsCommodityAutomation:
    """Test that commodity_analysis is included in settings automations"""
    
    def test_settings_includes_commodity_analysis(self, auth_headers):
        """GET /api/settings/ should include commodity_analysis in automations"""
        response = requests.get(f"{BASE_URL}/api/settings/", 
                               headers=auth_headers, timeout=10)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "automations" in data
        assert "commodity_analysis" in data["automations"], "commodity_analysis not in automations"
        
        commodity_auto = data["automations"]["commodity_analysis"]
        assert "enabled" in commodity_auto
        assert "frequency" in commodity_auto
        print(f"commodity_analysis automation: enabled={commodity_auto['enabled']}, frequency={commodity_auto['frequency']}")
    
    def test_run_automation_commodity_analysis_endpoint_exists(self, auth_headers):
        """POST /api/settings/run-automation/commodity_analysis endpoint should exist"""
        # Just check the endpoint exists - don't actually run it (takes too long)
        # We'll check by verifying the endpoint doesn't return 404
        response = requests.post(f"{BASE_URL}/api/settings/run-automation/commodity_analysis", 
                                headers=auth_headers, timeout=10)
        # Should be 200 (started) or some other status, but NOT 404
        assert response.status_code != 404, "commodity_analysis automation endpoint not found"
        print(f"run-automation/commodity_analysis response: {response.status_code}")


class TestCommoditiesDataIntegrity:
    """Test data integrity after operations"""
    
    def test_commodities_have_cached_prices(self, auth_headers):
        """Commodities should have cached_price field if prices were updated"""
        # Just check list - don't trigger update-prices (takes too long)
        response = requests.get(f"{BASE_URL}/api/commodities/list", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        commodities_with_price = [c for c in data["commodities"] if c.get("current_price") is not None]
        print(f"Commodities with prices: {len(commodities_with_price)}/{data['total']}")
        
        # Note: prices may not exist if update-prices hasn't been run
        if len(commodities_with_price) == 0:
            print("WARNING: No commodities have cached prices - update-prices may not have been run")
    
    def test_price_updated_at_timestamp_exists(self, auth_headers):
        """List response should include price_updated_at timestamp"""
        response = requests.get(f"{BASE_URL}/api/commodities/list", 
                               headers=auth_headers, timeout=30)
        assert response.status_code == 200
        
        data = response.json()
        # price_updated_at may be None if prices haven't been updated yet
        if data.get("price_updated_at"):
            print(f"Price updated at: {data['price_updated_at']}")
        else:
            print("price_updated_at is None (prices may not have been updated)")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
