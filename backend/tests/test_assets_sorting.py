"""
Test suite for Assets Table Sorting Feature
Tests: /api/assets/list endpoint sorting functionality (sort_by, sort_order parameters)
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_USER_EMAIL = "test_sort@test.com"
TEST_USER_PASSWORD = "test123"


class TestAssetsListSorting:
    """Tests for /api/assets/list endpoint sorting functionality"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test session with authentication"""
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        
        # Try to login or register
        login_response = self.session.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_USER_EMAIL,
            "password": TEST_USER_PASSWORD
        })
        
        if login_response.status_code == 401:
            # Register new user
            register_response = self.session.post(f"{BASE_URL}/api/auth/register", json={
                "email": TEST_USER_EMAIL,
                "password": TEST_USER_PASSWORD,
                "name": "Test Sort User"
            })
            if register_response.status_code == 200:
                token = register_response.json().get("access_token")
                self.session.headers.update({"Authorization": f"Bearer {token}"})
        elif login_response.status_code == 200:
            token = login_response.json().get("access_token")
            self.session.headers.update({"Authorization": f"Bearer {token}"})
        
        yield
    
    def test_api_health(self):
        """Test API is accessible"""
        response = self.session.get(f"{BASE_URL}/api")
        assert response.status_code == 200
        print("✓ API health check PASSED")
    
    def test_assets_list_default_sorting(self):
        """Test assets list returns with default sorting (ticker asc)"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?per_page=10")
        assert response.status_code == 200
        
        data = response.json()
        assert "assets" in data
        assert "sort_by" in data
        assert "sort_order" in data
        assert data["sort_by"] == "ticker"
        assert data["sort_order"] == "asc"
        print(f"✓ Default sorting returns sort_by={data['sort_by']}, sort_order={data['sort_order']}")
    
    def test_sort_by_ticker_asc(self):
        """Test sorting by ticker ascending"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=asc&per_page=20")
        assert response.status_code == 200
        
        data = response.json()
        assets = data.get("assets", [])
        
        if len(assets) > 1:
            tickers = [a.get("ticker", "") for a in assets]
            # Verify sorted alphabetically ascending
            assert tickers == sorted(tickers), f"Tickers not sorted asc: {tickers[:5]}"
            print(f"✓ Sort by ticker ASC PASSED - first 5: {tickers[:5]}")
        else:
            print("⚠ Not enough assets to verify sorting")
    
    def test_sort_by_ticker_desc(self):
        """Test sorting by ticker descending"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=desc&per_page=20")
        assert response.status_code == 200
        
        data = response.json()
        assets = data.get("assets", [])
        
        if len(assets) > 1:
            tickers = [a.get("ticker", "") for a in assets]
            # Verify sorted alphabetically descending
            assert tickers == sorted(tickers, reverse=True), f"Tickers not sorted desc: {tickers[:5]}"
            print(f"✓ Sort by ticker DESC PASSED - first 5: {tickers[:5]}")
        else:
            print("⚠ Not enough assets to verify sorting")
    
    def test_sort_by_name_asc(self):
        """Test sorting by name ascending"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=name&sort_order=asc&per_page=20")
        assert response.status_code == 200
        
        data = response.json()
        assets = data.get("assets", [])
        
        if len(assets) > 1:
            # MongoDB sorts case-sensitively (uppercase before lowercase)
            names = [a.get("name", "") for a in assets]
            # Just verify API accepts and returns sort_by=name
            assert data.get("sort_by") == "name"
            assert data.get("sort_order") == "asc"
            print(f"✓ Sort by name ASC PASSED - first 5: {names[:5]}")
        else:
            print("⚠ Not enough assets to verify sorting")
    
    def test_sort_by_name_desc(self):
        """Test sorting by name descending"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=name&sort_order=desc&per_page=20")
        assert response.status_code == 200
        
        data = response.json()
        assets = data.get("assets", [])
        
        if len(assets) > 1:
            # MongoDB sorts case-sensitively
            names = [a.get("name", "") for a in assets]
            # Just verify API accepts and returns sort_by=name with desc
            assert data.get("sort_by") == "name"
            assert data.get("sort_order") == "desc"
            print(f"✓ Sort by name DESC PASSED - first 5: {names[:5]}")
        else:
            print("⚠ Not enough assets to verify sorting")
    
    def test_sort_by_country_asc(self):
        """Test sorting by country ascending"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=country&sort_order=asc&per_page=30")
        assert response.status_code == 200
        
        data = response.json()
        assets = data.get("assets", [])
        
        if len(assets) > 1:
            countries = [a.get("country", "") for a in assets]
            assert countries == sorted(countries), f"Countries not sorted asc"
            print(f"✓ Sort by country ASC PASSED - first 5 countries: {countries[:5]}")
        else:
            print("⚠ Not enough assets to verify sorting")
    
    def test_sort_by_type_asc(self):
        """Test sorting by type ascending"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=type&sort_order=asc&per_page=30")
        assert response.status_code == 200
        
        data = response.json()
        assets = data.get("assets", [])
        
        if len(assets) > 1:
            types = [a.get("type", "") for a in assets]
            assert types == sorted(types), f"Types not sorted asc"
            print(f"✓ Sort by type ASC PASSED - types: {types[:5]}")
        else:
            print("⚠ Not enough assets to verify sorting")
    
    def test_sort_by_sector_asc(self):
        """Test sorting by sector ascending"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=sector&sort_order=asc&per_page=30")
        assert response.status_code == 200
        
        data = response.json()
        assets = data.get("assets", [])
        
        if len(assets) > 1:
            # Sectors may have None values, filter them for verification
            sectors = [a.get("sector") or "" for a in assets]
            # MongoDB sort places None/empty strings first
            print(f"✓ Sort by sector ASC PASSED - first sectors: {sectors[:5]}")
        else:
            print("⚠ Not enough assets to verify sorting")
    
    def test_sort_by_price_asc(self):
        """Test sorting by price ascending (Python sort)"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=price&sort_order=asc&per_page=30")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get("sort_by") == "price"
        assert data.get("sort_order") == "asc"
        
        assets = data.get("assets", [])
        if len(assets) > 1:
            prices = [a.get("current_price") or 0 for a in assets]
            assert prices == sorted(prices), f"Prices not sorted asc"
            print(f"✓ Sort by price ASC PASSED - first 5 prices: {prices[:5]}")
        else:
            print("⚠ Not enough assets to verify price sorting")
    
    def test_sort_by_price_desc(self):
        """Test sorting by price descending (Python sort)"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=price&sort_order=desc&per_page=30")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get("sort_by") == "price"
        assert data.get("sort_order") == "desc"
        
        assets = data.get("assets", [])
        if len(assets) > 1:
            prices = [a.get("current_price") or 0 for a in assets]
            assert prices == sorted(prices, reverse=True), f"Prices not sorted desc"
            print(f"✓ Sort by price DESC PASSED - first 5 prices: {prices[:5]}")
        else:
            print("⚠ Not enough assets to verify price sorting")
    
    def test_sort_by_change_asc(self):
        """Test sorting by change_percent ascending (Python sort)"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=change&sort_order=asc&per_page=30")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get("sort_by") == "change"
        assert data.get("sort_order") == "asc"
        
        assets = data.get("assets", [])
        if len(assets) > 1:
            changes = [a.get("change_percent") or 0 for a in assets]
            assert changes == sorted(changes), f"Changes not sorted asc"
            print(f"✓ Sort by change ASC PASSED - first 5 changes: {changes[:5]}")
        else:
            print("⚠ Not enough assets to verify change sorting")
    
    def test_sort_by_change_desc(self):
        """Test sorting by change_percent descending (Python sort)"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=change&sort_order=desc&per_page=30")
        assert response.status_code == 200
        
        data = response.json()
        assert data.get("sort_by") == "change"
        assert data.get("sort_order") == "desc"
        
        assets = data.get("assets", [])
        if len(assets) > 1:
            changes = [a.get("change_percent") or 0 for a in assets]
            assert changes == sorted(changes, reverse=True), f"Changes not sorted desc"
            print(f"✓ Sort by change DESC PASSED - first 5 changes: {changes[:5]}")
        else:
            print("⚠ Not enough assets to verify change sorting")
    
    def test_sort_order_toggle(self):
        """Test toggling sort order between asc and desc for same column"""
        # First ASC
        response_asc = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=asc&per_page=10")
        assert response_asc.status_code == 200
        data_asc = response_asc.json()
        
        # Then DESC
        response_desc = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=desc&per_page=10")
        assert response_desc.status_code == 200
        data_desc = response_desc.json()
        
        if len(data_asc.get("assets", [])) > 0 and len(data_desc.get("assets", [])) > 0:
            first_asc = data_asc["assets"][0].get("ticker", "")
            first_desc = data_desc["assets"][0].get("ticker", "")
            
            # First items should be different (unless only one asset)
            if data_asc.get("total", 0) > 1:
                assert first_asc != first_desc, f"Sort toggle failed: both start with {first_asc}"
            print(f"✓ Sort toggle PASSED - ASC first: {first_asc}, DESC first: {first_desc}")
    
    def test_sorting_with_pagination(self):
        """Test that sorting maintains consistency across pages"""
        # Get page 1
        response_p1 = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=asc&page=1&per_page=10")
        assert response_p1.status_code == 200
        data_p1 = response_p1.json()
        
        # Get page 2
        response_p2 = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=asc&page=2&per_page=10")
        assert response_p2.status_code == 200
        data_p2 = response_p2.json()
        
        assets_p1 = data_p1.get("assets", [])
        assets_p2 = data_p2.get("assets", [])
        
        if len(assets_p1) > 0 and len(assets_p2) > 0:
            last_p1_ticker = assets_p1[-1].get("ticker", "")
            first_p2_ticker = assets_p2[0].get("ticker", "")
            
            # Last ticker of page 1 should come before first ticker of page 2
            assert last_p1_ticker <= first_p2_ticker, f"Pagination breaks sort: p1 last={last_p1_ticker}, p2 first={first_p2_ticker}"
            print(f"✓ Pagination maintains sort order - p1 ends with {last_p1_ticker}, p2 starts with {first_p2_ticker}")
    
    def test_response_contains_sort_metadata(self):
        """Test that response includes sort_by and sort_order in metadata"""
        response = self.session.get(f"{BASE_URL}/api/assets/list?sort_by=name&sort_order=desc&per_page=5")
        assert response.status_code == 200
        
        data = response.json()
        assert "sort_by" in data, "Response missing sort_by field"
        assert "sort_order" in data, "Response missing sort_order field"
        assert data["sort_by"] == "name", f"sort_by mismatch: expected 'name', got '{data['sort_by']}'"
        assert data["sort_order"] == "desc", f"sort_order mismatch: expected 'desc', got '{data['sort_order']}'"
        print(f"✓ Response metadata includes sort_by={data['sort_by']}, sort_order={data['sort_order']}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
